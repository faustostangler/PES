"""Public inspection, lock cleanup, binary resolution, and native bootstrap facade."""

from __future__ import annotations

import contextlib
import sqlite3
import subprocess
from pathlib import Path
from typing import Final
from urllib.parse import quote

import structlog

from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.models import (
    AUTH_COOKIE_NAMES,
    GeminiWebProfileStatus,
    HostPlatform,
    PlatformProfileStrategy,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies import (
    get_platform_profile_strategy,
)
from cresmo.infrastructure.config.llm_providers import (
    DEFAULT_GEMINI_WEB_BROWSER_CHANNEL,
    DEFAULT_GEMINI_WEB_URL,
)

logger = structlog.get_logger(__name__)

_MIN_GOOGLE_HOST_PATTERN: Final[str] = "%google.com"


def bootstrap_gemini_web_profile(
    user_data_dir: Path,
    *,
    url: str = DEFAULT_GEMINI_WEB_URL,
    browser_channel: str | None = DEFAULT_GEMINI_WEB_BROWSER_CHANNEL,
    platform: HostPlatform | None = None,
    strategy: PlatformProfileStrategy | None = None,
) -> GeminiWebProfileStatus:
    """Launch native browser against user_data_dir without CDP flags and inspect result."""
    resolved_dir = Path(user_data_dir).expanduser()
    active_strategy = _resolve_active_strategy(platform=platform, strategy=strategy)

    current_status = inspect_gemini_web_profile(resolved_dir, strategy=active_strategy)
    if current_status.is_locked:
        reason = current_status.diagnostic_reason() or (
            f"Gemini Web profile '{resolved_dir}' is locked."
        )
        raise LLMInfrastructureError(reason)

    binary = active_strategy.resolve_browser_binary(browser_channel=browser_channel)
    resolved_dir.mkdir(parents=True, exist_ok=True)
    active_strategy.secure_directory_permissions(resolved_dir)
    active_strategy.cleanup_stale_locks(resolved_dir)

    command = [
        binary,
        f"--user-data-dir={resolved_dir.resolve()}",
        "--no-first-run",
        "--no-default-browser-check",
        url,
    ]
    try:
        subprocess.run(command, check=False)
    except OSError as exc:
        raise LLMInfrastructureError(
            f"Failed to launch native browser '{binary}' for Gemini Web sign-in: {exc}"
        ) from exc

    return inspect_gemini_web_profile(resolved_dir, strategy=active_strategy)


def inspect_gemini_web_profile(
    user_data_dir: Path,
    *,
    platform: HostPlatform | None = None,
    strategy: PlatformProfileStrategy | None = None,
) -> GeminiWebProfileStatus:
    """Inspect profile directory existence, locks, and Google auth cookies without side effects."""
    resolved_dir = Path(user_data_dir).expanduser()
    active_strategy = _resolve_active_strategy(platform=platform, strategy=strategy)
    if not resolved_dir.exists():
        return GeminiWebProfileStatus(
            user_data_dir=resolved_dir,
            exists=False,
            is_locked=False,
            has_auth_cookies=False,
            platform=active_strategy.platform,
        )

    lock_state = active_strategy.inspect_lock(resolved_dir)
    cookie_paths = active_strategy.resolve_cookies_db_paths(resolved_dir)
    has_auth = _sqlite_has_google_auth_cookies(cookie_paths)

    return GeminiWebProfileStatus(
        user_data_dir=resolved_dir,
        exists=True,
        is_locked=lock_state.is_locked,
        has_auth_cookies=has_auth,
        platform=active_strategy.platform,
        holder_pid=lock_state.holder_pid,
        has_stale_lock=lock_state.is_stale,
    )


def cleanup_stale_profile_locks(
    user_data_dir: Path,
    *,
    platform: HostPlatform | None = None,
    strategy: PlatformProfileStrategy | None = None,
) -> int:
    """Clean stale lock artifacts left behind by crashed Chromium processes."""
    resolved_dir = Path(user_data_dir).expanduser()
    if not resolved_dir.exists():
        return 0
    active_strategy = _resolve_active_strategy(platform=platform, strategy=strategy)
    return active_strategy.cleanup_stale_locks(resolved_dir)


def resolve_native_browser_binary(
    browser_channel: str | None = DEFAULT_GEMINI_WEB_BROWSER_CHANNEL,
    *,
    platform: HostPlatform | None = None,
    strategy: PlatformProfileStrategy | None = None,
) -> str:
    """Resolve native Chrome/Chromium executable path for clean interactive authentication."""
    active_strategy = _resolve_active_strategy(platform=platform, strategy=strategy)
    return active_strategy.resolve_browser_binary(browser_channel=browser_channel)


def _resolve_active_strategy(
    *,
    platform: HostPlatform | None = None,
    strategy: PlatformProfileStrategy | None = None,
) -> PlatformProfileStrategy:
    if strategy is not None:
        return strategy
    return get_platform_profile_strategy(platform)


def _sqlite_has_google_auth_cookies(db_paths: tuple[Path, ...]) -> bool:
    """Query Chromium Cookies SQLite metadata in immutable read-only mode without reading values."""
    placeholders = ", ".join("?" for _ in AUTH_COOKIE_NAMES)
    query = f"SELECT 1 FROM cookies WHERE host_key LIKE ? AND name IN ({placeholders}) LIMIT 1"
    params: tuple[str, ...] = (_MIN_GOOGLE_HOST_PATTERN, *sorted(AUTH_COOKIE_NAMES))

    for db_path in db_paths:
        if not db_path.is_file():
            continue
        # Immutable read-only URI avoids creating WAL/journal sidecars on Chromium's DB.
        uri = f"file:{quote(str(db_path.resolve()))}?mode=ro&immutable=1"
        try:
            with contextlib.closing(sqlite3.connect(uri, uri=True)) as connection:
                row = connection.execute(query, params).fetchone()
                if row is not None:
                    return True
        except (sqlite3.Error, OSError) as exc:
            logger.debug("cookies_sqlite_probe_failed", db_path=str(db_path), error=str(exc))
    return False


__all__ = [
    "bootstrap_gemini_web_profile",
    "cleanup_stale_profile_locks",
    "inspect_gemini_web_profile",
    "resolve_native_browser_binary",
]
