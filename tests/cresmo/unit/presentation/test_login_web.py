"""Unit tests for 'cresmo login-web' presentation command (ADR-082 / SPEC-082)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile import (
    GeminiWebProfileStatus,
    HostPlatform,
)
from cresmo.presentation.cli import main
from cresmo.presentation.commands.login_web import handle_login_web
from cresmo.presentation.exit_codes import (
    EXIT_CONFIG_OR_USAGE_ERROR,
    EXIT_INTERNAL_ERROR,
    EXIT_SUCCESS,
)


def _make_status(
    profile_dir: Path,
    *,
    exists: bool = True,
    is_locked: bool = False,
    has_auth_cookies: bool = True,
) -> GeminiWebProfileStatus:
    return GeminiWebProfileStatus(
        user_data_dir=profile_dir,
        exists=exists,
        is_locked=is_locked,
        has_auth_cookies=has_auth_cookies,
        platform=HostPlatform.LINUX,
    )


class TestLoginWebCommand:
    """Test suite for cresmo login-web presentation command (AC-10)."""

    def test_login_web_cli_help(self) -> None:
        assert main(["login-web", "--help"]) == EXIT_SUCCESS

    def test_already_authenticated_skips_bootstrap_without_force(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        profile_dir = tmp_path / "web_profile"
        mock_settings = MagicMock()
        mock_settings.llm_providers.gemini_web.user_data_dir = profile_dir
        mock_settings.llm_providers.gemini_web.url = "https://gemini.google.com/"
        mock_settings.llm_providers.gemini_web.browser_channel = "chrome"

        with (
            patch(
                "cresmo.presentation.commands.login_web.load_fresh_settings",
                return_value=mock_settings,
            ),
            patch(
                "cresmo.presentation.commands.login_web.inspect_gemini_web_profile",
                return_value=_make_status(profile_dir, has_auth_cookies=True),
            ) as mock_inspect,
            patch(
                "cresmo.presentation.commands.login_web.bootstrap_gemini_web_profile"
            ) as mock_bootstrap,
        ):
            code = handle_login_web(force=False)
            assert code == EXIT_SUCCESS
            mock_inspect.assert_called_once_with(profile_dir.expanduser())
            mock_bootstrap.assert_not_called()
            captured = capsys.readouterr()
            assert "already authenticated" in captured.out.lower()
            assert captured.err == ""

    def test_force_or_unauthenticated_launches_bootstrap_and_succeeds(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        profile_dir = tmp_path / "web_profile"
        mock_settings = MagicMock()
        mock_settings.llm_providers.gemini_web.user_data_dir = profile_dir
        mock_settings.llm_providers.gemini_web.url = "https://gemini.google.com/"
        mock_settings.llm_providers.gemini_web.browser_channel = "chrome"

        with (
            patch(
                "cresmo.presentation.commands.login_web.load_fresh_settings",
                return_value=mock_settings,
            ),
            patch(
                "cresmo.presentation.commands.login_web.inspect_gemini_web_profile",
                return_value=_make_status(profile_dir, has_auth_cookies=True),
            ),
            patch(
                "cresmo.presentation.commands.login_web.bootstrap_gemini_web_profile",
                return_value=_make_status(profile_dir, has_auth_cookies=True),
            ) as mock_bootstrap,
        ):
            code = handle_login_web(
                user_data_dir=profile_dir,
                url="https://gemini.google.com/gem/custom",
                channel="chromium",
                force=True,
            )
            assert code == EXIT_SUCCESS
            mock_bootstrap.assert_called_once_with(
                profile_dir.expanduser(),
                url="https://gemini.google.com/gem/custom",
                browser_channel="chromium",
            )
            assert "authenticated" in capsys.readouterr().out.lower()

    def test_closed_without_login_returns_config_or_usage_error(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        profile_dir = tmp_path / "web_profile"
        mock_settings = MagicMock()
        mock_settings.llm_providers.gemini_web.user_data_dir = profile_dir
        mock_settings.llm_providers.gemini_web.url = "https://gemini.google.com/"
        mock_settings.llm_providers.gemini_web.browser_channel = "chrome"

        with (
            patch(
                "cresmo.presentation.commands.login_web.load_fresh_settings",
                return_value=mock_settings,
            ),
            patch(
                "cresmo.presentation.commands.login_web.inspect_gemini_web_profile",
                return_value=_make_status(profile_dir, exists=False, has_auth_cookies=False),
            ),
            patch(
                "cresmo.presentation.commands.login_web.bootstrap_gemini_web_profile",
                return_value=_make_status(profile_dir, exists=True, has_auth_cookies=False),
            ),
        ):
            code = handle_login_web()
            assert code == EXIT_CONFIG_OR_USAGE_ERROR
            assert "not detected" in capsys.readouterr().err.lower()

    def test_locked_or_missing_binary_returns_config_or_usage_error(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        profile_dir = tmp_path / "web_profile"
        mock_settings = MagicMock()
        mock_settings.llm_providers.gemini_web.user_data_dir = profile_dir
        mock_settings.llm_providers.gemini_web.url = "https://gemini.google.com/"
        mock_settings.llm_providers.gemini_web.browser_channel = "chrome"

        with (
            patch(
                "cresmo.presentation.commands.login_web.load_fresh_settings",
                return_value=mock_settings,
            ),
            patch(
                "cresmo.presentation.commands.login_web.inspect_gemini_web_profile",
                return_value=_make_status(profile_dir, is_locked=True, has_auth_cookies=False),
            ),
            patch(
                "cresmo.presentation.commands.login_web.bootstrap_gemini_web_profile",
                side_effect=LLMInfrastructureError("Profile is locked"),
            ),
        ):
            code = handle_login_web()
            assert code == EXIT_CONFIG_OR_USAGE_ERROR
            assert "locked" in capsys.readouterr().err.lower()

    def test_unexpected_exception_routes_to_internal_error(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch(
            "cresmo.presentation.commands.login_web.load_fresh_settings",
            side_effect=RuntimeError("Unexpected failure"),
        ):
            code = handle_login_web()
            assert code == EXIT_INTERNAL_ERROR
            assert "Gemini Web login failed: Unexpected failure" in capsys.readouterr().err
