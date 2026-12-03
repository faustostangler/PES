"""Unit tests for 'cresmo seed-prompts' CLI command and prompt seeding logic.

Conforms to:
    - ADR-002: Presentation CLI & Humble Object
    - ADR-014: Active Preflight Probes & Fail-Fast Observability
    - ADR-017: Langfuse v4 Prompt Management & Anonymizer Governance
    - SPEC-002: CLI Controller & Exit Codes
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace as Namespace
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from cresmo import __version__
from cresmo.domain.value_objects import PromptSetId
from cresmo.infrastructure.adapters.prompts.json_provider import JsonPromptProvider
from cresmo.presentation.cli import main
from cresmo.presentation.commands.seed_prompts import (
    PROMPT_MAPPINGS,
    handle_seed_prompts,
)
from cresmo.presentation.exit_codes import (
    EXIT_CONFIG_OR_USAGE_ERROR,
    EXIT_INTERNAL_ERROR,
    EXIT_SUCCESS,
)


class TestSeedPromptsCLI:
    """Test suite for the seed-prompts presentation command."""

    def test_templates_use_native_mustache_syntax(self) -> None:
        """Verify templates contain native Mustache {{var}} syntax."""
        provider = JsonPromptProvider()
        sys_p, user_p = provider.get_chat_prompt_template("fluid_prose")
        assert provider.default_language in sys_p
        assert "{{raw_text}}" in user_p

    def test_seed_prompts_cli_help(self) -> None:
        """Verify seed-prompts CLI displays help and options."""
        assert main(["seed-prompts", "--help"]) == EXIT_SUCCESS

    def test_seed_prompts_dry_run(self, capsys: pytest.CaptureFixture[str]) -> None:
        """Verify --dry-run prints template previews and exits with SUCCESS without API calls."""
        code = main(["seed-prompts", "--dry-run"])
        assert code == EXIT_SUCCESS
        captured = capsys.readouterr()
        assert (
            f"[dry-run] Rendering {len(PROMPT_MAPPINGS)} Chat-Native prompt templates:\n"
            in captured.out
        )
        provider = JsonPromptProvider()
        for lf_name, json_key in PROMPT_MAPPINGS.items():
            sys_inst, user_tpl = provider.get_chat_prompt_template(json_key)
            preview_sys = sys_inst[:50].replace("\n", " ")
            preview_usr = user_tpl[:50].replace("\n", " ")
            expected_line = f"- {lf_name} (key={json_key}): [system] {preview_sys}... | [user] {preview_usr}...\n"
            assert expected_line in captured.out
        assert (
            f"[dry-run] Completed preview of {len(PROMPT_MAPPINGS)} chat prompts.\n" in captured.out
        )

    def test_seed_prompts_langfuse_client_unavailable_returns_code_2(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Verify unavailable Langfuse client exits with EXIT_CONFIG_OR_USAGE_ERROR (2)."""
        mock_settings = MagicMock()
        with (
            patch(
                "cresmo.presentation.commands.seed_prompts.load_fresh_settings",
                return_value=mock_settings,
            ) as mock_resolve_settings,
            patch(
                "cresmo.presentation.commands.seed_prompts.resolve_langfuse_client",
                return_value=None,
            ) as mock_resolve_lf,
        ):
            code = main(["seed-prompts"])
            assert code == EXIT_CONFIG_OR_USAGE_ERROR
            mock_resolve_settings.assert_called_once()
            mock_resolve_lf.assert_called_once_with(mock_settings.observability)
            captured = capsys.readouterr()
            assert captured.err == (
                "Langfuse client could not be initialized or server is unreachable.\n"
                "Ensure Langfuse is running (`make up`) and environment variables are set.\n"
            )

    def test_seed_prompts_success(self, capsys: pytest.CaptureFixture[str]) -> None:
        """Verify successful prompt registration in Langfuse returns EXIT_SUCCESS (0) with exact payload."""
        mock_client = MagicMock()
        mock_settings = MagicMock()
        provider = JsonPromptProvider()
        with (
            patch(
                "cresmo.presentation.commands.seed_prompts.load_fresh_settings",
                return_value=mock_settings,
            ),
            patch(
                "cresmo.presentation.commands.seed_prompts.resolve_langfuse_client",
                return_value=mock_client,
            ) as mock_resolve_lf,
        ):
            code = main(["seed-prompts"])
            assert code == EXIT_SUCCESS
            mock_resolve_lf.assert_called_once_with(mock_settings.observability)
            assert mock_client.create_prompt.call_count == len(PROMPT_MAPPINGS)

            for call in mock_client.create_prompt.call_args_list:
                name = call.kwargs["name"]
                assert name in PROMPT_MAPPINGS
                assert call.kwargs["labels"] == ["production"]
                assert "cresmo" in call.kwargs["tags"]
                assert f"v{__version__}" in call.kwargs["tags"]
                assert any(t.startswith("git:") for t in call.kwargs["tags"])
                assert call.kwargs["config"]["version"] == __version__
                assert "git_sha" in call.kwargs["config"]
                assert call.kwargs["type"] == "chat"
                prompt = call.kwargs["prompt"]
                assert len(prompt) == 2
                assert prompt[0]["role"] == "system"
                assert prompt[1]["role"] == "user"
                expected_sys, expected_usr = provider.get_chat_prompt_template(
                    PROMPT_MAPPINGS[name]
                )
                assert prompt[0]["content"] == expected_sys
                assert prompt[1]["content"] == expected_usr
                assert len(prompt[0]["content"]) > 0
                assert len(prompt[1]["content"]) > 0

            captured = capsys.readouterr()
            assert (
                f"{len(PROMPT_MAPPINGS)}/{len(PROMPT_MAPPINGS)} prompts synchronized to Langfuse"
                in captured.out
            )
            assert (
                "✔ Registered 'default/cresmo-gap-filler' in Langfuse [type=chat, label=production"
                in captured.out
            )

    def test_seed_prompts_custom_label(self) -> None:
        """Verify custom --label is passed to client.create_prompt."""
        mock_client = MagicMock()
        with patch(
            "cresmo.presentation.commands.seed_prompts.resolve_langfuse_client",
            return_value=mock_client,
        ):
            code = main(["seed-prompts", "--label", "staging"])
            assert code == EXIT_SUCCESS
            _, kwargs = mock_client.create_prompt.call_args
            assert kwargs["labels"] == ["staging"]

    def test_seed_prompts_empty_or_none_label_defaults_to_production(self) -> None:
        """Verify empty or None label defaults strictly to 'production'."""
        mock_client = MagicMock()
        with patch(
            "cresmo.presentation.commands.seed_prompts.resolve_langfuse_client",
            return_value=mock_client,
        ):
            assert handle_seed_prompts(label="", dry_run=False) == EXIT_SUCCESS
            assert mock_client.create_prompt.call_args.kwargs["labels"] == ["production"]

            mock_client.reset_mock()
            assert handle_seed_prompts(label="", dry_run=False) == EXIT_SUCCESS
            assert mock_client.create_prompt.call_args.kwargs["labels"] == ["production"]

    def test_seed_prompts_partial_failure_returns_success(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Verify that when some prompts succeed and some fail, exits with EXIT_SUCCESS (0)."""
        mock_client = MagicMock()
        call_counter = 0

        def flaky_create_prompt(**kwargs: Any) -> None:
            nonlocal call_counter
            call_counter += 1
            if call_counter == 1:
                raise RuntimeError("First prompt transient error")

        mock_client.create_prompt.side_effect = flaky_create_prompt
        with patch(
            "cresmo.presentation.commands.seed_prompts.resolve_langfuse_client",
            return_value=mock_client,
        ):
            code = main(["seed-prompts"])
            assert code == EXIT_SUCCESS
            captured = capsys.readouterr()
            assert (
                f"Completed: {len(PROMPT_MAPPINGS) - 1}/{len(PROMPT_MAPPINGS)} prompts synchronized to Langfuse.\n"
                in captured.out
            )
            assert "✘ Failed to register" in captured.err

    def test_seed_prompts_all_failures_returns_internal_error(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Verify that when all registrations fail, exits with EXIT_INTERNAL_ERROR (1)."""
        mock_client = MagicMock()
        mock_client.create_prompt.side_effect = RuntimeError("API down")
        with patch(
            "cresmo.presentation.commands.seed_prompts.resolve_langfuse_client",
            return_value=mock_client,
        ):
            code = main(["seed-prompts"])
            assert code == EXIT_INTERNAL_ERROR
            captured = capsys.readouterr()
            assert (
                f"Completed: 0/{len(PROMPT_MAPPINGS)} prompts synchronized to Langfuse.\n"
                in captured.out
            )
            assert "✘ Failed to register" in captured.err

    def test_seed_prompts_empty_mappings_returns_success(self) -> None:
        """Verify that when no prompts are defined, success is 0, failure is 0, returning EXIT_SUCCESS."""
        mock_client = MagicMock()
        with (
            patch(
                "cresmo.presentation.commands.seed_prompts.resolve_langfuse_client",
                return_value=mock_client,
            ),
            patch.dict("cresmo.presentation.commands.seed_prompts.PROMPT_MAPPINGS", {}, clear=True),
        ):
            assert handle_seed_prompts(Namespace(label="prod", dry_run=False)) == EXIT_SUCCESS

    def test_seed_prompts_single_prompt_failure_returns_internal_error(self) -> None:
        """Verify that when single configured prompt fails, exits with EXIT_INTERNAL_ERROR (1)."""
        mock_client = MagicMock()
        mock_client.create_prompt.side_effect = RuntimeError("failure")
        with (
            patch(
                "cresmo.presentation.commands.seed_prompts.resolve_langfuse_client",
                return_value=mock_client,
            ),
            patch.dict(
                "cresmo.presentation.commands.seed_prompts.PROMPT_MAPPINGS",
                {"single": "gap_filler"},
                clear=True,
            ),
        ):
            assert (
                handle_seed_prompts(Namespace(label="prod", dry_run=False)) == EXIT_INTERNAL_ERROR
            )

    def test_seed_prompts_filtered_by_prompt_set_and_rejects_unknown_set(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Verify --prompt-set seeds only explicit overlay specs and rejects unknown prompt sets."""
        from cresmo.infrastructure.adapters.prompts.catalog import load_prompt_catalog

        bundled = load_prompt_catalog()
        default_dir = tmp_path / "prompts" / "default"
        default_dir.mkdir(parents=True)
        default_manifest: dict[str, dict[str, object]] = {}
        for key, spec in bundled.items():
            kd = default_dir / key.value
            kd.mkdir()
            (kd / "system.md").write_text(spec.system_prompt, encoding="utf-8")
            (kd / "user.md").write_text(spec.user_prompt, encoding="utf-8")
            entry: dict[str, object] = {
                "description": spec.description,
                "type": "chat",
                "skills": list(spec.skills),
            }
            if spec.langfuse_slug is not None:
                entry["langfuse_slug"] = spec.langfuse_slug
            default_manifest[key.value] = entry

        overlay_dir = tmp_path / "prompts" / "tech_ai" / "fluid_prose"
        overlay_dir.mkdir(parents=True)
        (overlay_dir / "system.md").write_text(
            "Tech AI System {{description}}\n{{skill_block}}",
            encoding="utf-8",
        )
        manifest_path = tmp_path / "prompts.json"
        manifest_path.write_text(
            json.dumps({"sets": {"default": default_manifest, "tech_ai": {"fluid_prose": {}}}}),
            encoding="utf-8",
        )

        overlay_provider = JsonPromptProvider(prompts_path=manifest_path)
        mock_client = MagicMock()

        with (
            patch(
                "cresmo.presentation.commands.seed_prompts.build_local_prompt_provider",
                return_value=overlay_provider,
            ),
            patch(
                "cresmo.presentation.commands.seed_prompts.load_local_prompt_catalog",
                return_value=overlay_provider.catalog,
            ),
            patch(
                "cresmo.presentation.commands.seed_prompts.resolve_langfuse_client",
                return_value=mock_client,
            ),
        ):
            code = main(["seed-prompts", "--prompt-set", "tech_ai"])
            assert code == EXIT_SUCCESS
            assert mock_client.create_prompt.call_count == 1
            call_kw = mock_client.create_prompt.call_args.kwargs
            assert call_kw["name"] == "tech_ai/cresmo-fluid-prose"
            assert "set:tech_ai" in call_kw["tags"]
            assert call_kw["config"]["prompt_set"] == "tech_ai"

            bad_code = main(["seed-prompts", "--prompt-set", "nonexistent_set"])
            assert bad_code == EXIT_CONFIG_OR_USAGE_ERROR
            captured = capsys.readouterr()
            assert "nonexistent_set" in captured.err
            assert PromptSetId("tech_ai").value == "tech_ai"
