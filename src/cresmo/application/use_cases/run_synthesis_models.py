"""Domain-boundary DTOs and dependency bundle for RunSynthesisUseCase."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING

from cresmo.application.ports import (
    MediaIngestionPort,
    ProcessRuntimePort,
    VaultRepositoryPort,
)
from cresmo.application.services.preflight import PreflightHealthChecker
from cresmo.application.use_cases.discovery.models import DEFAULT_CHANNEL_MAX_VIDEOS
from cresmo.domain.value_objects import BatchId, DiscoveryPolicy

if TYPE_CHECKING:
    from cresmo.application.pipeline.coordinator import CresmoPipeline
    from cresmo.application.use_cases.concat_master import ConcatMasterUseCase
    from cresmo.application.use_cases.discovery.discover_batch_sources import (
        DiscoverBatchSourcesUseCase,
    )


class RunExitStatus(StrEnum):
    """Canonical application termination status for synthesis runs."""

    SUCCESS = "success"
    RATE_LIMITED = "rate_limited"
    INGESTION_ERROR = "ingestion_error"
    INTERNAL_ERROR = "internal_error"


class BatchItemEventKind(StrEnum):
    """Event discriminators emitted during synthesis run execution."""

    DISCOVERY_PROGRESS = "discovery_progress"
    SKIPPED_ARTIFACT = "skipped_artifact"
    SKIPPED_IDEMPOTENT = "skipped_idempotent"
    COMPLETED = "completed"
    DRY_RUN_TEXT = "dry_run_text"
    DRY_RUN_URL = "dry_run_url"
    DRY_RUN_FAILED = "dry_run_failed"
    ITEM_RATE_LIMITED = "item_rate_limited"
    ITEM_NETWORK_ERROR = "item_network_error"
    ITEM_FAILED = "item_failed"
    QUOTA_ABORT = "quota_abort"
    MASTER_WARNING = "master_warning"
    MASTER_CONSOLIDATED = "master_consolidated"


@dataclass(frozen=True, slots=True)
class BatchItemEvent:
    """Immutable progress event emitted to driving adapters (CLI/UI)."""

    kind: BatchItemEventKind
    message: str


@dataclass(frozen=True, slots=True)
class RunSynthesisRequest:
    """Immutable request DTO specifying synthesis run parameters."""

    url: str | None = None
    manifest: Path | None = None
    passes: int | None = None
    dry_run: bool = False
    force_reprocess: bool = False
    lookback: int | None = None
    channel_max_videos: int = DEFAULT_CHANNEL_MAX_VIDEOS
    scan_raw: bool = False
    crawl: bool = False
    llm_synthesis_providers: tuple[str, ...] | None = None
    llm_judge_providers: tuple[str, ...] | None = None
    channels: tuple[str, ...] = ()
    categories: tuple[str, ...] = ()
    video_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class RunSynthesisOutcome:
    """Immutable summary outcome returned by RunSynthesisUseCase."""

    status: RunExitStatus
    batch_id: BatchId | None = None
    completed: int = 0
    skipped: int = 0
    failed: int = 0
    total_items: int = 0
    dry_run: bool = False
    empty_sources: bool = False
    dry_run_validated: int = 0
    dry_run_total: int = 0
    manifest_display: str = ""
    scan_raw: bool = False


@dataclass(frozen=True, slots=True)
class RunSynthesisDependencies:
    """Strongly-typed dependency bundle injected into ``RunSynthesisUseCase``."""

    discovery_policy: DiscoveryPolicy
    preflight_checker: PreflightHealthChecker
    pipeline_factory: Callable[[], CresmoPipeline]
    discover_sources_factory: Callable[
        [MediaIngestionPort, Callable[[str], object] | None],
        DiscoverBatchSourcesUseCase,
    ]
    concat_master_factory: Callable[[VaultRepositoryPort], ConcatMasterUseCase]
    runtime_port: ProcessRuntimePort | None = None
    default_manifest_path: Path | None = None
