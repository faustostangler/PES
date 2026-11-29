"""Application Use Case for incrementally indexing raw transcripts.

Extracts a concise key concept and a dense paratactic synthesis paragraph from raw transcripts,
appending the result incrementally to both the channel's semantic catalog (_canal.md) and
the global tabular index (brain.csv).

Conforms to:
- SPEC-001: Core Knowledge Synthesis Specifications
- ADR-001: Modular Monolith Domain Integrity
- ADR-011: Zero Hardcoded Tunables and Self-Healing Output Validation
- ADR-013: Iterative LLM-as-a-Judge Indexing Loops
- ADR-019: SOTA KISS Nomenclature & Value Objects
- ADR-028: Strict Rejection of Standalone Raw Indexing & Universal StageTranscript Contract
"""

from __future__ import annotations

from typing import Final

import structlog

from cresmo.application.ports import (
    ChannelTaxonomyPort,
    LlmJudgePort,
    LlmSynthesisPort,
    NoOpChannelTaxonomyPort,
    PromptProviderPort,
    VaultRepositoryPort,
)
from cresmo.application.use_cases.indexing.distiller import LLMTranscriptDistiller
from cresmo.domain.entities import StageTranscript, UserIdentity
from cresmo.domain.exceptions import DomainValidationError
from cresmo.domain.value_objects import (
    DEFAULT_LANGUAGE,
    ChannelName,
    RawIndexEntry,
)

logger = structlog.get_logger(__name__)

DEFAULT_MAX_CHARS_UNLIMITED: Final[int] = 0
DEFAULT_INDEXING_TEMPERATURE: Final[float] = 0.2
DEFAULT_INDEXING_MAX_REWRITES: Final[int] = 3
YOUTUBE_WATCH_URL_PREFIX: Final[str] = "https://youtube.com/watch?v="


