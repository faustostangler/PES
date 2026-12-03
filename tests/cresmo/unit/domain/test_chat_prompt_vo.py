"""Unit tests for ChatMessage, MessageRole, PromptKey, and ChatPrompt value objects.

Conforms to:
    - ADR-036: Multi-Turn and Few-Shot ChatPrompt Domain Architecture
    - Spec: SOTA-KISS Fail-Fast Immutable Value Objects
"""

from __future__ import annotations

import pytest

from cresmo.domain.exceptions import DomainValidationError
from cresmo.domain.value_objects.prompt import (
    DEFAULT_PROMPT_SET_ID,
    DEFAULT_PROMPT_SET_SLUG,
    ChatMessage,
    ChatPrompt,
    MessageRole,
    PromptKey,
    PromptSetId,
)


class TestPromptKeyAndMessageRole:
    """Test suite verifying PromptKey and MessageRole enumerations."""

    def test_prompt_key_values(self) -> None:
        expected = {
            PromptKey.FLUID_PROSE: "fluid_prose",
            PromptKey.GAP_FILLER: "gap_filler",
            PromptKey.LONG_EXPANDER: "long_expander",
            PromptKey.WIDE_EXPANDER: "wide_expander",
            PromptKey.ATOMIC_INVENTORY: "atomic_inventory",
            PromptKey.JUDGE_ATOMIC_INVENTORY: "judge_atomic_inventory",
            PromptKey.ATOMIC_BATCH: "atomic_batch",
            PromptKey.RECONCILE_MOCS: "reconcile_mocs",
            PromptKey.RAW_INDEX_SUMMARY: "raw_index_summary",
            PromptKey.RAW_INDEX_CONCEPTS: "raw_index_concepts",
            PromptKey.RAW_INDEX_CONCEPTS_REWRITE: "raw_index_concepts_rewrite",
            PromptKey.RAW_INDEX_SYNTHESIS: "raw_index_synthesis",
            PromptKey.JUDGE_RAW_INDEX_SUMMARY: "judge_raw_index_summary",
            PromptKey.JUDGE_RAW_INDEX_CONCEPTS: "judge_raw_index_concepts",
            PromptKey.JUDGE_RAW_INDEX_SYNTHESIS: "judge_raw_index_synthesis",
            PromptKey.JUDGE_FLUID_PROSE: "judge_fluid_prose",
            PromptKey.JUDGE_GAP_FILLER: "judge_gap_filler",
            PromptKey.CRITIQUE_SYNTHESIS: "critique_synthesis",
        }
        for key, val in expected.items():
            assert key.value == val
        assert not hasattr(PromptKey, "GAP_FILLER_REFINE")

    def test_message_role_values(self) -> None:
        assert MessageRole.SYSTEM.value == "system"
        assert MessageRole.USER.value == "user"
        assert MessageRole.ASSISTANT.value == "assistant"


class TestChatMessageValueObject:
    """Test suite verifying ChatMessage invariants."""

    def test_valid_chat_message_creation(self) -> None:
        msg = ChatMessage(role=MessageRole.USER, content="Hello model")
        assert msg.role == MessageRole.USER
        assert msg.content == "Hello model"

    @pytest.mark.parametrize("empty_content", ["", "   ", "\t\n"])
    def test_empty_content_raises_domain_validation_error(self, empty_content: str) -> None:
        with pytest.raises(
            DomainValidationError,
            match=r"^ChatMessage content cannot be empty\.$",
        ):
            ChatMessage(role=MessageRole.USER, content=empty_content)

    def test_non_string_content_raises_domain_validation_error(self) -> None:
        with pytest.raises(
            DomainValidationError,
            match=r"^ChatMessage content cannot be empty\.$",
        ):
            ChatMessage(role=MessageRole.USER, content=123)  # type: ignore[arg-type]

    def test_message_is_immutable(self) -> None:
        msg = ChatMessage(role=MessageRole.ASSISTANT, content="I am here")
        with pytest.raises(AttributeError):
            msg.content = "Changed"  # type: ignore[misc]


