"""Composition Root for the Cresmo Knowledge Synthesis Engine.

Centralizes pure Dependency Injection assembly, translating validated hierarchical
CresmoSettings into domain policies for Use Cases and narrow sub-configs for adapters.

Conforms to:
    - ADR-001: Modular Monolith Domain Integrity
    - ADR-002: Presentation CLI & Humble Object
    - ADR-005: Multi-Role 12-Factor Container & Settings
    - ADR-074: Hierarchical Immutable Settings & Pure Domain Policies
    - ADR-080: Symmetric LlmSynthesis <-> LlmJudge & LlmProvidersSettings Decoupling
    - SPEC-002: CLI Controller & Exit Codes
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

from pydantic import TypeAdapter

from cresmo.application.pipeline.coordinator import (
    CresmoPipeline,
    PipelineCoordinatorOptions,
)
from cresmo.application.pipeline.models import PipelineDependencies
from cresmo.application.pipeline.stage_factory import StageFactory
from cresmo.application.pipeline.stage_runner import PipelineStageRunner
from cresmo.application.ports import MediaIngestionPort, VaultRepositoryPort
from cresmo.application.use_cases.concat_master import ConcatMasterUseCase
from cresmo.application.use_cases.discovery.discover_batch_sources import (
    DiscoverBatchSourcesUseCase,
)
from cresmo.application.use_cases.run_synthesis import (
    RunSynthesisDependencies,
    RunSynthesisUseCase,
)
from cresmo.application.use_cases.sync_batch import SyncBatchUseCase
from cresmo.application.use_cases.sync_channel import SyncChannelUseCase
from cresmo.bootstrap.factories.adapter_factory import (
    build_embedding_adapter,
    build_gemini_api_credential_pool,
    build_local_prompt_provider,
    build_media_ingestion_adapter,
    build_preflight_checker,
    build_process_runtime_adapter,
    build_prompt_provider,
    build_taxonomy_adapter,
    build_vault_adapter,
    load_local_prompt_catalog,
    validate_storage_taxonomy_prompt_sets,
    validate_taxonomy_prompt_sets,
)
from cresmo.bootstrap.factories.llm_judge_factory import build_llm_judge_adapter
from cresmo.bootstrap.factories.llm_synthesis_factory import (
    build_critique_adapter,
    build_llm_synthesis_adapter,
)
from cresmo.bootstrap.factories.llm_wiring import LlmWiringContext
from cresmo.bootstrap.factories.telemetry_factory import (
    build_anonymizer_adapter,
    build_metrics_adapter,
    build_telemetry_adapter,
    resolve_langfuse_client,
)
from cresmo.bootstrap.factories.use_case_factory import (
    build_concat_master_use_case,
    build_discover_batch_sources_use_case,
    build_index_raw_use_case,
    build_unify_duplicates_use_case,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile import (
    bootstrap_gemini_web_profile,
    inspect_gemini_web_profile,
)
from cresmo.infrastructure.adapters.llm_providers.warmup import warmup_primary_adapter
from cresmo.infrastructure.adapters.scrapers.cookie_extractor import (
    export_cookies_from_browser,
    has_valid_auth_cookies,
)
from cresmo.infrastructure.config import (
    PROVIDER_GEMINI_API,
    PROVIDER_GEMINI_WEB,
    CresmoSettings,
    LlmJudgeProviderName,
    LlmSynthesisProviderName,
    resolve_shared_settings,
)
from cresmo.infrastructure.config.catalog import parse_provider_chain
from cresmo.infrastructure.environment import ensure_runtime_directories
from cresmo.infrastructure.logging_config import configure_logging
from cresmo.infrastructure.persistence.sqlite_ledger_adapter import SqliteLedgerAdapter

if TYPE_CHECKING:
    from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session import (
        GeminiWebBrowserSession,
    )

_SETTINGS_KEY_INGESTION: Final[str] = "ingestion"
_SETTINGS_KEY_DAYS_LOOKBACK: Final[str] = "days_lookback"
_SETTINGS_KEY_LLM_SYNTHESIS: Final[str] = "llm_synthesis"
_SETTINGS_KEY_LLM_JUDGE: Final[str] = "llm_judge"
_SETTINGS_KEY_PROVIDERS: Final[str] = "providers"
_SYNTHESIS_CHAIN_ADAPTER: TypeAdapter[tuple[LlmSynthesisProviderName, ...]] = TypeAdapter(
    tuple[LlmSynthesisProviderName, ...]
)
_JUDGE_CHAIN_ADAPTER: TypeAdapter[tuple[LlmJudgeProviderName, ...]] = TypeAdapter(
    tuple[LlmJudgeProviderName, ...]
)


@dataclass(frozen=True, slots=True)
class RunSynthesisOverrides:
    """Immutable optional CLI/use-case overrides applied to CresmoSettings."""

    lookback_override: int | None = None
    llm_synthesis_providers: Sequence[str] | None = None
    llm_judge_providers: Sequence[str] | None = None


def _apply_run_overrides(
    settings: CresmoSettings,
    overrides: RunSynthesisOverrides | None,
) -> CresmoSettings:
    """Validate and apply optional CLI/use-case overrides onto CresmoSettings."""
    if overrides is None:
        return settings
    updates: dict[str, object] = {}
    if overrides.lookback_override is not None:
        updates[_SETTINGS_KEY_INGESTION] = settings.ingestion.model_copy(
            update={_SETTINGS_KEY_DAYS_LOOKBACK: overrides.lookback_override}
        )
    if overrides.llm_synthesis_providers is not None:
        parsed_synth = parse_provider_chain(list(overrides.llm_synthesis_providers))
        validated_synth = _SYNTHESIS_CHAIN_ADAPTER.validate_python(parsed_synth)
        updates[_SETTINGS_KEY_LLM_SYNTHESIS] = settings.llm_synthesis.model_copy(
            update={_SETTINGS_KEY_PROVIDERS: validated_synth}
        )
    if overrides.llm_judge_providers is not None:
        parsed_judge = parse_provider_chain(list(overrides.llm_judge_providers))
        validated_judge = _JUDGE_CHAIN_ADAPTER.validate_python(parsed_judge)
        updates[_SETTINGS_KEY_LLM_JUDGE] = settings.llm_judge.model_copy(
            update={_SETTINGS_KEY_PROVIDERS: validated_judge}
        )
    return settings.model_copy(update=updates) if updates else settings


def load_fresh_settings() -> CresmoSettings:
    """Instantiate fresh validated CresmoSettings directly from environment and .env."""
    return CresmoSettings()


@contextmanager
def _managed_gemini_web_session(
    settings: CresmoSettings,
    *,
    enabled: bool = True,
) -> Iterator[GeminiWebBrowserSession | None]:
    """Open a lazy batch-scoped GeminiWebBrowserSession iff gemini_web is configured (ADR-084)."""
    if not enabled or PROVIDER_GEMINI_WEB not in settings.llm_synthesis.providers:
        yield None
        return

    from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session import (
        GeminiWebBrowserSession,
    )

    with GeminiWebBrowserSession() as session:
        yield session


def build_pipeline(
    settings: CresmoSettings | None = None,
    *,
    enable_warmup: bool = False,
    gemini_web_session: GeminiWebBrowserSession | None = None,
) -> CresmoPipeline:
    """Instantiate and wire production infrastructure adapters into CresmoPipeline."""
    resolved = resolve_shared_settings(settings)
    resolved.ensure_directories()

    # 0. Structured Logging Configuration (ADR-025)
    configure_logging(
        level=resolved.observability.logging.level,
        fmt=resolved.observability.logging.format,
    )

    # 1. Observability & Security
    anonymizer = build_anonymizer_adapter(resolved.observability)
    langfuse_client = resolve_langfuse_client(resolved.observability, anonymizer=anonymizer)
    telemetry_port = build_telemetry_adapter(
        resolved.observability, langfuse_client=langfuse_client
    )

    # 2. Metrics, Ingestion, Persistence & Idempotency
    metrics_port = build_metrics_adapter(resolved.observability)
    media_ingestion_port = build_media_ingestion_adapter(resolved, metrics_port=metrics_port)
    vault_port = build_vault_adapter(resolved.storage)
    ledger_port = SqliteLedgerAdapter(db_path=resolved.storage.sqlite_ledger_path)

    # 3. Prompt Governance, Synthesis & Judge LLM Engines (ADR-079, ADR-080)
    prompt_provider = build_prompt_provider(resolved, langfuse_client=langfuse_client)
    uses_gemini_api = (
        PROVIDER_GEMINI_API in resolved.llm_synthesis.providers
        or PROVIDER_GEMINI_API in resolved.llm_judge.providers
        or resolved.embeddings.provider == PROVIDER_GEMINI_API
    )
    gemini_api_pool = (
        build_gemini_api_credential_pool(resolved.llm_providers.gemini_api)
        if uses_gemini_api
        else None
    )
    llm_wiring = LlmWiringContext(
        telemetry_port=telemetry_port,
        prompt_provider=prompt_provider,
        metrics_port=metrics_port,
        credential_pool=gemini_api_pool,
        gemini_web_session=gemini_web_session,
    )
    llm_synthesis_port = build_llm_synthesis_adapter(
        resolved,
        wiring=llm_wiring,
    )
    llm_judge_port = build_llm_judge_adapter(
        resolved,
        wiring=llm_wiring,
    )
    critique_synthesizer = build_critique_adapter(
        llm_synthesis_port=llm_synthesis_port,
        prompt_provider=prompt_provider,
    )
    if enable_warmup:
        warmup_primary_adapter(llm_synthesis_port)
        warmup_primary_adapter(llm_judge_port)

    # 5. Pipeline Stage Runner & Closed-Loop Verifier (ADR-030, ADR-031, ADR-074)
    stage_policy = resolved.to_stage_execution_policy()
    embedding_port = build_embedding_adapter(resolved, credential_pool=gemini_api_pool)
    stage_factory = StageFactory(policy=stage_policy, embedding_port=embedding_port)
    stage_runner = PipelineStageRunner(
        PipelineDependencies(
            telemetry_port=telemetry_port,
            metrics_port=metrics_port,
            llm_judge_port=llm_judge_port,
            judge_blocking=resolved.llm_judge.blocking,
            judge_max_attempts=resolved.llm_judge.max_attempts,
            prompt_provider=prompt_provider,
            llm_synthesis_port=llm_synthesis_port,
            stage_factory=stage_factory,
            critique_synthesizer=critique_synthesizer,
            ledger_port=ledger_port,
        )
    )

    # 6. Pipeline Assembly & Boot Cross-Validation (ADR-085)
    taxonomy_port = build_taxonomy_adapter(resolved.storage)
    from cresmo.infrastructure.adapters.prompts.catalog import PromptCatalog

    active_catalog = getattr(prompt_provider, "catalog", None) or getattr(
        getattr(prompt_provider, "_fallback", None), "catalog", None
    )
    if isinstance(active_catalog, PromptCatalog):
        validate_taxonomy_prompt_sets(taxonomy_port, active_catalog)

    return CresmoPipeline(
        media_ingestion_port=media_ingestion_port,
        vault_port=vault_port,
        stage_runner=stage_runner,
        options=PipelineCoordinatorOptions(
            ledger_port=ledger_port,
            taxonomy_port=taxonomy_port,
        ),
    )


def build_sync_channel_use_case(
    settings: CresmoSettings | None = None,
    check_ffmpeg: bool = True,
    *,
    enable_warmup: bool = False,
    gemini_web_session: GeminiWebBrowserSession | None = None,
) -> SyncChannelUseCase:
    """Construct SyncChannelUseCase with all ports and dependencies wired."""
    resolved = resolve_shared_settings(settings)
    if gemini_web_session is not None:
        pipeline = build_pipeline(
            resolved,
            enable_warmup=enable_warmup,
            gemini_web_session=gemini_web_session,
        )
    else:
        pipeline = build_pipeline(resolved, enable_warmup=enable_warmup)
    preflight_checker = build_preflight_checker(resolved, check_ffmpeg=check_ffmpeg)

    if pipeline.ledger_port is None:
        raise RuntimeError("Ledger port must be wired for channel sync.")

    return SyncChannelUseCase(
        media_ingestion_port=pipeline.media_ingestion_port,
        ledger_port=pipeline.ledger_port,
        pipeline=pipeline,
        preflight_checker=preflight_checker,
    )


def build_run_synthesis_use_case(
    settings: CresmoSettings | None = None,
    *,
    overrides: RunSynthesisOverrides | None = None,
    check_ffmpeg: bool = True,
    enable_warmup: bool = False,
    gemini_web_session: GeminiWebBrowserSession | None = None,
) -> RunSynthesisUseCase:
    """Construct RunSynthesisUseCase with fail-fast preflight and lazy pipeline factories."""
    resolved = resolve_shared_settings(settings)
    resolved = _apply_run_overrides(resolved, overrides)

    def _discover_factory(
        media_port: MediaIngestionPort,
        progress_callback: Callable[[str], object] | None,
    ) -> DiscoverBatchSourcesUseCase:
        return build_discover_batch_sources_use_case(
            settings=resolved,
            media_ingestion_port=media_port,
            progress_callback=progress_callback,
            metrics_port=build_metrics_adapter(resolved.observability),
        )

    def _concat_factory(vault_port: VaultRepositoryPort) -> ConcatMasterUseCase:
        return build_concat_master_use_case(settings=resolved, vault_port=vault_port)

    def _pipeline_factory() -> CresmoPipeline:
        if gemini_web_session is not None:
            return build_pipeline(
                settings=resolved,
                enable_warmup=enable_warmup,
                gemini_web_session=gemini_web_session,
            )
        return build_pipeline(settings=resolved, enable_warmup=enable_warmup)

    return RunSynthesisUseCase(
        RunSynthesisDependencies(
            discovery_policy=resolved.to_discovery_policy(),
            preflight_checker=build_preflight_checker(settings=resolved, check_ffmpeg=check_ffmpeg),
            pipeline_factory=_pipeline_factory,
            discover_sources_factory=_discover_factory,
            concat_master_factory=_concat_factory,
            runtime_port=build_process_runtime_adapter(),
            default_manifest_path=resolved.storage.playlist_path,
        )
    )


def build_sync_batch_use_case(
    settings: CresmoSettings | None = None,
    *,
    check_ffmpeg: bool = True,
    enable_warmup: bool = False,
    gemini_web_session: GeminiWebBrowserSession | None = None,
) -> SyncBatchUseCase:
    """Construct SyncBatchUseCase with ensured runtime directories, channel sync, and taxonomy."""
    resolved = resolve_shared_settings(settings)
    ensure_runtime_directories(resolved.storage)
    if gemini_web_session is not None:
        sync_channel_use_case = build_sync_channel_use_case(
            settings=resolved,
            check_ffmpeg=check_ffmpeg,
            enable_warmup=enable_warmup,
            gemini_web_session=gemini_web_session,
        )
    else:
        sync_channel_use_case = build_sync_channel_use_case(
            settings=resolved,
            check_ffmpeg=check_ffmpeg,
            enable_warmup=enable_warmup,
        )
    taxonomy_port = build_taxonomy_adapter(resolved.storage)
    return SyncBatchUseCase(
        sync_channel_use_case=sync_channel_use_case,
        default_manifest_path=resolved.storage.playlist_path,
        taxonomy_port=taxonomy_port,
    )


@contextmanager
def open_pipeline(
    settings: CresmoSettings | None = None,
    *,
    enable_warmup: bool = False,
    enable_batch_session: bool = True,
) -> Iterator[CresmoPipeline]:
    """Open CresmoPipeline with Composition-Root batch-scoped browser session (ADR-084)."""
    resolved = resolve_shared_settings(settings)
    with _managed_gemini_web_session(
        resolved,
        enabled=enable_batch_session,
    ) as gemini_web_session:
        yield build_pipeline(
            settings=resolved,
            enable_warmup=enable_warmup,
            gemini_web_session=gemini_web_session,
        )


@contextmanager
def open_sync_channel_use_case(
    settings: CresmoSettings | None = None,
    check_ffmpeg: bool = True,
    *,
    enable_warmup: bool = False,
    enable_batch_session: bool = True,
) -> Iterator[SyncChannelUseCase]:
    """Open SyncChannelUseCase with Composition-Root batch-scoped browser session (ADR-084)."""
    resolved = resolve_shared_settings(settings)
    with _managed_gemini_web_session(
        resolved,
        enabled=enable_batch_session,
    ) as gemini_web_session:
        yield build_sync_channel_use_case(
            settings=resolved,
            check_ffmpeg=check_ffmpeg,
            enable_warmup=enable_warmup,
            gemini_web_session=gemini_web_session,
        )


@contextmanager
def open_run_synthesis_use_case(
    settings: CresmoSettings | None = None,
    *,
    overrides: RunSynthesisOverrides | None = None,
    check_ffmpeg: bool = True,
    enable_warmup: bool = False,
    enable_batch_session: bool = True,
) -> Iterator[RunSynthesisUseCase]:
    """Open RunSynthesisUseCase owning a batch-scoped browser session across all sources (ADR-084)."""
    resolved = _apply_run_overrides(resolve_shared_settings(settings), overrides)
    with _managed_gemini_web_session(
        resolved,
        enabled=enable_batch_session,
    ) as gemini_web_session:
        yield build_run_synthesis_use_case(
            settings=resolved,
            check_ffmpeg=check_ffmpeg,
            enable_warmup=enable_warmup,
            gemini_web_session=gemini_web_session,
        )


@contextmanager
def open_sync_batch_use_case(
    settings: CresmoSettings | None = None,
    *,
    check_ffmpeg: bool = True,
    enable_warmup: bool = False,
    enable_batch_session: bool = True,
) -> Iterator[SyncBatchUseCase]:
    """Open SyncBatchUseCase owning a batch-scoped browser session across all synced targets (ADR-084)."""
    resolved = resolve_shared_settings(settings)
    with _managed_gemini_web_session(
        resolved,
        enabled=enable_batch_session,
    ) as gemini_web_session:
        yield build_sync_batch_use_case(
            settings=resolved,
            check_ffmpeg=check_ffmpeg,
            enable_warmup=enable_warmup,
            gemini_web_session=gemini_web_session,
        )


__all__ = [
    "PROVIDER_GEMINI_WEB",
    "LlmWiringContext",
    "RunSynthesisOverrides",
    "build_concat_master_use_case",
    "build_index_raw_use_case",
    "build_local_prompt_provider",
    "build_pipeline",
    "build_preflight_checker",
    "build_prompt_provider",
    "build_run_synthesis_use_case",
    "build_sync_batch_use_case",
    "build_sync_channel_use_case",
    "build_unify_duplicates_use_case",
    "bootstrap_gemini_web_profile",
    "export_cookies_from_browser",
    "has_valid_auth_cookies",
    "inspect_gemini_web_profile",
    "load_fresh_settings",
    "load_local_prompt_catalog",
    "open_pipeline",
    "open_run_synthesis_use_case",
    "open_sync_batch_use_case",
    "open_sync_channel_use_case",
    "resolve_langfuse_client",
    "resolve_shared_settings",
    "validate_storage_taxonomy_prompt_sets",
    "validate_taxonomy_prompt_sets",
]
