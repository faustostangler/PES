"""Humble Object CLI command handler for cresmo run.

Parses Typer CLI flags into RunSynthesisRequest, delegates orchestration to
RunSynthesisUseCase via bootstrap, and renders events/outcomes to terminal streams.

Conforms to:
    - ADR-002: Presentation CLI & Humble Object
    - ADR-010: Zero Legacy Shims & Streaming-First Unification
    - ADR-053 / ADR-067: Lazy Presentation CLI & Run/Sync Use Cases
    - SPEC-002 / SPEC-067: CLI Controller & Exit Codes
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated, Any, Final

import typer

from cresmo.application.use_cases.run_synthesis import (
    BatchItemEvent,
    BatchItemEventKind,
    RunExitStatus,
    RunSynthesisOutcome,
    RunSynthesisRequest,
)
from cresmo.presentation.error_handler import handle_cli_exception
from cresmo.presentation.exit_codes import (
    EXIT_INGESTION_ERROR,
    EXIT_INTERNAL_ERROR,
    EXIT_RATE_LIMIT_EXCEEDED,
    EXIT_SUCCESS,
)

_STATUS_TO_EXIT_CODE: Final[dict[RunExitStatus, int]] = {
    RunExitStatus.SUCCESS: EXIT_SUCCESS,
    RunExitStatus.RATE_LIMITED: EXIT_RATE_LIMIT_EXCEEDED,
    RunExitStatus.INGESTION_ERROR: EXIT_INGESTION_ERROR,
    RunExitStatus.INTERNAL_ERROR: EXIT_INTERNAL_ERROR,
}

_STDERR_EVENT_KINDS: Final[frozenset[BatchItemEventKind]] = frozenset(
    {
        BatchItemEventKind.DRY_RUN_FAILED,
        BatchItemEventKind.ITEM_RATE_LIMITED,
        BatchItemEventKind.ITEM_NETWORK_ERROR,
        BatchItemEventKind.ITEM_FAILED,
        BatchItemEventKind.QUOTA_ABORT,
        BatchItemEventKind.MASTER_WARNING,
    }
)

_MIN_REFINEMENT_PASSES: Final[int] = 1
_MAX_REFINEMENT_PASSES: Final[int] = 10
_MIN_LOOKBACK_DAYS: Final[int] = 0
_MIN_CHANNEL_MAX_VIDEOS: Final[int] = 1
DEFAULT_CHANNEL_MAX_VIDEOS: Final[int] = 50
_UNKNOWN_BATCH_LABEL: Final[str] = "unknown"


_PROVIDER_CSV_DELIMITER: Final[str] = ","


def _parse_provider_option(raw_values: list[str] | None) -> tuple[str, ...] | None:
    """Parse repeatable or comma-separated CLI provider flags into a clean tuple or None."""
    if not raw_values:
        return None
    parts: list[str] = []
    for entry in raw_values:
        for token in entry.split(_PROVIDER_CSV_DELIMITER):
            cleaned = token.strip().lower()
            if cleaned and cleaned not in parts:
                parts.append(cleaned)
    return tuple(parts) if parts else None


def load_fresh_settings(*args: Any, **kwargs: Any) -> Any:
    """Lazily import composition factory to keep --help and module load instant (ADR-055)."""
    from cresmo.bootstrap.composition import load_fresh_settings as _factory

    return _factory(*args, **kwargs)


def open_run_synthesis_use_case(*args: Any, **kwargs: Any) -> Any:
    """Lazily import scoped composition factory to keep --help instant (ADR-055, ADR-084)."""
    from cresmo.bootstrap.composition import (
        open_run_synthesis_use_case as _factory,
    )

    return _factory(*args, **kwargs)


def _build_run_overrides(request: RunSynthesisRequest) -> Any:
    """Lazily construct RunSynthesisOverrides without eager composition import (ADR-055)."""
    from cresmo.bootstrap.composition import (  # ADR-055 lazy CLI
        RunSynthesisOverrides,
    )

    return RunSynthesisOverrides(
        lookback_override=request.lookback,
        llm_synthesis_providers=request.llm_synthesis_providers,
        llm_judge_providers=request.llm_judge_providers,
    )


def run(
    url: Annotated[
        str | None,
        typer.Option("--url", help="Target YouTube or media video URL"),
    ] = None,
    manifest: Annotated[
        Path | None,
        typer.Option(
            "--manifest",
            resolve_path=True,
            exists=True,
            help="Path to manifest text file (default: data/playlist.txt)",
        ),
    ] = None,
    passes: Annotated[
        int | None,
        typer.Option(
            "--passes",
            min=_MIN_REFINEMENT_PASSES,
            max=_MAX_REFINEMENT_PASSES,
            help="Refinement passes override for expansion stages (default: configured per-stage)",
        ),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option(
            "--dry-run",
            help="Ingest raw transcript without executing generative LLM synthesis",
        ),
    ] = False,
    force_reprocess: Annotated[
        bool,
        typer.Option(
            "--force-reprocess",
            help="Bypass ledger idempotency guard and re-synthesize even if already completed",
        ),
    ] = False,
    lookback: Annotated[
        int | None,
        typer.Option(
            "--lookback",
            min=_MIN_LOOKBACK_DAYS,
            help="Days lookback window for channel uploads discovery (default: 365 days / 1 year)",
        ),
    ] = None,
    channel_max_videos: Annotated[
        int,
        typer.Option(
            "--channel-max-videos",
            min=_MIN_CHANNEL_MAX_VIDEOS,
            help="Maximum candidate videos to inspect per channel feed (default: 50)",
        ),
    ] = DEFAULT_CHANNEL_MAX_VIDEOS,
    scan_raw: Annotated[
        bool,
        typer.Option(
            "--scan-raw",
            help="Scan local raw transcript lake for unprocessed files (default: False)",
        ),
    ] = False,
    crawl: Annotated[
        bool,
        typer.Option(
            "--crawl",
            help="Enable crawling remote channel feeds for new uploads (default: False for fast execution)",
        ),
    ] = False,
    llm_synthesis_provider: Annotated[
        list[str] | None,
        typer.Option(
            "--llm-synthesis-provider",
            help="Ordered synthesis provider chain override (gemini_api, ollama, gemini_web; repeatable or comma-separated)",
        ),
    ] = None,
    llm_judge_provider: Annotated[
        list[str] | None,
        typer.Option(
            "--llm-judge-provider",
            help="Ordered judge provider chain override (gemini_api, ollama, typesafe; repeatable or comma-separated)",
        ),
    ] = None,
    channels: Annotated[
        list[str] | None,
        typer.Option(
            "--channel",
            help="Filter batch discovery to one or more channel names, handles, or URLs.",
        ),
    ] = None,
    categories: Annotated[
        list[str] | None,
        typer.Option(
            "--category",
            "-c",
            help="Filter batch discovery by domain category or volatility type.",
        ),
    ] = None,
    video_ids: Annotated[
        list[str] | None,
        typer.Option(
            "--video",
            help="Restrict batch discovery to specific video IDs or YouTube watch URLs.",
        ),
    ] = None,
) -> None:
    """Run end-to-end knowledge synthesis for a video or manifest playlist."""
    request = RunSynthesisRequest(
        url=url,
        manifest=manifest,
        passes=passes,
        dry_run=dry_run,
        force_reprocess=force_reprocess,
        lookback=lookback,
        channel_max_videos=channel_max_videos,
        scan_raw=scan_raw,
        crawl=crawl,
        llm_synthesis_providers=_parse_provider_option(llm_synthesis_provider),
        llm_judge_providers=_parse_provider_option(llm_judge_provider),
        channels=tuple(channels or ()),
        categories=tuple(categories or ()),
        video_ids=tuple(video_ids or ()),
    )
    code = handle_run(request)
    if code != EXIT_SUCCESS:
        raise typer.Exit(code=code)


def _render_event(event: BatchItemEvent) -> None:
    """Render structured synthesis progress events to stdout or stderr."""
    if event.kind is BatchItemEventKind.DISCOVERY_PROGRESS:
        sys.stdout.write(event.message)
    elif event.kind is BatchItemEventKind.MASTER_CONSOLIDATED:
        sys.stdout.write(f"\nConsolidating master compendiums for RAG...\n{event.message}\n")
    elif event.kind in _STDERR_EVENT_KINDS:
        sys.stderr.write(f"{event.message}\n")
    else:
        sys.stdout.write(f"{event.message}\n")


def _render_outcome(outcome: RunSynthesisOutcome) -> int:
    """Render terminal synthesis summary and return canonical exit code."""
    if outcome.empty_sources:
        sys.stdout.write(
            f"No sources found to process (manifest: {outcome.manifest_display}, "
            f"raw lake scan: {outcome.scan_raw}).\n"
        )
        return _STATUS_TO_EXIT_CODE[outcome.status]

    if outcome.dry_run:
        sys.stdout.write(
            f"Dry-run completed: {outcome.dry_run_validated}/{outcome.dry_run_total} "
            "items validated.\n"
        )
        return _STATUS_TO_EXIT_CODE[outcome.status]

    batch_label = outcome.batch_id.value if outcome.batch_id is not None else _UNKNOWN_BATCH_LABEL
    sys.stdout.write(
        f"\nBatch Synthesis Summary [Batch: {batch_label}]:\n"
        f"- Total Items: {outcome.total_items}\n"
        f"- Completed: {outcome.completed}\n"
        f"- Skipped (Idempotent): {outcome.skipped}\n"
        f"- Failed: {outcome.failed}\n"
    )
    return _STATUS_TO_EXIT_CODE[outcome.status]


def handle_run(request: RunSynthesisRequest) -> int:
    """Delegate knowledge synthesis execution to RunSynthesisUseCase."""
    try:
        settings = load_fresh_settings()
        with open_run_synthesis_use_case(
            settings=settings,
            overrides=_build_run_overrides(request),
            check_ffmpeg=True,
            enable_warmup=not request.dry_run,
            enable_batch_session=not request.dry_run,
        ) as use_case:
            outcome = use_case.execute(request, on_event=_render_event)
        return _render_outcome(outcome)
    except Exception as exc:  # noqa: BLE001
        return handle_cli_exception(exc)
