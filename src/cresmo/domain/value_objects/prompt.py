"""Prompt Value Objects for template identification, multi-turn messages, and few-shot formatting across Cresmo.

Conforms to:
    - ADR-036: Multi-Turn and Few-Shot ChatPrompt Domain Architecture
    - Spec: SOTA-KISS Fail-Fast Immutable Value Objects
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Final

from cresmo.domain.exceptions import DomainValidationError

CHAT_MESSAGE_KEY_ROLE: Final[str] = "role"
CHAT_MESSAGE_KEY_CONTENT: Final[str] = "content"
DEFAULT_PROMPT_SET_SLUG: Final[str] = "default"
PROMPT_SET_SLUG_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
MIN_PROMPT_VERSION: Final[int] = 1


@dataclass(frozen=True, slots=True)
class PromptSetId:
    """Validated slug identifier for a hierarchical prompt overlay set (ADR-085)."""

    value: str = DEFAULT_PROMPT_SET_SLUG

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise DomainValidationError("PromptSetId value must be a string.")
        normalized = self.value.strip().lower()
        if not PROMPT_SET_SLUG_PATTERN.fullmatch(normalized):
            raise DomainValidationError(
                f"Invalid PromptSetId '{self.value}': must match {PROMPT_SET_SLUG_PATTERN.pattern}."
            )
        object.__setattr__(self, "value", normalized)

    @classmethod
    def from_string(cls, raw: PromptSetId | str | None) -> PromptSetId:
        """Normalize string or PromptSetId into a validated PromptSetId (None -> default)."""
        if raw is None:
            return DEFAULT_PROMPT_SET_ID
        if isinstance(raw, PromptSetId):
            return raw
        return cls(raw)

    @classmethod
    def try_from_string_or_default(cls, raw: str | None) -> PromptSetId:
        """Convert an untrusted string into PromptSetId, falling back to default on invalid slugs."""
        if raw is None:
            return DEFAULT_PROMPT_SET_ID
        try:
            return cls(raw)
        except DomainValidationError:
            return DEFAULT_PROMPT_SET_ID

    def __str__(self) -> str:
        return self.value


DEFAULT_PROMPT_SET_ID: Final[PromptSetId] = PromptSetId(DEFAULT_PROMPT_SET_SLUG)


class PromptKey(StrEnum):
    """Canonical enumeration of all prompt template identifiers across Cresmo."""

    FLUID_PROSE = "fluid_prose"
    GAP_FILLER = "gap_filler"
    LONG_EXPANDER = "long_expander"
    WIDE_EXPANDER = "wide_expander"
    ATOMIC_INVENTORY = "atomic_inventory"
    JUDGE_ATOMIC_INVENTORY = "judge_atomic_inventory"
    ATOMIC_BATCH = "atomic_batch"
    RECONCILE_MOCS = "reconcile_mocs"
    RAW_INDEX_SUMMARY = "raw_index_summary"
    RAW_INDEX_CONCEPTS = "raw_index_concepts"
    RAW_INDEX_CONCEPTS_REWRITE = "raw_index_concepts_rewrite"
    RAW_INDEX_SYNTHESIS = "raw_index_synthesis"
    JUDGE_RAW_INDEX_SUMMARY = "judge_raw_index_summary"
    JUDGE_RAW_INDEX_CONCEPTS = "judge_raw_index_concepts"
    JUDGE_RAW_INDEX_SYNTHESIS = "judge_raw_index_synthesis"
    JUDGE_FLUID_PROSE = "judge_fluid_prose"
    JUDGE_GAP_FILLER = "judge_gap_filler"
    JUDGE_LONG_EXPANDER = "judge_long_expander"
    JUDGE_WIDE_EXPANDER = "judge_wide_expander"
    CRITIQUE_SYNTHESIS = "critique_synthesis"


class MessageRole(StrEnum):
    """Semantic role of a message turn in conversation with an LLM."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass(frozen=True)
class ChatMessage:
    """Immutable single message turn with fail-fast domain invariants."""

    role: MessageRole
    content: str

    def __post_init__(self) -> None:
        if not isinstance(self.content, str) or not self.content.strip():
            raise DomainValidationError("ChatMessage content cannot be empty.")


@dataclass(frozen=True)
class ChatPrompt:
    """Canonical multi-turn and few-shot prompt domain value object.

    Shields application and domain layers from vendor-specific message structures,
    unifying persona/system constraints, sequential few-shot examples, and dynamic
    turn interactions across all LLM inference engines.
    """

    messages: tuple[ChatMessage, ...]
    system_prompt: str | None = None
    prompt_name: str | None = None
    prompt_version: int | None = None

    def __post_init__(self) -> None:
        if not self.messages and (not self.system_prompt or not self.system_prompt.strip()):
            raise DomainValidationError(
                "ChatPrompt must have at least one message or system_prompt."
            )
        if self.prompt_name is not None:
            clean_name = self.prompt_name.strip()
            object.__setattr__(self, "prompt_name", clean_name or None)
        if self.prompt_version is not None and (
            isinstance(self.prompt_version, bool)
            or not isinstance(self.prompt_version, int)
            or self.prompt_version < MIN_PROMPT_VERSION
        ):
            raise DomainValidationError(
                f"ChatPrompt prompt_version must be an integer >= {MIN_PROMPT_VERSION}, "
                f"got {self.prompt_version!r}."
            )

    @classmethod
    def single_turn(
        cls,
        user_prompt: str,
        system_prompt: str | None = None,
        *,
        prompt_name: str | None = None,
        prompt_version: int | None = None,
    ) -> ChatPrompt:
        """Convenience factory creating a single-turn user prompt."""
        return cls(
            system_prompt=system_prompt,
            messages=(ChatMessage(role=MessageRole.USER, content=user_prompt),),
            prompt_name=prompt_name,
            prompt_version=prompt_version,
        )

    def to_dict_list(self) -> list[dict[str, str]]:
        """Serialize messages into standardized dictionary representation."""
        result: list[dict[str, str]] = []
        if self.system_prompt:
            result.append(
                {
                    CHAT_MESSAGE_KEY_ROLE: MessageRole.SYSTEM.value,
                    CHAT_MESSAGE_KEY_CONTENT: self.system_prompt,
                }
            )
        for msg in self.messages:
            result.append(
                {
                    CHAT_MESSAGE_KEY_ROLE: msg.role.value,
                    CHAT_MESSAGE_KEY_CONTENT: msg.content,
                }
            )
        return result