class TestChatPromptValueObject:
    """Test suite verifying ChatPrompt invariants and capabilities."""

    def test_single_turn_factory(self) -> None:
        prompt = ChatPrompt.single_turn(
            user_prompt="Summarize this text",
            system_prompt="You are a senior analyst",
        )
        assert prompt.system_prompt == "You are a senior analyst"
        assert len(prompt.messages) == 1
        assert prompt.messages[0].role == MessageRole.USER
        assert prompt.messages[0].content == "Summarize this text"

    def test_multi_turn_with_few_shots(self) -> None:
        prompt = ChatPrompt(
            system_prompt="Strict style guide",
            messages=(
                ChatMessage(role=MessageRole.USER, content="Raw 1"),
                ChatMessage(role=MessageRole.ASSISTANT, content="Clean 1"),
                ChatMessage(role=MessageRole.USER, content="Raw 2"),
            ),
        )
        assert len(prompt.messages) == 3
        assert prompt.messages[-1].content == "Raw 2"

    def test_system_prompt_only_is_valid(self) -> None:
        prompt = ChatPrompt(messages=(), system_prompt="System only instruction")
        assert prompt.system_prompt == "System only instruction"
        assert prompt.messages == ()

    @pytest.mark.parametrize("invalid_sys", [None, "", "   ", "\t"])
    def test_empty_messages_and_empty_system_raises_validation_error(
        self, invalid_sys: str | None
    ) -> None:
        with pytest.raises(
            DomainValidationError,
            match=r"^ChatPrompt must have at least one message or system_prompt\.$",
        ):
            ChatPrompt(messages=(), system_prompt=invalid_sys)

    def test_to_dict_list_with_system_prompt_and_messages(self) -> None:
        prompt = ChatPrompt(
            system_prompt="Act as editor",
            messages=(
                ChatMessage(role=MessageRole.USER, content="Text to edit"),
                ChatMessage(role=MessageRole.ASSISTANT, content="Edited text"),
            ),
        )
        dict_list = prompt.to_dict_list()
        assert dict_list == [
            {"role": "system", "content": "Act as editor"},
            {"role": "user", "content": "Text to edit"},
            {"role": "assistant", "content": "Edited text"},
        ]

    def test_to_dict_list_without_system_prompt(self) -> None:
        prompt = ChatPrompt(
            messages=(ChatMessage(role=MessageRole.USER, content="Hello"),),
            system_prompt=None,
        )
        dict_list = prompt.to_dict_list()
        assert dict_list == [
            {"role": "user", "content": "Hello"},
        ]

    def test_chat_prompt_provenance_defaults_and_validation(self) -> None:
        default_prompt = ChatPrompt.single_turn("Hi")
        assert default_prompt.prompt_name is None
        assert default_prompt.prompt_version is None

        provenance_prompt = ChatPrompt.single_turn(
            "Hi",
            system_prompt="Sys",
            prompt_name="tech_ai/cresmo-gap-filler",
            prompt_version=3,
        )
        assert provenance_prompt.prompt_name == "tech_ai/cresmo-gap-filler"
        assert provenance_prompt.prompt_version == 3

        blank_name_prompt = ChatPrompt.single_turn("Hi", prompt_name="   ")
        assert blank_name_prompt.prompt_name is None

        min_version_prompt = ChatPrompt.single_turn("Hi", prompt_version=1)
        assert min_version_prompt.prompt_version == 1

        with pytest.raises(DomainValidationError, match="prompt_version"):
            ChatPrompt.single_turn("Hi", prompt_version=0)

        with pytest.raises(DomainValidationError, match="prompt_version"):
            ChatPrompt.single_turn("Hi", prompt_version=True)


class TestPromptSetIdValueObject:
    """Test suite verifying PromptSetId invariants and normalization (ADR-085)."""

    def test_default_prompt_set_constants(self) -> None:
        assert DEFAULT_PROMPT_SET_SLUG == "default"
        assert DEFAULT_PROMPT_SET_ID.value == "default"
        assert str(DEFAULT_PROMPT_SET_ID) == "default"

    @pytest.mark.parametrize(
        ("raw_value", "expected"),
        [
            ("default", "default"),
            ("  Tech_AI  ", "tech_ai"),
            ("politics-br", "politics-br"),
            ("a", "a"),
            ("set123", "set123"),
        ],
    )
    def test_valid_prompt_set_id_normalization(self, raw_value: str, expected: str) -> None:
        ps = PromptSetId(raw_value)
        assert ps.value == expected
        assert str(ps) == expected
        assert PromptSetId.from_string(raw_value) == ps
        assert PromptSetId.from_string(ps) is ps

    def test_from_string_none_returns_default(self) -> None:
        assert PromptSetId.from_string(None) == DEFAULT_PROMPT_SET_ID

    @pytest.mark.parametrize(
        "invalid_value",
        [
            "",
            "   ",
            "tech/ai",
            "../etc",
            "tech\\ai",
            "-leading-dash",
            "_leading_underscore",
            "has space",
            "a" * 65,
        ],
    )
    def test_invalid_prompt_set_id_raises_domain_validation_error(self, invalid_value: str) -> None:
        with pytest.raises(DomainValidationError, match=r"^Invalid PromptSetId .*: must match "):
            PromptSetId(invalid_value)

    def test_non_string_prompt_set_id_raises_domain_validation_error(self) -> None:
        with pytest.raises(
            DomainValidationError,
            match=r"^PromptSetId value must be a string\.$",
        ):
            PromptSetId(123)  # type: ignore[arg-type]

    def test_try_from_string_or_default_falls_back_safely(self) -> None:
        assert PromptSetId.try_from_string_or_default("  Tech_AI ") == PromptSetId("tech_ai")
        assert PromptSetId.try_from_string_or_default("../bad/path") == DEFAULT_PROMPT_SET_ID
        assert PromptSetId.try_from_string_or_default(None) == DEFAULT_PROMPT_SET_ID
