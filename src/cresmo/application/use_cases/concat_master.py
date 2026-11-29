"""Use case for consolidating enriched compendiums into master RAG files per channel.

Aggregates markdown compendiums in ascending chronological order (oldest first)
up to the configured word limit without splitting files in the middle. Generates
sequentially numbered master documents per channel category.

Conforms to:
- ADR-001: Modular Monolith Domain Integrity
- SPEC-001: Core Knowledge Synthesis Specifications
"""

from __future__ import annotations

from typing import Final

from cresmo.application.ports import (
    ChannelTaxonomyPort,
    NoOpChannelTaxonomyPort,
    VaultRepositoryPort,
)
from cresmo.application.services.frontmatter import parse_frontmatter
from cresmo.domain.stage_registry import StageName
from cresmo.domain.value_objects import (
    ChannelName,
    CompendiumRolloverPolicy,
    ContentId,
    MasterDocumentResult,
)
from cresmo.domain.value_objects.constants import HIDDEN_OR_INTERNAL_PREFIXES

CHUNK_SEPARATOR: str = "\n\n---\n\n"
SENTINEL_FALLBACK_SORT_DATE: int = 99_999_999
MIN_NUMERIC_DATE_LENGTH: Final[int] = 4
MAX_NUMERIC_DATE_LENGTH: Final[int] = 8
DEFAULT_ENCODING: Final[str] = "utf-8"

_META_KEY_VIDEO_DATE: Final[str] = "video_date"
_META_KEY_CHANNEL_CATEGORY: Final[str] = "channel_category"
_META_KEY_VIDEO_ID: Final[str] = "video_id"


def parse_metadata_from_content(
    content: str,
    channel_name: ChannelName,
    fallback_stem: str,
    taxonomy_port: ChannelTaxonomyPort | None = None,
) -> tuple[int, str, ContentId]:
    """Extract (video_date, channel_category, video_id) from YAML frontmatter.

    Args:
        content: Raw markdown document content.
        channel_name: Creator channel name used for deterministic fallback classification.
        fallback_stem: Filename stem fallback when video_id frontmatter is absent.
        taxonomy_port: Optional taxonomy classification port for fallback resolution.

    Returns:
        Tuple of (date_integer, category_string, video_id ContentId).
    """
    _, metadata = parse_frontmatter(content)

    raw_date = str(metadata.get(_META_KEY_VIDEO_DATE, "")).strip()
    sort_date = (
        int(raw_date)
        if raw_date.isdigit()
        and MIN_NUMERIC_DATE_LENGTH <= len(raw_date) <= MAX_NUMERIC_DATE_LENGTH
        else SENTINEL_FALLBACK_SORT_DATE
    )

    raw_category = metadata.get(_META_KEY_CHANNEL_CATEGORY)
    if raw_category is not None and str(raw_category).strip():
        category = str(raw_category).strip()
    else:
        resolved_taxonomy = taxonomy_port or NoOpChannelTaxonomyPort()
        category, _ = resolved_taxonomy.classify(channel_name)

    raw_vid = metadata.get(_META_KEY_VIDEO_ID)
    raw_video_id = (
        str(raw_vid).strip() if raw_vid is not None and str(raw_vid).strip() else fallback_stem
    )
    video_id = ContentId.from_string(raw_video_id)

    return sort_date, category, video_id


