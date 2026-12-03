"""Unit tests for LangfusePromptProvider adapter.

Conforms to ADR-014 and ADR-017:
    - Verifies prompt compilation using remote Langfuse client when reachable.
    - Verifies guaranteed availability fallback to JsonPromptProvider when offline or failing.
    - Verifies prompt version tracking.
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from langfuse.api.core import ApiError

from cresmo.application.ports import PromptProviderPort
from cresmo.domain.value_objects import ChannelName, PromptKey, PromptSetId
from cresmo.domain.value_objects.prompt import ChatPrompt
from cresmo.infrastructure.adapters.prompts.catalog import PromptCatalog, PromptSpec
from cresmo.infrastructure.adapters.prompts.json_provider import JsonPromptProvider
from cresmo.infrastructure.adapters.prompts.langfuse_provider import LangfusePromptProvider


class TestLangfusePromptProvider:
    """Test suite for LangfusePromptProvider."""

    @pytest.fixture
    def fallback_provider(self) -> JsonPromptProvider:
        return JsonPromptProvider()

    def test_fallback_when_langfuse_client_is_none(
        self, fallback_provider: JsonPromptProvider
    ) -> None:
        provider = LangfusePromptProvider(
            langfuse_client=None,
            fallback_provider=fallback_provider,
            label="production",
        )
        prompt_res = provider.get_prompt(
            PromptKey.GAP_FILLER,
            pass_num=1,
            total_passes=3,
            channel_name=ChannelName("sandeco"),
            file_name="ep01.md",
            raw_text="Sample raw transcript.",
        )
        sys_inst = prompt_res.system_prompt or ""
        prompt = prompt_res.messages[-1].content
        assert isinstance(sys_inst, str)
        assert isinstance(prompt, str)
        assert len(sys_inst) > 0
        assert len(prompt) > 0
        assert "Sample raw transcript." in prompt

    def test_remote_langfuse_get_chat_prompt_resolves_system_and_user(self) -> None:
        mock_client = MagicMock()
        mock_prompt_obj = MagicMock()
        mock_prompt_obj.compile.return_value = [
            {"role": "system", "content": "System directive from Langfuse Cloud Chat"},
            {"role": "user", "content": "User input payload compiled from Langfuse Cloud"},
        ]
        mock_prompt_obj.version = 3
        mock_client.get_prompt.return_value = mock_prompt_obj

        mock_fallback = MagicMock(spec=PromptProviderPort)
        mock_fallback.get_prompt.return_value = ChatPrompt.single_turn(
            user_prompt="fallback_user", system_prompt="fallback_sys"
        )

        provider = LangfusePromptProvider(
            langfuse_client=mock_client,
            fallback_provider=mock_fallback,
            label="production",
        )

        prompt_res = provider.get_prompt(
            PromptKey.GAP_FILLER,
            pass_num=1,
            total_passes=3,
            channel_name=ChannelName("sandeco"),
            file_name="ep01.md",
            raw_text="Sample transcript text.",
        )
        sys_inst = prompt_res.system_prompt or ""
        prompt = prompt_res.messages[-1].content

        assert sys_inst == "System directive from Langfuse Cloud Chat"
        assert prompt == "User input payload compiled from Langfuse Cloud"
        assert prompt_res.prompt_name == "default/cresmo-gap-filler"
        assert prompt_res.prompt_version == 3
        mock_client.get_prompt.assert_called_once()
        args, kwargs = mock_client.get_prompt.call_args
        assert args[0] == "default/cresmo-gap-filler"
        assert kwargs["label"] == "production"
        assert kwargs["type"] == "chat"
        # Strict Lazy Fallback (ADR-017 / ADR-026 Rule 19): Zero happy-path fallback execution
        mock_fallback.get_prompt.assert_not_called()

    def test_remote_langfuse_sparse_overlay_fetches_exact_virtual_folder_with_zero_404(
        self,
    ) -> None:
        """Overridden key fetches '<prompt_set>/cresmo-*'; inherited key fetches 'default/cresmo-*' directly."""
        tech_set = PromptSetId("tech_ai")
        default_specs = {
            k: PromptSpec(
                key=k,
                description="def",
                system_prompt="s",
                user_prompt="u",
            )
            for k in PromptKey
        }
        tech_specs = dict(default_specs)
        tech_specs[PromptKey.GAP_FILLER] = PromptSpec(
            key=PromptKey.GAP_FILLER,
            prompt_set=tech_set,
            description="tech",
            system_prompt="s",
            user_prompt="u",
        )
        catalog = PromptCatalog(
            {
                PromptSetId("default"): default_specs,
                tech_set: tech_specs,
            }
        )

        mock_fallback = MagicMock(spec=PromptProviderPort)
        mock_fallback.catalog = catalog
        mock_fallback.default_language = "Português do Brasil"
        mock_fallback.resolve_prompt_set.return_value = tech_set

        mock_prompt_obj = MagicMock()
        mock_prompt_obj.compile.return_value = [
            {"role": "system", "content": "Remote Sys"},
            {"role": "user", "content": "Remote Usr"},
        ]
        mock_prompt_obj.version = 7
        mock_client = MagicMock()
        mock_client.get_prompt.return_value = mock_prompt_obj

        provider = LangfusePromptProvider(
            langfuse_client=mock_client,
            fallback_provider=mock_fallback,
            label="production",
        )

        # 1) Overridden key -> exactly 1 GET on tech_ai/cresmo-gap-filler
        overridden_res = provider.get_prompt(
            PromptKey.GAP_FILLER,
            prompt_set=tech_set,
            raw_text="Source",
        )
        assert mock_client.get_prompt.call_args_list[0].args[0] == "tech_ai/cresmo-gap-filler"
        assert overridden_res.prompt_name == "tech_ai/cresmo-gap-filler"
        assert overridden_res.prompt_version == 7

        # 2) Inherited key -> exactly 1 GET on default/cresmo-fluid-prose (Zero 404 probe!)
        inherited_res = provider.get_prompt(
            PromptKey.FLUID_PROSE,
            prompt_set=tech_set,
            raw_text="Raw",
        )
        assert mock_client.get_prompt.call_args_list[1].args[0] == "default/cresmo-fluid-prose"
        assert inherited_res.prompt_name == "default/cresmo-fluid-prose"
        assert inherited_res.prompt_version == 7
        assert mock_client.get_prompt.call_count == 2
        mock_fallback.get_prompt.assert_not_called()

    def test_remote_langfuse_lazy_fallback_when_compiled_messages_invalid(self) -> None:
        """When Langfuse returns non-chat structure, gracefully trigger lazy fallback."""
        mock_client = MagicMock()
        mock_prompt_obj = MagicMock()
        mock_prompt_obj.compile.return_value = "invalid non-list structure"
        mock_client.get_prompt.return_value = mock_prompt_obj

        mock_fallback = MagicMock(spec=PromptProviderPort)
        mock_fallback.get_prompt.return_value = ChatPrompt.single_turn(
            user_prompt="fallback_user", system_prompt="fallback_sys"
        )

        provider = LangfusePromptProvider(
            langfuse_client=mock_client,
            fallback_provider=mock_fallback,
            label="production",
        )

        prompt_res = provider.get_prompt(
            PromptKey.GAP_FILLER,
            pass_num=1,
            total_passes=3,
            channel_name=ChannelName("sandeco"),
            file_name="ep01.md",
            raw_text="Sample transcript text.",
        )
        sys_inst = prompt_res.system_prompt or ""
        prompt = prompt_res.messages[-1].content

        assert sys_inst == "fallback_sys"
        assert prompt == "fallback_user"
        mock_fallback.get_prompt.assert_called_once()

    def test_resilience_when_langfuse_client_raises_network_error(
        self, fallback_provider: JsonPromptProvider
    ) -> None:
        mock_client = MagicMock()
        mock_client.get_prompt.side_effect = RuntimeError("Langfuse API connection timeout")

        provider = LangfusePromptProvider(
            langfuse_client=mock_client,
            fallback_provider=fallback_provider,
            label="production",
        )

        # Must not raise RuntimeError; must gracefully fall back
        prompt_res = provider.get_prompt(
            PromptKey.GAP_FILLER,
            pass_num=1,
            total_passes=3,
            channel_name=ChannelName("sandeco"),
            file_name="ep01.md",
            raw_text="Ground truth text.",
        )
        sys_inst = prompt_res.system_prompt or ""
        prompt = prompt_res.messages[-1].content

        assert isinstance(sys_inst, str)
        assert isinstance(prompt, str)
        assert len(sys_inst) > 0
        assert "Ground truth text." in prompt

    def test_resilience_when_langfuse_raises_not_found_404(
        self, fallback_provider: JsonPromptProvider
    ) -> None:
        """ApiError(404) means the prompt hasn't been created in Langfuse yet.

        Must fall back silently (with a WARNING, not an exception).
        """
        mock_client = MagicMock()
        mock_client.get_prompt.side_effect = ApiError(status_code=404, body="Not Found")

        provider = LangfusePromptProvider(
            langfuse_client=mock_client,
            fallback_provider=fallback_provider,
            label="production",
        )

        prompt_res = provider.get_prompt(
            PromptKey.GAP_FILLER,
            pass_num=1,
            total_passes=3,
            channel_name=ChannelName("sandeco"),
            file_name="ep01.md",
            raw_text="Fallback text on 404.",
        )
        sys_inst = prompt_res.system_prompt or ""
        prompt = prompt_res.messages[-1].content

        assert isinstance(sys_inst, str)
        assert isinstance(prompt, str)
        assert "Fallback text on 404." in prompt

    def test_resilience_when_langfuse_raises_api_error_non_404(
        self, fallback_provider: JsonPromptProvider
    ) -> None:
        """ApiError with a non-404 status (e.g. 500) must also fall back gracefully."""
        mock_client = MagicMock()
        mock_client.get_prompt.side_effect = ApiError(status_code=500, body="Internal Server Error")

        provider = LangfusePromptProvider(
            langfuse_client=mock_client,
            fallback_provider=fallback_provider,
            label="production",
        )

        prompt_res = provider.get_prompt(
            PromptKey.GAP_FILLER,
            pass_num=1,
            total_passes=3,
            channel_name=ChannelName("sandeco"),
            file_name="ep01.md",
            raw_text="Fallback text on 500.",
        )
        sys_inst = prompt_res.system_prompt or ""
        prompt = prompt_res.messages[-1].content

        assert isinstance(sys_inst, str)
        assert isinstance(prompt, str)
        assert "Fallback text on 500." in prompt

    def test_all_prompt_keys_dispatched_via_unified_interface(
        self, fallback_provider: JsonPromptProvider
    ) -> None:
        provider = LangfusePromptProvider(
            langfuse_client=None,
            fallback_provider=fallback_provider,
        )
        assert isinstance(provider, PromptProviderPort)

        # Test expanders
        long_res = provider.get_prompt(
            PromptKey.LONG_EXPANDER,
            source_text="Body text",
            pass_num=2,
            current_text="Long draft pass 1.",
        )
        long_sys = long_res.system_prompt or ""
        long_prompt = long_res.messages[-1].content
        assert isinstance(long_sys, str)
        assert "Body text" in long_prompt
        assert '<draft pass="1">\nLong draft pass 1.\n</draft>' in long_prompt

        wide_res = provider.get_prompt(
            PromptKey.WIDE_EXPANDER,
            source_text="Axial text",
            pass_num=2,
            current_text="Wide draft pass 1.",
        )
        wide_sys = wide_res.system_prompt or ""
        wide_prompt = wide_res.messages[-1].content
        assert isinstance(wide_sys, str)
        assert "Axial text" in wide_prompt
        assert '<draft pass="1">\nWide draft pass 1.\n</draft>' in wide_prompt

        inv_res = provider.get_prompt(
            PromptKey.ATOMIC_INVENTORY,
            content_title="Compendium title",
            channel_name=ChannelName("sandeco"),
            compendium_body="Compendium body",
        )
        inv_sys = inv_res.system_prompt or ""
        inventory_prompt = inv_res.messages[-1].content
        assert isinstance(inv_sys, str)
        assert "Compendium body" in inventory_prompt

        batch_res = provider.get_prompt(
            PromptKey.ATOMIC_BATCH,
            content_title="Compendium title",
            channel_name=ChannelName("sandeco"),
            compendium_body="Compendium body",
            targets_json="Inventory JSON",
        )
        batch_sys = batch_res.system_prompt or ""
        atomic_batch_prompt = batch_res.messages[-1].content
        assert isinstance(batch_sys, str)
        assert "Compendium body" in atomic_batch_prompt

        moc_res = provider.get_prompt(
            PromptKey.RECONCILE_MOCS,
            existing_mocs="MOC A",
            notes_json="Notes summary",
        )
        moc_sys = moc_res.system_prompt or ""
        moc_prompt = moc_res.messages[-1].content
        assert isinstance(moc_sys, str)
        assert "Notes summary" in moc_prompt

        raw_res = provider.get_prompt(
            PromptKey.RAW_INDEX_SUMMARY,
            content_title="Pareto",
            transcript_excerpt="Excerpt",
        )
        raw_sys = raw_res.system_prompt or ""
        raw_prompt = raw_res.messages[-1].content
        assert isinstance(raw_sys, str)
        assert "Pareto" in raw_prompt

    def test_gap_filler_normalizes_draft_section_for_langfuse_compile(
        self, fallback_provider: JsonPromptProvider
    ) -> None:
        mock_client = MagicMock()
        mock_prompt_obj = MagicMock()
        mock_prompt_obj.compile.return_value = [
            {"role": "system", "content": "System"},
            {"role": "user", "content": "Compiled user"},
        ]
        mock_prompt_obj.version = 4
        mock_client.get_prompt.return_value = mock_prompt_obj

        provider = LangfusePromptProvider(
            langfuse_client=mock_client,
            fallback_provider=fallback_provider,
            label="production",
        )

        provider.get_prompt(
            PromptKey.GAP_FILLER,
            pass_num=1,
            total_passes=3,
            channel_name=ChannelName("sandeco"),
            file_name="ep01.md",
            raw_text="Source text.",
        )
        pass1_kwargs = mock_prompt_obj.compile.call_args_list[0].kwargs
        assert pass1_kwargs["source_text"] == "Source text."
        assert pass1_kwargs["draft_section"] == ""

        provider.get_prompt(
            PromptKey.GAP_FILLER,
            pass_num=2,
            prev_pass_num=1,
            total_passes=3,
            channel_name=ChannelName("sandeco"),
            file_name="ep01.md",
            raw_text="Source text.",
            current_text="Pass 1 output.",
        )
        pass2_kwargs = mock_prompt_obj.compile.call_args_list[1].kwargs
        assert pass2_kwargs["source_text"] == "Source text."
        assert pass2_kwargs["draft_section"] == '\n<draft pass="1">\nPass 1 output.\n</draft>\n'
