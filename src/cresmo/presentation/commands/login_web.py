"""Command handler for cresmo login-web.

Provisions a dedicated persistent browser profile for Gemini Web synthesis by launching
the native host browser binary without automation or CDP flags (ADR-082).

Conforms to:
    - ADR-002: Presentation CLI & Humble Object
    - ADR-055: Lazy Presentation CLI Loading
    - ADR-082: OS-Agnostic Native Gemini Web Profile Bootstrap & Stateless Adapter Execution
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated, Any

import typer

from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.presentation.error_handler import handle_cli_exception
from cresmo.presentation.exit_codes import (
    EXIT_CONFIG_OR_USAGE_ERROR,
    EXIT_SUCCESS,
)


def load_fresh_settings(*args: Any, **kwargs: Any) -> Any:
    """Lazily import composition factory to keep --help and module load instant (ADR-055)."""
    from cresmo.bootstrap.composition import load_fresh_settings as _factory

    return _factory(*args, **kwargs)


def inspect_gemini_web_profile(*args: Any, **kwargs: Any) -> Any:
    """Lazily import composition helper to keep --help and module load instant (ADR-055)."""
    from cresmo.bootstrap.composition import inspect_gemini_web_profile as _helper

    return _helper(*args, **kwargs)


def bootstrap_gemini_web_profile(*args: Any, **kwargs: Any) -> Any:
    """Lazily import composition helper to keep --help and module load instant (ADR-055)."""
    from cresmo.bootstrap.composition import bootstrap_gemini_web_profile as _helper

    return _helper(*args, **kwargs)


def login_web(
    user_data_dir: Annotated[
        Path | None,
        typer.Option(
            "--user-data-dir",
            help="Dedicated browser user data directory for Gemini Web session persistence",
        ),
    ] = None,
    url: Annotated[
        str | None,
        typer.Option(
            "--url",
            help="Target Gemini Web application or Gem URL",
        ),
    ] = None,
    channel: Annotated[
        str | None,
        typer.Option(
            "--channel",
            help="Preferred browser channel ('chrome', 'chromium') before native fallback",
        ),
    ] = None,
    force: Annotated[
        bool,
        typer.Option(
            "--force",
            help="Launch browser interactively even if profile already holds Google auth cookies",
        ),
    ] = False,
) -> None:
    """Authenticate dedicated browser profile for Gemini Web synthesis."""
    code = handle_login_web(
        user_data_dir=user_data_dir,
        url=url,
        channel=channel,
        force=force,
    )
    if code != EXIT_SUCCESS:
        raise typer.Exit(code=code)


def handle_login_web(
    user_data_dir: Path | None = None,
    url: str | None = None,
    channel: str | None = None,
    force: bool = False,
) -> int:
    """Launch native browser for Gemini Web sign-in and verify persisted auth cookies.

    Args:
        user_data_dir: Optional profile directory override (defaults to settings).
        url: Optional Gemini Web or Gem URL override (defaults to settings).
        channel: Optional browser channel ('chrome', 'chromium') override.
        force: Re-launch interactive sign-in even if profile already holds auth cookies.

    Returns:
        Process exit code integer conforming to exit_codes.py.
    """
    try:
        settings = load_fresh_settings()
        web_cfg = settings.llm_providers.gemini_web
        resolved_dir = Path(user_data_dir or web_cfg.user_data_dir).expanduser()
        target_url = url or web_cfg.url
        target_channel = channel if channel is not None else web_cfg.browser_channel

        current_status = inspect_gemini_web_profile(resolved_dir)
        if current_status.is_ready and not force:
            sys.stdout.write(
                f"[gemini-web] Profile already authenticated: {resolved_dir}. "
                "Use --force to re-authenticate.\n"
            )
            return EXIT_SUCCESS

        sys.stdout.write(
            f"[gemini-web] Launching native browser for '{target_url}' using profile "
            f"'{resolved_dir}'...\n"
            "[gemini-web] Sign in to your Google Account, then close the browser window to save.\n"
        )
        post_status = bootstrap_gemini_web_profile(
            resolved_dir,
            url=target_url,
            browser_channel=target_channel,
        )
        if not post_status.is_ready:
            sys.stderr.write(
                f"[gemini-web] ERROR: Google Account session not detected in '{resolved_dir}'. "
                "Ensure you completed sign-in before closing the browser window.\n"
            )
            return EXIT_CONFIG_OR_USAGE_ERROR

        sys.stdout.write(f"[gemini-web] Profile authenticated successfully: {resolved_dir}\n")
        return EXIT_SUCCESS
    except LLMInfrastructureError as exc:
        sys.stderr.write(f"[gemini-web] ERROR: {exc}\n")
        return EXIT_CONFIG_OR_USAGE_ERROR
    except Exception as exc:  # noqa: BLE001
        return handle_cli_exception(exc, fallback_prefix="Gemini Web login failed")
