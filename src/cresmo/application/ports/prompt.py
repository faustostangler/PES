"""Hexagonal Prompt Provider Port and Null-Object implementation.

Conforms to:
- ADR-001: Modular Monolith Domain Integrity (Ports & Adapters)
- ADR-017: Context & Privacy Isolation
- ADR-022: Multi-Model Prompt Registry & Evaluation
- ADR-085: Taxonomy-Scoped Sparse Prompt Overlay
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any, Final

from cresmo.domain.value_objects import (
    DEFAULT_LANGUAGE,
    DEFAULT_PROMPT_SET_ID,
    ChatPrompt,
    PromptKey,
    PromptSetId,
)

_NOOP_JUDGE_SYSTEM_PROMPT: Final[str] = (
    "You are a rigorous, calibrated Quality Evaluation Judge for knowledge synthesis pipelines. "
    "You must return ONLY a valid JSON object matching the criteria structure."
)
_CTX_KEY_STAGE_NAME: Final[str] = "stage_name"
_CTX_KEY_CRITERIA_JSON: Final[str] = "criteria_json"
_EMPTY_JSON_ARRAY: Final[str] = "[]"
_CTX_KEY_SOURCE_TEXT: Final[str] = "source_text"
_CTX_KEY_CANDIDATE_TEXT: Final[str] = "candidate_text"


class PromptProviderPort(ABC):
    """Hexagonal Port for loading decoupled LLM prompt templates and skill specifications.

    Conforms to ADR-001, ADR-017, ADR-022, ADR-036, and ADR-085. Separates raw prompt
    templates from use cases, enabling versioning, sparse taxonomy overlays, and multi-model
    configuration via a unified dispatcher keyed by canonical PromptKey and PromptSetId.
    """

    @abstractmethod
    def get_prompt(
        self,
        key: PromptKey,
        *,
        prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID,
        **context: Any,
    ) -> ChatPrompt:
        """Dispatch prompt resolution by canonical PromptKey and optional PromptSetId.

        Args:
            key: Canonical prompt identifier from registry.
            prompt_set: Scoped PromptSetId resolving sparse taxonomy overlays.
            **context: Template variable substitutions (prompt-specific kwargs).

        Returns:
            Canonical ChatPrompt value object supporting multi-turn and few-shot messages.
        """
        raise NotImplementedError("Implement prompt dispatch contract.")

    def resolve_prompt_set(self, prompt_set: PromptSetId) -> PromptSetId:
        """Return ``prompt_set`` if registered as a prompt overlay, else ``DEFAULT_PROMPT_SET_ID``."""
        _ = prompt_set
        return DEFAULT_PROMPT_SET_ID


def _build_judge_noop_prompt(c: dict[str, Any]) -> tuple[str, str]:
    """Build standard null-object evaluation prompt across judge stages."""
    return (
        _NOOP_JUDGE_SYSTEM_PROMPT,
        f"Stage: {c.get(_CTX_KEY_STAGE_NAME, '')}\nRequired Criteria to Evaluate: {c.get(_CTX_KEY_CRITERIA_JSON, _EMPTY_JSON_ARRAY)}\n\n--- SOURCE REFERENCE TEXT ---\n{c.get(_CTX_KEY_SOURCE_TEXT, '')}\n\n--- CANDIDATE TEXT ---\n{c.get(_CTX_KEY_CANDIDATE_TEXT, '')}\n\nEvaluate now and output the JSON verdict.",
    )


_NOOP_BUILDERS: dict[PromptKey, Callable[[dict[str, Any]], tuple[str, str]]] = {
    PromptKey.FLUID_PROSE: lambda c: (
        f"You are Cresmo Fluid Prose Detranscriptor (cresmo-fluid-prose). Channel: {c.get('channel_name', '')}.",
        f"Transform raw transcript into clean, continuous fluid prose in third-person neutral narrative:\nFile: {c.get('file_name', '')}\n\nTranscript:\n{c.get('raw_text', '')}",
    ),
    PromptKey.GAP_FILLER: lambda c: (
        f"You are Cresmo Expander. Enrich transcript for {c.get('channel_name', '')}.",
        f"Pass {c.get('pass_num', 1)} of {c.get('total_passes', 1)} for {c.get('channel_name', '')} (file: {c.get('file_name', '')}):\nRaw transcript:\n{c.get('raw_text', '')}\nCurrent text:\n{c.get('current_text', '')}",
    ),
    PromptKey.LONG_EXPANDER: lambda c: (
        f"You are Cresmo Long-Expander. Language: {c.get('language', DEFAULT_LANGUAGE)}.",
        f"Pass {c.get('pass_num', 1)} of {c.get('total_passes', 1)} for {c.get('channel_name', '')}:\nSource text:\n{c.get('raw_text', '')}\nCurrent text:\n{c.get('current_text', '')}",
    ),
    PromptKey.WIDE_EXPANDER: lambda c: (
        f"You are Cresmo Wide-Expander. Language: {c.get('language', DEFAULT_LANGUAGE)}.",
        f"Pass {c.get('pass_num', 1)} of {c.get('total_passes', 1)} for {c.get('channel_name', '')}:\nSource text:\n{c.get('raw_text', '')}\nCurrent text:\n{c.get('current_text', '')}",
    ),
    PromptKey.ATOMIC_INVENTORY: lambda c: (
        "You are Cresmo Atomic Inventory Specialist (cresmo-atomic).",
        f'Source Content Title: {c.get("content_title", "")}\nSource Channel: {c.get("channel_name", "")}\n\nSource Context:\n{c.get("compendium_body", "")}\n\nOutput strictly a JSON array of candidate entities: [{{"title": "...", "type": "entity|concept|event|process"}}]',
    ),
    PromptKey.JUDGE_ATOMIC_INVENTORY: lambda c: (
        "You are an impartial evaluator assessing candidate entity extraction. Respond strictly with 'true' or 'false'.",
        f"Content Title: {c.get('content_title', '')}\nChannel: {c.get('channel_name', '')}\n\nContext:\n{c.get('compendium_body', '')}\n\nCandidate Inventory:\n{c.get('inventory_json', '')}\n\nDoes the candidate inventory strictly satisfy all ontological, factual, and typographical criteria? Respond ONLY with 'true' or 'false'.",
    ),
    PromptKey.ATOMIC_BATCH: lambda c: (
        "You are Cresmo Atomic Note Synthesizer (cresmo-atomic).",
        f"Source Content Title: {c.get('content_title', '')}\nSource Channel: {c.get('channel_name', '')}\n\nSource Context:\n{c.get('compendium_body', '')}\n\nTarget Entities to Synthesize in this batch:\n{c.get('targets_json', '')}\n\nOutput strictly a JSON array of note objects.",
    ),
    PromptKey.RECONCILE_MOCS: lambda c: (
        "You are Cresmo MOC Manager (cresmo-moc-manager).",
        f"Atomic Notes in Vault:\n{c.get('notes_json', '')}\n\nOutput strictly a JSON array of MOC objects.",
    ),
    PromptKey.RAW_INDEX_SUMMARY: lambda c: (
        f"You are Cresmo Indexer. Language: {c.get('language', DEFAULT_LANGUAGE)}.",
        f"Title: {c.get('content_title', '')}\nExcerpt:\n{c.get('transcript_excerpt', '')}",
    ),
    PromptKey.RAW_INDEX_CONCEPTS: lambda c: (
        f"You are Cresmo Concept Extractor. Language: {c.get('language', DEFAULT_LANGUAGE)}.",
        f"Title: {c.get('content_title', '')}\nExcerpt:\n{c.get('transcript_excerpt', '')}",
    ),
    PromptKey.RAW_INDEX_CONCEPTS_REWRITE: lambda c: (
        "",
        f"Rewrite concepts conforming to rules: {c.get('previous_output', '')}",
    ),
    PromptKey.RAW_INDEX_SYNTHESIS: lambda c: (
        f"You are Cresmo Synthesizer. Language: {c.get('language', DEFAULT_LANGUAGE)}.",
        f"Title: {c.get('content_title', '')}\nSummary:\n{c.get('summary', '')}",
    ),
    PromptKey.JUDGE_RAW_INDEX_SUMMARY: lambda c: (
        f"You are Judge. Language: {c.get('language', DEFAULT_LANGUAGE)}.",
        f"Title: {c.get('content_title', '')}\nExcerpt:\n{c.get('transcript_excerpt', '')}\nSummary:\n{c.get('summary', '')}",
    ),
    PromptKey.JUDGE_RAW_INDEX_CONCEPTS: lambda c: (
        f"You are Judge. Language: {c.get('language', DEFAULT_LANGUAGE)}.",
        f"Title: {c.get('content_title', '')}\nExcerpt:\n{c.get('transcript_excerpt', '')}\nConcepts:\n{c.get('concepts', '')}",
    ),
    PromptKey.JUDGE_RAW_INDEX_SYNTHESIS: lambda c: (
        f"You are Judge. Language: {c.get('language', DEFAULT_LANGUAGE)}.",
        f"Title: {c.get('content_title', '')}\nExcerpt:\n{c.get('transcript_excerpt', '')}\nSynthesis:\n{c.get('synthesis', '')}",
    ),
    PromptKey.JUDGE_FLUID_PROSE: _build_judge_noop_prompt,
    PromptKey.JUDGE_GAP_FILLER: _build_judge_noop_prompt,
    PromptKey.JUDGE_LONG_EXPANDER: _build_judge_noop_prompt,
    PromptKey.JUDGE_WIDE_EXPANDER: _build_judge_noop_prompt,
    PromptKey.CRITIQUE_SYNTHESIS: lambda c: (
        "You are an expert editorial director. Analyze the quality evaluation failure verdict and synthesize at most 3 concise, direct, imperative corrective directives for the generative model to follow on its retry attempt. Output ONLY the directives, with zero preamble.",
        f"Stage '{c.get('stage_name', '')}' failed quality evaluation with overall score {c.get('overall_score', '')}.\nCriteria Failures:\n{c.get('criteria_failures', '')}\n\nPlease output concise, direct instructions to fix these defects:",
    ),
}


class NoOpPromptProviderPort(PromptProviderPort):
    """Hermetic Null-Object implementation of PromptProviderPort for testing and fallback."""

    def get_prompt(
        self,
        key: PromptKey,
        *,
        prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID,
        **context: Any,
    ) -> ChatPrompt:
        """Format basic system and user prompts without external template dependencies."""
        builder = _NOOP_BUILDERS.get(key)
        if builder is None:
            raise ValueError(f"Unsupported prompt key: {key}")
        sys_inst, user_prompt = builder(context)
        prompt_name = f"{prompt_set.value}/cresmo-{key.value.replace('_', '-')}"
        return ChatPrompt.single_turn(
            user_prompt=user_prompt,
            system_prompt=sys_inst,
            prompt_name=prompt_name,
        )
