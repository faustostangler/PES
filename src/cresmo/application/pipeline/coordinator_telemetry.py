"""Telemetry specification and payload builders for CresmoPipeline orchestration."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Final

from cresmo.application.pipeline.context import PipelineExecutionContext
from cresmo.application.ports import PIPELINE_TRACE_NAME, SessionTelemetrySpec
from cresmo.domain.entities import PipelineSessionId, StageTranscript
from cresmo.domain.stage_registry import StageName
from cresmo.domain.value_objects import BatchId

DEFAULT_TELEMETRY_SOURCE_MODALITY: Final[str] = "transcript"
OUTCOME_STATUS_SKIPPED_IDEMPOTENT: Final[str] = "SKIPPED_IDEMPOTENT"
SKIPPED_IDEMPOTENT_REASON: Final[str] = "Existing content already processed"
OUTCOME_STATUS_COMPLETED: Final[str] = "COMPLETED"
RATIO_ROUND_DECIMAL_PLACES: Final[int] = 3

_PAYLOAD_KEY_STATUS: Final[str] = "status"
_PAYLOAD_KEY_REASON: Final[str] = "reason"
_PAYLOAD_KEY_CONTENT_ID: Final[str] = "content_id"
_PAYLOAD_KEY_STAGE: Final[str] = "stage"
_PAYLOAD_KEY_STAGES_COMPLETED: Final[str] = "stages_completed"
_PAYLOAD_KEY_STAGES_REUSED_FROM_CACHE: Final[str] = "stages_reused_from_cache"
_PAYLOAD_KEY_CACHE_HIT_COUNT: Final[str] = "cache_hit_count"
_PAYLOAD_KEY_CACHE_HIT_RATIO: Final[str] = "cache_hit_ratio"
_PAYLOAD_KEY_FORCE_REPROCESS: Final[str] = "force_reprocess"
_PAYLOAD_KEY_EXPANSION_MAX_PASSES: Final[str] = "expansion_max_passes"
_PAYLOAD_KEY_CONTENT_TITLE: Final[str] = "content_title"
_PAYLOAD_KEY_WORD_COUNT: Final[str] = "word_count"
_PAYLOAD_KEY_CHAR_COUNT: Final[str] = "char_count"
_PAYLOAD_KEY_SOURCE_WORDS: Final[str] = "source_words"
_PAYLOAD_KEY_SYNTHESIZED_WORDS: Final[str] = "synthesized_words"
_PAYLOAD_KEY_EXPANSION_RATIO: Final[str] = "expansion_ratio"
_PAYLOAD_KEY_SOURCE_CHARACTERS: Final[str] = "source_characters"
_PAYLOAD_KEY_SYNTHESIZED_CHARACTERS: Final[str] = "synthesized_characters"


def build_session_telemetry_spec(
    raw: StageTranscript,
    execution_context: PipelineExecutionContext,
    *,
    expansion_max_passes: int | None,
    force_reprocess: bool,
    batch_id: BatchId | str | None,
) -> SessionTelemetrySpec:
    """Build Level-1 root SessionTelemetrySpec for pipeline execution tracing."""
    channel = raw.channel
    content = raw.content
    raw_text = content.text
    resolved_batch_id: str | None = None
    if batch_id:
        resolved_batch_id = (
            batch_id.value if isinstance(batch_id, BatchId) else batch_id.strip()
        ) or None

    return SessionTelemetrySpec(
        session_id=PipelineSessionId(content.session_id),
        user_id=execution_context.user_identity,
        channel_tenant_id=channel.tenant_key,
        trace_name=PIPELINE_TRACE_NAME,
        channel_id=str(channel.id) if channel.id else "",
        channel_name=channel.name,
        content_id=content.id.value,
        content_title=content.title,
        source=DEFAULT_TELEMETRY_SOURCE_MODALITY,
        raw_characters=len(raw_text),
        raw_words=len(raw_text.split()),
        expansion_max_passes=expansion_max_passes,
        force_reprocess=force_reprocess,
        batch_id=resolved_batch_id,
        video_url=raw.provenance.url or None,
        publication_date=(
            raw.provenance.publication_date.isoformat() if raw.provenance.publication_date else None
        ),
        prompt_set=execution_context.prompt_set.value,
    )


def build_skipped_telemetry_payload(content_id: str) -> dict[str, object]:
    """Build telemetry output payload when idempotency guard skips execution."""
    return {
        _PAYLOAD_KEY_STATUS: OUTCOME_STATUS_SKIPPED_IDEMPOTENT,
        _PAYLOAD_KEY_REASON: SKIPPED_IDEMPOTENT_REASON,
        _PAYLOAD_KEY_CONTENT_ID: content_id,
    }


@dataclass(frozen=True, slots=True)
class CompletionTelemetryInput:
    """Parameter bundle for building completion telemetry output payloads."""

    raw: StageTranscript
    conveyor_stages: Sequence[StageName]
    stage_artifacts: dict[StageName, StageTranscript]
    cached_stages: list[str]
    force_reprocess: bool
    expansion_max_passes: int | None


def build_completion_telemetry_payload(
    payload_input: CompletionTelemetryInput,
) -> dict[str, object]:
    """Build telemetry output payload summarizing completed conveyor stage execution."""
    raw = payload_input.raw
    conveyor_stages = payload_input.conveyor_stages
    stage_artifacts = payload_input.stage_artifacts
    cached_stages = payload_input.cached_stages
    synthesized_text, resolved_title = _extract_final_text_and_title(
        conveyor_stages=conveyor_stages,
        stage_artifacts=stage_artifacts,
        fallback_title=str(raw.content.title or ""),
    )
    raw_text = raw.content.text
    raw_word_count = len(raw_text.split())
    synthesized_word_count = len(synthesized_text.split())
    expansion_ratio = round(
        synthesized_word_count / max(raw_word_count, 1),
        RATIO_ROUND_DECIMAL_PLACES,
    )
    cache_hit_count = len(cached_stages)
    cache_hit_ratio = round(
        cache_hit_count / max(len(conveyor_stages), 1),
        RATIO_ROUND_DECIMAL_PLACES,
    )
    completed_stage_names = [step.value for step in conveyor_stages]
    return {
        _PAYLOAD_KEY_STATUS: OUTCOME_STATUS_COMPLETED,
        _PAYLOAD_KEY_STAGE: completed_stage_names[-1],
        _PAYLOAD_KEY_STAGES_COMPLETED: completed_stage_names,
        _PAYLOAD_KEY_STAGES_REUSED_FROM_CACHE: cached_stages,
        _PAYLOAD_KEY_CACHE_HIT_COUNT: cache_hit_count,
        _PAYLOAD_KEY_CACHE_HIT_RATIO: cache_hit_ratio,
        _PAYLOAD_KEY_FORCE_REPROCESS: payload_input.force_reprocess,
        _PAYLOAD_KEY_EXPANSION_MAX_PASSES: payload_input.expansion_max_passes,
        _PAYLOAD_KEY_CONTENT_TITLE: resolved_title,
        _PAYLOAD_KEY_WORD_COUNT: synthesized_word_count,
        _PAYLOAD_KEY_CHAR_COUNT: len(synthesized_text),
        _PAYLOAD_KEY_SOURCE_WORDS: raw_word_count,
        _PAYLOAD_KEY_SYNTHESIZED_WORDS: synthesized_word_count,
        _PAYLOAD_KEY_EXPANSION_RATIO: expansion_ratio,
        _PAYLOAD_KEY_SOURCE_CHARACTERS: len(raw_text),
        _PAYLOAD_KEY_SYNTHESIZED_CHARACTERS: len(synthesized_text),
    }


def _extract_final_text_and_title(
    *,
    conveyor_stages: Sequence[StageName],
    stage_artifacts: dict[StageName, StageTranscript],
    fallback_title: str,
) -> tuple[str, str]:
    synthesized_text = ""
    resolved_title = ""
    for step in reversed(conveyor_stages):
        step_artifact = stage_artifacts.get(step)
        if isinstance(step_artifact, StageTranscript):
            if not synthesized_text and step_artifact.content.text:
                synthesized_text = step_artifact.content.text
            if not resolved_title and step_artifact.content.title:
                resolved_title = step_artifact.content.title
            if synthesized_text and resolved_title:
                break
    if not resolved_title:
        resolved_title = fallback_title
    return synthesized_text, resolved_title
