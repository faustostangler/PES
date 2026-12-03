"""Cresmo Knowledge Synthesis Pipeline Orchestrator.

Orchestrates the cognitive synthesis pipeline per ADR-007 (Template Method), ADR-021, and ADR-070:
- Raw Ingestion (MediaIngestionPort ACL)
- Raw Indexing (IndexRawTranscriptsUseCase)  # FUTURE / DEFERRED
- Fluid Prose & Iterative Expansion Stages: fluid_prose -> gap_filler -> long_expander -> wide_expander (PipelineStageRunner)
- Holistic Inventory Discovery (DiscoverAtomicInventoryUseCase)  # FUTURE / DEFERRED
- Batched Atomic Synthesis (SynthesizeAtomicBatchUseCase)  # FUTURE / DEFERRED
- Map of Content Reconciliation (ReconcileMOCsUseCase)  # FUTURE / DEFERRED
- Duplicate Unification & Entity Resolution (UnifyDuplicateNotesUseCase)  # FUTURE / DEFERRED

Conforms to:
- ADR-001: Cresmo Modular Monolith Strangling
- ADR-007: Pipeline Template Method DRY
- ADR-021: Unified Pipeline Execution Template Method and Telemetry
- ADR-070: Unified Hexagonal Telemetry Port & Typed Span Handle
- SPEC-001: Core Knowledge Synthesis Specifications
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import structlog

from cresmo.application.pipeline.context import PipelineExecutionContext
from cresmo.application.pipeline.coordinator_telemetry import (
    DEFAULT_TELEMETRY_SOURCE_MODALITY,
    CompletionTelemetryInput,
    build_completion_telemetry_payload,
    build_session_telemetry_spec,
    build_skipped_telemetry_payload,
)
from cresmo.application.pipeline.models import PipelineCoordinatorOptions, PipelineResult
from cresmo.application.pipeline.stage_runner import PipelineStageRunner
from cresmo.application.pipeline.transcript_loader import (
    ensure_transcript_saved,
    load_transcript_from_file,
)
from cresmo.application.ports import (
    ChannelTaxonomyPort,
    MediaIngestionPort,
    MetricName,
    MetricsPort,
    NoOpChannelTaxonomyPort,
    TelemetryPort,
    VaultRepositoryPort,
)
from cresmo.application.use_cases.ingest_raw_transcript import IngestRawTranscriptUseCase
from cresmo.domain.entities import StageTranscript, UserIdentity
from cresmo.domain.exceptions import CresmoDomainError, StageQuarantinedError
from cresmo.domain.stage_registry import StageName, StageRegistry
from cresmo.domain.taxonomy import (
    DEFAULT_CHANNEL_CLASSIFICATION,
    DEFAULT_CHANNEL_DOMAIN,
    ChannelClassification,
)
from cresmo.domain.value_objects import (
    DEFAULT_PROMPT_SET_ID,
    BatchId,
    Channel,
    ChannelName,
    ConvergenceMode,
    LedgerEntry,
    PipelineStatus,
    PromptSetId,
    is_processable_transcript_file,
)
from cresmo.domain.value_objects.media import ALLOWED_URL_SCHEMES

logger = structlog.get_logger(__name__)

METRIC_INCREMENT_ONE: Final[float] = 1.0
METRIC_LABEL_CHANNEL_ID: Final[str] = "channel_id"
METRIC_LABEL_STATUS: Final[str] = "status"
METRIC_LABEL_MODALITY: Final[str] = "modality"
METRIC_STATUS_COMPLETED: Final[str] = "completed"
METRIC_STATUS_SKIPPED_IDEMPOTENT: Final[str] = "skipped_idempotent"
INTERNAL_CONTENT_URL_PREFIX: Final[str] = "https://cresmo.internal/content/"
FALLBACK_CONTENT_TITLE_PREFIX: Final[str] = "Content "

CONVEYOR_STAGES: tuple[StageName, ...] = (
    StageName.FLUID_PROSE,
    StageName.GAP_FILLER,
    StageName.LONG_EXPANDER,
    StageName.WIDE_EXPANDER,
)

__all__ = [
    "CONVEYOR_STAGES",
    "CresmoPipeline",
    "PipelineCoordinatorOptions",
]


class CresmoPipeline:
    """Hexagonal Modular Monolith orchestrator for the Cresmo synthesis engine.

    Implements the Template Method execution flow across cognitive synthesis stages,
    coordinating declarative stage specifications, ports, and closed-loop verifiers.
    """

    def __init__(
        self,
        media_ingestion_port: MediaIngestionPort,
        vault_port: VaultRepositoryPort,
        stage_runner: PipelineStageRunner,
        *,
        options: PipelineCoordinatorOptions | None = None,
    ) -> None:
        self.media_ingestion_port = media_ingestion_port

        if vault_port is None:
            raise ValueError("vault_port must be provided")
        if stage_runner is None:
            raise ValueError("stage_runner must be provided")
        resolved_options = options or PipelineCoordinatorOptions()
        self.vault_port = vault_port
        self.stage_runner = stage_runner
        self.ledger_port = resolved_options.ledger_port
        self.taxonomy_port: ChannelTaxonomyPort = (
            resolved_options.taxonomy_port or NoOpChannelTaxonomyPort()
        )
        self.telemetry_port: TelemetryPort = (
            resolved_options.telemetry_port or stage_runner.telemetry_port
        )
        self.metrics_port: MetricsPort = resolved_options.metrics_port or stage_runner.metrics_port

        self.ingest_raw_transcript = IngestRawTranscriptUseCase(
            ingestion_port=self.media_ingestion_port,
            vault_port=self.vault_port,
        )

    def execute(
        self,
        raw: StageTranscript,
        expansion_max_passes: int | None = None,
        force_reprocess: bool = False,
        user: UserIdentity | None = None,
        batch_id: BatchId | str | None = None,
    ) -> PipelineResult:
        """Execute the end-to-end synthesis pipeline (canonical Template Method)."""
        channel = raw.channel
        content = raw.content
        user_identity = user or UserIdentity.anonymous()
        raw_classification = self.taxonomy_port.resolve(
            channel.name, category_override=channel.category
        )
        classification = (
            raw_classification
            if isinstance(raw_classification, ChannelClassification)
            else DEFAULT_CHANNEL_CLASSIFICATION
        )
        prompt_provider = getattr(self.stage_runner, "prompt_provider", None)
        if classification.prompt_set == DEFAULT_PROMPT_SET_ID or prompt_provider is None:
            effective_prompt_set = DEFAULT_PROMPT_SET_ID
        else:
            candidate_set = prompt_provider.resolve_prompt_set(classification.prompt_set)
            effective_prompt_set = (
                candidate_set if isinstance(candidate_set, PromptSetId) else DEFAULT_PROMPT_SET_ID
            )
        resolved_channel = (
            Channel(name=channel.name, id=channel.id, category=classification.domain)
            if (not channel.category or channel.category == DEFAULT_CHANNEL_DOMAIN)
            and classification.domain != DEFAULT_CHANNEL_DOMAIN
            else channel
        )
        execution_context = PipelineExecutionContext(
            user_identity=user_identity,
            channel=resolved_channel,
            content=content,
            prompt_set=effective_prompt_set,
        )
        session_spec = build_session_telemetry_spec(
            raw,
            execution_context,
            expansion_max_passes=expansion_max_passes,
            force_reprocess=force_reprocess,
            batch_id=batch_id,
        )

        # Trace root Level 1: PIPELINE_TRACE_NAME (ADR-037, ADR-065, ADR-070)
        with self.telemetry_port.start_session(session_spec) as root_span:
            if early_result := self._check_idempotent_exit(raw, force_reprocess):
                root_span.set_output(build_skipped_telemetry_payload(content.id.value))
                return early_result

            started_at = datetime.now(UTC)
            self._save_ledger_status(raw, PipelineStatus.RUNNING, started_at=started_at)

            # =========================================================================
            # CRESMO STAGES CONVEYOR PIPELINE (ADR-007, ADR-043, ADR-054, ADR-057, ADR-073)
            # =========================================================================
            try:
                stage_artifacts, cached_stages = self._run_conveyor_stages(
                    raw=raw,
                    execution_context=execution_context,
                    expansion_max_passes=expansion_max_passes,
                    force_reprocess=force_reprocess,
                )
                # Downstream atomic stages will be appended once their domain VOs conform to
                # StageTranscript (ADR-054).
                root_span.set_output(
                    build_completion_telemetry_payload(
                        CompletionTelemetryInput(
                            raw=raw,
                            conveyor_stages=CONVEYOR_STAGES,
                            stage_artifacts=stage_artifacts,
                            cached_stages=cached_stages,
                            force_reprocess=force_reprocess,
                            expansion_max_passes=expansion_max_passes,
                        )
                    )
                )
            except StageQuarantinedError:
                raise
            except Exception as exc:
                self._save_ledger_status(
                    raw,
                    PipelineStatus.FAILED_TRANSFORMATION,
                    started_at=started_at,
                    completed_at=datetime.now(UTC),
                    error_message=str(exc),
                )
                raise

            self._save_ledger_status(
                raw,
                PipelineStatus.COMPLETED,
                started_at=started_at,
                completed_at=datetime.now(UTC),
            )
            channel_id = channel.id.value if channel.id else ""
            self._record_processed_metric(channel_id=channel_id, status=METRIC_STATUS_COMPLETED)

            return PipelineResult(
                content_id=content.id,
                source_transcript=raw,
                stage_artifacts=stage_artifacts,
                final_transcript=stage_artifacts[CONVEYOR_STAGES[-1]],
            )

    def _run_conveyor_stages(
        self,
        *,
        raw: StageTranscript,
        execution_context: PipelineExecutionContext,
        expansion_max_passes: int | None,
        force_reprocess: bool,
    ) -> tuple[dict[StageName, StageTranscript], list[str]]:
        stage_artifacts: dict[StageName, StageTranscript] = {}
        cached_stages: list[str] = []
        current_source: StageTranscript = raw

        for step in CONVEYOR_STAGES:
            artifact, from_cache = self._resolve_single_stage(
                step=step,
                current_source=current_source,
                execution_context=execution_context,
                expansion_max_passes=expansion_max_passes,
                force_reprocess=force_reprocess,
            )
            if from_cache:
                cached_stages.append(step.value)
            stage_artifacts[step] = artifact
            current_source = artifact

        return stage_artifacts, cached_stages

    def _resolve_single_stage(
        self,
        *,
        step: StageName,
        current_source: StageTranscript,
        execution_context: PipelineExecutionContext,
        expansion_max_passes: int | None,
        force_reprocess: bool,
    ) -> tuple[StageTranscript, bool]:
        content_id = execution_context.content.id
        if not force_reprocess:
            cached = self.vault_port.get_stage_transcript(step, content_id)
            if isinstance(cached, StageTranscript):
                logger.info(
                    "Reusing cached %s for content_id '%s'",
                    step,
                    content_id.value,
                )
                return cached, True

        stage_max_passes = self._resolve_stage_max_passes(step, expansion_max_passes)
        logger.info(
            "pipeline_stage_started",
            stage=step.value,
            content_id=content_id.value,
        )
        artifact: StageTranscript
        if stage_max_passes is not None:
            artifact = self.stage_runner.execute_stage(
                step,
                source=current_source,
                context=execution_context,
                max_passes=stage_max_passes,
            )
        else:
            artifact = self.stage_runner.execute_stage(
                step,
                source=current_source,
                context=execution_context,
            )
        if isinstance(artifact, StageTranscript):
            self.vault_port.save_stage_transcript(step, artifact)
        logger.info(
            "pipeline_stage_completed",
            stage=step.value,
            content_id=content_id.value,
        )
        return artifact, False

    @staticmethod
    def _resolve_stage_max_passes(
        step: StageName,
        expansion_max_passes: int | None,
    ) -> int | None:
        if (
            expansion_max_passes is not None
            and StageRegistry.contains(step)
            and StageRegistry.get(step).convergence_mode == ConvergenceMode.HYBRID_SEMANTIC
        ):
            return expansion_max_passes
        return None

    def _save_ledger_status(
        self,
        raw: StageTranscript,
        status: PipelineStatus,
        *,
        started_at: datetime,
        completed_at: datetime | None = None,
        error_message: str | None = None,
    ) -> None:
        if self.ledger_port is None:
            return
        self.ledger_port.save_entry(
            self._build_ledger_entry(
                raw,
                status,
                started_at=started_at,
                completed_at=completed_at,
                error_message=error_message,
            )
        )

    def _record_processed_metric(self, *, channel_id: str, status: str) -> None:
        self.metrics_port.increment_counter(
            MetricName.TRANSCRIPTS_PROCESSED,
            METRIC_INCREMENT_ONE,
            labels={
                METRIC_LABEL_CHANNEL_ID: channel_id,
                METRIC_LABEL_STATUS: status,
                METRIC_LABEL_MODALITY: DEFAULT_TELEMETRY_SOURCE_MODALITY,
            },
        )
        self.metrics_port.flush()

    @staticmethod
    def _build_ledger_entry(
        raw: StageTranscript,
        status: PipelineStatus,
        *,
        started_at: datetime,
        completed_at: datetime | None = None,
        error_message: str | None = None,
    ) -> LedgerEntry:
        """Build validated LedgerEntry from StageTranscript for unified ledger persistence."""
        media_url = raw.provenance.url.strip()
        if not media_url.startswith(ALLOWED_URL_SCHEMES):
            media_url = f"{INTERNAL_CONTENT_URL_PREFIX}{raw.content.id.value}"
        title = (
            raw.content.title.strip() or f"{FALLBACK_CONTENT_TITLE_PREFIX}{raw.content.id.value}"
        )
        return LedgerEntry(
            content_id=raw.content.id,
            media_url=media_url,
            title=title,
            channel_name=ChannelName.from_string(raw.channel.name),
            status=status,
            error_message=error_message,
            started_at=started_at,
            completed_at=completed_at,
        )

    def _check_idempotent_exit(
        self,
        raw: StageTranscript,
        force_reprocess: bool,
    ) -> PipelineResult | None:
        """Evaluate ledger idempotency guard and return existing result if already processed."""
        content_id = raw.content.id
        if self.ledger_port and self.ledger_port.is_processed(content_id) and not force_reprocess:
            channel_id = raw.channel.id.value if raw.channel.id else ""
            self._record_processed_metric(
                channel_id=channel_id,
                status=METRIC_STATUS_SKIPPED_IDEMPOTENT,
            )
            loaded_artifacts: dict[StageName, StageTranscript] = {}
            for step in CONVEYOR_STAGES:
                cached = self.vault_port.get_stage_transcript(step, content_id)
                if cached is not None:
                    loaded_artifacts[step] = cached
            return PipelineResult(
                content_id=content_id,
                source_transcript=raw,
                stage_artifacts=loaded_artifacts,
                final_transcript=loaded_artifacts.get(CONVEYOR_STAGES[-1]),
                already_processed=True,
            )
        return None

    def run_for_video(
        self,
        video_url: str,
        expansion_max_passes: int | None = None,
        force_reprocess: bool = False,
        user: UserIdentity | None = None,
        batch_id: BatchId | str | None = None,
    ) -> PipelineResult:
        """Run the end-to-end synthesis pipeline for a single video source."""
        raw = self.ingest_raw_transcript.execute(video_url=video_url)
        if raw is None:
            raise CresmoDomainError(f"Ingestion failed to retrieve transcript for: {video_url}")

        return self.execute(
            raw=raw,
            expansion_max_passes=expansion_max_passes,
            force_reprocess=force_reprocess,
            user=user,
            batch_id=batch_id,
        )

    def run_for_text_file(
        self,
        file_path: Path,
        expansion_max_passes: int | None = None,
        force_reprocess: bool = False,
        user: UserIdentity | None = None,
        batch_id: BatchId | str | None = None,
    ) -> PipelineResult:
        """Run the end-to-end synthesis pipeline starting from a local raw text file."""
        if not is_processable_transcript_file(file_path):
            raise CresmoDomainError(
                f"File '{file_path.name}' is an internal Cresmo artifact or system index "
                "and cannot be processed as a transcript."
            )
        raw = load_transcript_from_file(file_path, taxonomy_port=self.taxonomy_port)
        ensure_transcript_saved(
            self.vault_port,
            file_path,
            raw,
            target_dir=self.vault_port.resolve_stage_dir(StageName.RAW),
        )

        return self.execute(
            raw=raw,
            expansion_max_passes=expansion_max_passes,
            force_reprocess=force_reprocess,
            user=user,
            batch_id=batch_id,
        )