class IndexRawTranscriptsUseCase:
    """Orchestrates paratactic conceptual indexing of media transcripts from clean fluid prose.

    Conforms to:
        - SPEC-001: Core Knowledge Synthesis Specifications (Incremental Indexing)
        - SPEC-011: Fluid Prose Detranscription and Gap Filler Decoupling
        - ADR-001: Modular Monolith Domain Integrity
        - ADR-011: Zero Hardcoded Tunables and Self-Healing Output Validation
        - ADR-028: Strict Rejection of Standalone Raw Indexing & Universal StageTranscript Contract

    Attributes:
        vault_port: Repository port for reading transcripts and appending indexes.
        llm_synthesis_port: LLM synthesis port for key concept and synthesis extraction.
        prompt_provider: Provider port supplying indexing prompt templates.
        max_chars: Maximum character limit from transcript body fed into LLM prompt (0 = full text).
        temperature: Generation sampling temperature.
        language: Target synthesis language.
        max_rewrites: Maximum corrective rewrite attempts if output violates formatting.
    """

    def __init__(
        self,
        vault_port: VaultRepositoryPort | None = None,
        llm_synthesis_port: LlmSynthesisPort | None = None,
        prompt_provider: PromptProviderPort | None = None,
        max_chars: int = DEFAULT_MAX_CHARS_UNLIMITED,
        temperature: float = DEFAULT_INDEXING_TEMPERATURE,
        language: str = DEFAULT_LANGUAGE,
        max_rewrites: int = DEFAULT_INDEXING_MAX_REWRITES,
        llm_judge_port: LlmJudgePort | None = None,
        taxonomy_port: ChannelTaxonomyPort | None = None,
    ) -> None:
        """Initialize IndexRawTranscriptsUseCase with required ports and tunables.

        Conforms to ADR-019, ADR-079, and ADR-080 (llm_synthesis_port & llm_judge_port symmetry).
        """
        if vault_port is None:
            raise ValueError("vault_port is required.")
        if llm_synthesis_port is None:
            raise ValueError("llm_synthesis_port is required.")
        if prompt_provider is None:
            raise ValueError("prompt_provider is required.")

        self.vault_port = vault_port
        self.llm_synthesis_port = llm_synthesis_port
        self.prompt_provider = prompt_provider
        self.max_chars = max_chars
        self.temperature = temperature
        self.language = language
        self.max_rewrites = max_rewrites
        self.llm_judge_port = llm_judge_port
        self.taxonomy_port: ChannelTaxonomyPort = taxonomy_port or NoOpChannelTaxonomyPort()

        self._distiller = LLMTranscriptDistiller(
            llm_synthesis_port=self.llm_synthesis_port,
            prompt_provider=self.prompt_provider,
            temperature=self.temperature,
            language=self.language,
            max_rewrites=self.max_rewrites,
            llm_judge_port=self.llm_judge_port,
        )

    def execute(
        self,
        transcript: StageTranscript,
        force: bool = False,
        user: UserIdentity | None = None,
    ) -> RawIndexEntry | None:
        """Index a single fluid transcript incrementally if not already indexed (Primary entrypoint).

        Conforms to ADR-028: strictly requires StageTranscript input. Standalone raw indexing is rejected.
        """
        if not isinstance(transcript, StageTranscript):
            raise DomainValidationError(
                f"IndexRawTranscriptsUseCase strictly requires StageTranscript, got: {type(transcript).__name__}"
            )

        video_id = transcript.content.id
        channel_name = ChannelName(transcript.channel.name)

        # ACL check: Avoid redundant token expenditure if already indexed
        if not force:
            indexed_ids = self.vault_port.get_indexed_video_ids_for_channel(channel_name)
            if video_id in indexed_ids:
                logger.info(
                    "[IndexRaw] Skipping already indexed transcript '%s' for channel '%s'.",
                    video_id.value,
                    channel_name,
                )
                return None

        title = transcript.content.title or video_id.value

        # Build prompt from bounded transcript excerpt to preserve context budget
        excerpt = transcript.content.text.strip()
        if self.max_chars > 0:
            excerpt = excerpt[: self.max_chars]

        try:
            concept = self._distiller.extract_concepts(
                video_id=video_id,
                title=title,
                text=excerpt,
                channel_name=channel_name,
                channel_id=transcript.channel.id,
                user=user,
            )
            summary = self._distiller.extract_summary(
                video_id=video_id,
                title=title,
                text=excerpt,
                channel_name=channel_name,
                channel_id=transcript.channel.id,
                user=user,
            )
            synthesis = self._distiller.extract_synthesis(
                video_id=video_id,
                title=title,
                excerpt=excerpt,
                summary=summary,
                channel_name=channel_name,
                channel_id=transcript.channel.id,
                user=user,
            )
        except Exception as exc:
            # Gracefully degrade on network/inference outage to prevent aborting batch runs
            logger.warning(
                "[IndexRaw] Skipped '%s' (%s) due to inference error: %s",
                video_id,
                channel_name,
                exc,
                exc_info=True,
            )
            return None

        url = (
            transcript.provenance.url
            if transcript.provenance.url
            else f"{YOUTUBE_WATCH_URL_PREFIX}{video_id}"
        )

        category = transcript.channel.category.strip() if transcript.channel.category else ""
        if not category:
            category, _ = self.taxonomy_port.classify(channel_name)

        entry = RawIndexEntry(
            video_id=transcript.content.id,
            url=url,
            title=title,
            channel_name=channel_name,
            key_concept=concept,
            synthesis=synthesis,
            channel_category=category,
        )

        # Dual output persistence: channel markdown index and global tabular catalog (brain.csv)
        self.vault_port.append_channel_index_entry(channel_name, entry)
        self.vault_port.append_brain_csv_entry(entry)

        logger.info(
            "[IndexRaw] Indexed '%s' | %s | '%s'",
            video_id,
            channel_name,
            concept,
        )
        return entry