class ConcatMasterUseCase:
    """Consolidates enriched compendiums into sequential master documents for RAG.

    Conforms to:
    - SPEC-001: Core Knowledge Synthesis Specifications
    - ADR-001: Modular Monolith Domain Integrity
    - ADR-019: Primary execute() method unification and ChannelName Value Object
    """

    def __init__(
        self,
        vault_port: VaultRepositoryPort,
        rollover_policy: CompendiumRolloverPolicy | None = None,
        taxonomy_port: ChannelTaxonomyPort | None = None,
    ) -> None:
        """Initialize use case with vault port, compendium rollover policy, and taxonomy port.

        Args:
            vault_port: Port providing file read and master document write capabilities.
            rollover_policy: Domain policy defining maximum word budget before rollover.
            taxonomy_port: Port classifying channels into macro taxonomy categories.
        """
        self.vault_port = vault_port
        self.rollover_policy: CompendiumRolloverPolicy = (
            rollover_policy if rollover_policy is not None else CompendiumRolloverPolicy()
        )
        self.taxonomy_port = taxonomy_port or NoOpChannelTaxonomyPort()

    def execute(
        self,
        channel_name: ChannelName,
        max_words: int | None = None,
    ) -> list[MasterDocumentResult]:
        """Aggregate all enriched files for a specific channel into sequential master files (Primary Entrypoint).

        Args:
            channel_name: Name of the channel whose enriched documents to aggregate (ChannelName Value Object).
            max_words: Optional word limit override (defaults to rollover_policy.max_words).

        Returns:
            List of MasterDocumentResult value objects representing created parts.
        """
        effective_max = max_words if max_words is not None else self.rollover_policy.max_words
        files = self.vault_port.get_stage_files_for_channel(StageName.WIDE_EXPANDER, channel_name)
        if not files:
            return []

        # Read and inspect each file's date, category, and words
        docs: list[tuple[int, str, str, ContentId, int]] = []
        resolved_category: str | None = None

        for file_path in files:
            try:
                content = file_path.read_text(encoding=DEFAULT_ENCODING).strip()
            except OSError:
                continue
            if not content:
                continue

            sort_date, category, video_id = parse_metadata_from_content(
                content=content,
                channel_name=channel_name,
                fallback_stem=file_path.stem,
                taxonomy_port=self.taxonomy_port,
            )
            if resolved_category is None:
                resolved_category = category

            word_count = len(content.split())
            docs.append((sort_date, file_path.name, content, video_id, word_count))

        if not docs or resolved_category is None:
            return []

        # Chronological sort: oldest first (ascending by sort_date, then file name)
        docs.sort(key=lambda doc_tuple: (doc_tuple[0], doc_tuple[1]))

        channel_category = resolved_category

        # Group documents into parts without ever splitting a single file
        parts: list[list[tuple[str, ContentId, int]]] = []
        current_part: list[tuple[str, ContentId, int]] = []
        current_part_words = 0

        for _, _, content, video_id, doc_words in docs:
            if current_part_words + doc_words > effective_max and current_part:
                parts.append(current_part)
                current_part = [(content, video_id, doc_words)]
                current_part_words = doc_words
            else:
                current_part.append((content, video_id, doc_words))
                current_part_words += doc_words

        if current_part:
            parts.append(current_part)

        # Clear prior master parts for this channel
        self.vault_port.clear_master_documents_for_channel(
            channel_name=channel_name,
            channel_category=channel_category,
        )

        results: list[MasterDocumentResult] = []
        for part_num, part_docs in enumerate(parts, start=1):
            merged_content = CHUNK_SEPARATOR.join(doc[0] for doc in part_docs) + "\n"
            total_words = len(merged_content.split())
            video_ids: tuple[ContentId, ...] = tuple(doc[1] for doc in part_docs)

            out_path = self.vault_port.save_master_document(
                channel_name=channel_name,
                channel_category=channel_category,
                part_number=part_num,
                content=merged_content,
            )

            results.append(
                MasterDocumentResult(
                    channel_name=channel_name,
                    channel_category=channel_category,
                    output_path=out_path,
                    part_number=part_num,
                    word_count=total_words,
                    document_count=len(part_docs),
                    video_ids=video_ids,
                )
            )

        return results

    def execute_all(
        self,
        max_words: int | None = None,
    ) -> dict[str, list[MasterDocumentResult]]:
        """Discover all channel subdirectories in wide_expander/ and aggregate each channel.

        Returns:
            Mapping of channel names to their generated MasterDocumentResult lists.
        """
        terminal_stage_root = self.vault_port.resolve_stage_dir(StageName.WIDE_EXPANDER)
        if not terminal_stage_root.exists() or not terminal_stage_root.is_dir():
            return {}

        channel_dirs = sorted(
            d.name
            for d in terminal_stage_root.iterdir()
            if d.is_dir() and not d.name.startswith(HIDDEN_OR_INTERNAL_PREFIXES)
        )
        all_results: dict[str, list[MasterDocumentResult]] = {}

        for channel_name in channel_dirs:
            channel_results = self.execute(
                channel_name=ChannelName(channel_name), max_words=max_words
            )
            if channel_results:
                all_results[channel_name] = channel_results

        return all_results
