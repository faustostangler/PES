"""Domain-aligned value objects and strategy protocol for Gemini Web browser profiles."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Final, Protocol

AUTH_COOKIE_NAMES: Final[frozenset[str]] = frozenset(
    {
        "SID",
        "SSID",
        "HSID",
        "SAPISID",
        "APISID",
        "__Secure-1PSID",
        "__Secure-3PSID",
        "__Secure-1PAPISID",
        "__Secure-3PAPISID",
    }
)
GEMINI_WEB_LOGIN_COMMAND: Final[str] = "cresmo login-web"


class HostPlatform(StrEnum):
    """Canonical host operating system identifiers for browser profile strategies."""

    LINUX = "linux"
    MACOS = "macos"
    WINDOWS = "windows"
    ANDROID = "android"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class ProfileLockState:
    """Immutable browser profile lock inspection result."""

    is_locked: bool
    is_stale: bool = False
    holder_pid: int | None = None
    lock_paths: tuple[Path, ...] = ()


@dataclass(frozen=True, slots=True)
class GeminiWebProfileStatus:
    """Immutable diagnostic status of a dedicated Gemini Web browser profile."""

    user_data_dir: Path
    exists: bool
    is_locked: bool
    has_auth_cookies: bool
    platform: HostPlatform = HostPlatform.LINUX
    holder_pid: int | None = None
    has_stale_lock: bool = False

    @property
    def is_ready(self) -> bool:
        """Return True iff profile exists, is unlocked, and holds Google auth cookies."""
        return self.exists and not self.is_locked and self.has_auth_cookies

    def diagnostic_reason(self) -> str | None:
        """Return actionable diagnostic reason if profile is not ready, else None."""
        if self.is_locked:
            pid_hint = f" (PID {self.holder_pid})" if self.holder_pid is not None else ""
            return (
                f"Gemini Web profile '{self.user_data_dir}' is currently locked by an active "
                f"browser process{pid_hint}. Close that browser window before running synthesis."
            )
        if not self.exists:
            return (
                f"Gemini Web profile directory '{self.user_data_dir}' does not exist. "
                f"Run '{GEMINI_WEB_LOGIN_COMMAND}' to sign in to your Google account."
            )
        if not self.has_auth_cookies:
            return (
                f"Google Account session not detected in Gemini Web profile "
                f"'{self.user_data_dir}'. Run '{GEMINI_WEB_LOGIN_COMMAND}' to authenticate."
            )
        return None


class PlatformProfileStrategy(Protocol):
    """OS-agnostic strategy contract for Chromium lock, cookie layout, and binary discovery."""

    platform: HostPlatform

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        """Inspect active or stale Chromium profile locks for this platform."""

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        """Remove stale lock artifacts only when safe for this platform."""

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        """Return ordered candidate SQLite cookie database paths inside user_data_dir."""

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        """Resolve native browser binary path or executable name for interactive login."""

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        """Enforce restrictive owner-only permissions on the profile directory when supported."""


__all__ = [
    "AUTH_COOKIE_NAMES",
    "GEMINI_WEB_LOGIN_COMMAND",
    "GeminiWebProfileStatus",
    "HostPlatform",
    "PlatformProfileStrategy",
    "ProfileLockState",
]
