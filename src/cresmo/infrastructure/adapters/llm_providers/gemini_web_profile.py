"""OS-agnostic Chromium profile inspection, lock hygiene, and native bootstrap for Gemini Web.

Conforms to:
    - ADR-010: Zero Legacy Shims
    - ADR-082: OS-Agnostic Native Gemini Web Profile Bootstrap & Stateless Adapter Execution
    - SPEC-082: AC-02, AC-03, AC-04, AC-05, AC-11
"""

from __future__ import annotations

import contextlib
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Final, Protocol
from urllib.parse import quote

from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.infrastructure.config.llm_providers import (
    DEFAULT_GEMINI_WEB_BROWSER_CHANNEL,
    DEFAULT_GEMINI_WEB_URL,
)

__all__ = [
    "AUTH_COOKIE_NAMES",
    "GEMINI_WEB_LOGIN_COMMAND",
    "AndroidProfileStrategy",
    "GeminiWebProfileStatus",
    "HostPlatform",
    "LinuxProfileStrategy",
    "MacOSProfileStrategy",
    "PlatformProfileStrategy",
    "ProfileLockState",
    "UnknownProfileStrategy",
    "WindowsProfileStrategy",
    "bootstrap_gemini_web_profile",
    "cleanup_stale_profile_locks",
    "detect_host_platform",
    "get_platform_profile_strategy",
    "inspect_gemini_web_profile",
    "resolve_native_browser_binary",
]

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

_POSIX_SINGLETON_LOCK_FILES: Final[tuple[str, ...]] = (
    "SingletonLock",
    "SingletonCookie",
    "SingletonSocket",
)
_POSIX_PRIMARY_LOCK: Final[str] = "SingletonLock"
_WINDOWS_LOCKFILE: Final[str] = "lockfile"
_DIR_PERMISSIONS_OWNER_ONLY: Final[int] = 0o700
_MIN_GOOGLE_HOST_PATTERN: Final[str] = "%google.com"
GEMINI_WEB_LOGIN_COMMAND: Final[str] = "cresmo login-web"

_CHANNEL_BINARY_CANDIDATES: Final[dict[str, tuple[str, ...]]] = {
    "chrome": ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"),
    "chromium": ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable"),
}
_WINDOWS_CHANNEL_EXECUTABLES: Final[dict[str, tuple[str, ...]]] = {
    "chrome": ("chrome.exe", "chrome", "chromium.exe"),
    "chromium": ("chromium.exe", "chrome.exe", "chrome"),
}
_DESKTOP_COOKIES_REL_PATHS: Final[tuple[tuple[str, ...], ...]] = (
    ("Default", "Network", "Cookies"),
    ("Default", "Cookies"),
)
_MACOS_BROWSER_CANDIDATES: Final[tuple[str, ...]] = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
)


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


def _path_present(path: Path) -> bool:
    """Return True if path exists or is a dangling symlink (critical for Chrome SingletonLock)."""
    return path.is_symlink() or path.exists()


def _is_pid_alive(pid: int) -> bool:
    """Check local OS process existence without sending a destructive signal."""
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def _inspect_posix_singleton_lock(user_data_dir: Path) -> ProfileLockState:
    """Inspect Chromium SingletonLock symlink (<hostname>-<pid>) on Linux and macOS."""
    present_paths = tuple(
        path for name in _POSIX_SINGLETON_LOCK_FILES if _path_present(path := user_data_dir / name)
    )
    lock_path = user_data_dir / _POSIX_PRIMARY_LOCK
    if not _path_present(lock_path):
        return ProfileLockState(
            is_locked=False,
            is_stale=bool(present_paths),
            lock_paths=present_paths,
        )

    if not lock_path.is_symlink():
        # Conservative lock when SingletonLock is a regular file or directory.
        return ProfileLockState(is_locked=True, is_stale=False, lock_paths=present_paths)

    try:
        target = os.readlink(lock_path)
    except OSError:
        return ProfileLockState(is_locked=True, is_stale=False, lock_paths=present_paths)

    if "-" not in target:
        return ProfileLockState(is_locked=True, is_stale=False, lock_paths=present_paths)

    host_part, pid_part = target.rsplit("-", 1)
    if host_part != socket.gethostname() or not pid_part.isdigit():
        return ProfileLockState(is_locked=True, is_stale=False, lock_paths=present_paths)

    pid = int(pid_part)
    if _is_pid_alive(pid):
        return ProfileLockState(
            is_locked=True,
            is_stale=False,
            holder_pid=pid,
            lock_paths=present_paths,
        )

    return ProfileLockState(
        is_locked=False,
        is_stale=True,
        holder_pid=pid,
        lock_paths=present_paths,
    )


def _unlink_stale_lock_paths(lock_state: ProfileLockState) -> int:
    """Delete stale lock artifacts only when lock inspection confirms no active holder."""
    if lock_state.is_locked or not lock_state.is_stale:
        return 0
    removed = 0
    for lock_path in lock_state.lock_paths:
        try:
            lock_path.unlink(missing_ok=True)
            removed += 1
        except OSError:
            continue
    return removed


def _resolve_desktop_cookies_db_paths(user_data_dir: Path) -> tuple[Path, ...]:
    """Return ordered Chromium cookie SQLite paths shared across desktop/mobile layouts."""
    return tuple(user_data_dir.joinpath(*parts) for parts in _DESKTOP_COOKIES_REL_PATHS)


def _cleanup_posix_stale_locks(user_data_dir: Path) -> int:
    """Delete POSIX Singleton* artifacts only when lock inspection confirms a dead local PID."""
    return _unlink_stale_lock_paths(_inspect_posix_singleton_lock(user_data_dir))


def _resolve_binary_from_candidates(
    candidates: tuple[str, ...],
    *,
    platform_label: str,
) -> str:
    """Resolve first executable present on PATH or filesystem, else raise LLMInfrastructureError."""
    for candidate in candidates:
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
        candidate_path = Path(candidate)
        if candidate_path.is_file():
            return str(candidate_path)
    raise LLMInfrastructureError(
        f"No Chrome or Chromium browser executable found for {platform_label}. "
        f"Install Google Chrome/Chromium to run '{GEMINI_WEB_LOGIN_COMMAND}'."
    )


def _default_windows_lock_probe(lock_path: Path) -> bool:
    """Probe whether Windows Chromium lockfile is held via non-blocking exclusive lock."""
    if not lock_path.exists():
        return False
    flags = os.O_RDWR if os.name == "nt" else os.O_RDONLY
    try:
        fd = os.open(lock_path, flags)
    except OSError:
        # Sharing violation on Windows (ERROR_SHARING_VIOLATION) implies active browser lock.
        return True
    try:
        if os.name == "nt":
            import msvcrt

            locking_fn = getattr(msvcrt, "locking", None)
            lk_nblck = getattr(msvcrt, "LK_NBLCK", None)
            lk_unlck = getattr(msvcrt, "LK_UNLCK", None)
            if callable(locking_fn) and isinstance(lk_nblck, int) and isinstance(lk_unlck, int):
                try:
                    locking_fn(fd, lk_nblck, 1)
                    locking_fn(fd, lk_unlck, 1)
                except OSError:
                    return True
            return False

        import fcntl

        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
        except OSError:
            return True
        return False
    finally:
        os.close(fd)


def _windows_browser_candidates() -> tuple[Path, ...]:
    """Return standard Windows Chrome/Chromium installation executable paths."""
    roots = [
        os.environ.get("PROGRAMFILES"),
        os.environ.get("PROGRAMFILES(X86)"),
        os.environ.get("LOCALAPPDATA"),
    ]
    relative_bins = (
        Path("Google") / "Chrome" / "Application" / "chrome.exe",
        Path("Chromium") / "Application" / "chrome.exe",
    )
    candidates: list[Path] = []
    for root in roots:
        if root:
            for rel in relative_bins:
                candidates.append(Path(root) / rel)
    return tuple(candidates)


class LinuxProfileStrategy:
    """Linux Chromium strategy handling POSIX SingletonLock symlinks and 0o700 perms."""

    platform: HostPlatform = HostPlatform.LINUX

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        return _inspect_posix_singleton_lock(user_data_dir)

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        return _cleanup_posix_stale_locks(user_data_dir)

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        channel_key = (browser_channel or "chrome").strip().lower()
        candidates = _CHANNEL_BINARY_CANDIDATES.get(
            channel_key, _CHANNEL_BINARY_CANDIDATES["chrome"]
        )
        return _resolve_binary_from_candidates(candidates, platform_label="Linux")

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        with contextlib.suppress(OSError):
            user_data_dir.chmod(_DIR_PERMISSIONS_OWNER_ONLY)


class MacOSProfileStrategy:
    """macOS Chromium strategy handling POSIX SingletonLock symlinks and .app bundles."""

    platform: HostPlatform = HostPlatform.MACOS

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        return _inspect_posix_singleton_lock(user_data_dir)

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        return _cleanup_posix_stale_locks(user_data_dir)

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        channel_key = (browser_channel or "chrome").strip().lower()
        path_candidates = _CHANNEL_BINARY_CANDIDATES.get(
            channel_key,
            _CHANNEL_BINARY_CANDIDATES["chrome"],
        )
        return _resolve_binary_from_candidates(
            (*_MACOS_BROWSER_CANDIDATES, *path_candidates),
            platform_label="macOS",
        )

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        with contextlib.suppress(OSError):
            user_data_dir.chmod(_DIR_PERMISSIONS_OWNER_ONLY)


class WindowsProfileStrategy:
    """Windows Chromium strategy handling lockfile exclusivity and Network/Cookies layout."""

    platform: HostPlatform = HostPlatform.WINDOWS

    def __init__(self, *, lock_probe: Callable[[Path], bool] | None = None) -> None:
        self._lock_probe: Callable[[Path], bool] = lock_probe or _default_windows_lock_probe

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        lockfile = user_data_dir / _WINDOWS_LOCKFILE
        if lockfile.exists():
            locked = self._lock_probe(lockfile)
            return ProfileLockState(
                is_locked=locked,
                is_stale=not locked,
                lock_paths=(lockfile,),
            )

        singleton_lock = user_data_dir / _POSIX_PRIMARY_LOCK
        if _path_present(singleton_lock):
            return ProfileLockState(is_locked=True, is_stale=False, lock_paths=(singleton_lock,))

        return ProfileLockState(is_locked=False, is_stale=False)

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        return _unlink_stale_lock_paths(self.inspect_lock(user_data_dir))

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        channel_key = (browser_channel or "chrome").strip().lower()
        path_candidates = _WINDOWS_CHANNEL_EXECUTABLES.get(
            channel_key,
            _WINDOWS_CHANNEL_EXECUTABLES["chrome"],
        )
        candidates = (
            *path_candidates,
            *(str(p) for p in _windows_browser_candidates()),
        )
        return _resolve_binary_from_candidates(candidates, platform_label="Windows")

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        # Windows NTFS ACLs do not map cleanly to POSIX chmod 0o700 bits.
        _ = user_data_dir


class AndroidProfileStrategy:
    """Android architectural extension slot for future WebView/ADB profile support (ADR-082).

    Android browsers and WebViews reside inside app-private sandboxes without desktop
    Chromium SingletonLock/lockfile primitives or direct desktop binary spawning.
    Future implementations should integrate ADB port-forwarding or Android Custom Tabs
    session provisioning here without altering Application or Presentation boundaries.
    """

    platform: HostPlatform = HostPlatform.ANDROID

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        _ = user_data_dir
        return ProfileLockState(is_locked=False, is_stale=False)

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        _ = user_data_dir
        return 0

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        _ = browser_channel
        raise LLMInfrastructureError(
            "Native interactive browser bootstrap is not yet implemented for Android "
            "(WebView/ADB sandbox extension slot; see ADR-082)."
        )

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        _ = user_data_dir


class UnknownProfileStrategy:
    """Conservative fallback strategy for unrecognized host operating systems."""

    platform: HostPlatform = HostPlatform.UNKNOWN

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        lockfile = user_data_dir / _WINDOWS_LOCKFILE
        singleton = user_data_dir / _POSIX_PRIMARY_LOCK
        present = tuple(p for p in (lockfile, singleton) if _path_present(p))
        return ProfileLockState(is_locked=bool(present), is_stale=False, lock_paths=present)

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        _ = user_data_dir
        return 0

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        channel_key = (browser_channel or "chrome").strip().lower()
        candidates = _CHANNEL_BINARY_CANDIDATES.get(
            channel_key, _CHANNEL_BINARY_CANDIDATES["chrome"]
        )
        return _resolve_binary_from_candidates(candidates, platform_label="Unknown OS")

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        _ = user_data_dir


def detect_host_platform(sys_platform: str | None = None) -> HostPlatform:
    """Detect canonical HostPlatform from sys.platform and Android environment markers."""
    raw = (sys_platform if sys_platform is not None else sys.platform).strip().lower()
    if "android" in raw or os.environ.get("ANDROID_ROOT") or os.environ.get("ANDROID_DATA"):
        return HostPlatform.ANDROID
    if raw.startswith("linux"):
        return HostPlatform.LINUX
    if raw == "darwin":
        return HostPlatform.MACOS
    if raw.startswith(("win32", "cygwin", "msys")):
        return HostPlatform.WINDOWS
    return HostPlatform.UNKNOWN


def get_platform_profile_strategy(platform: HostPlatform | None = None) -> PlatformProfileStrategy:
    """Return PlatformProfileStrategy for host platform using Name-Based Fallback matching."""
    resolved = platform if platform is not None else detect_host_platform()
    match resolved:
        case HostPlatform.LINUX:
            return LinuxProfileStrategy()
        case HostPlatform.MACOS:
            return MacOSProfileStrategy()
        case HostPlatform.WINDOWS:
            return WindowsProfileStrategy()
        case HostPlatform.ANDROID:
            return AndroidProfileStrategy()
        case HostPlatform.UNKNOWN:
            return UnknownProfileStrategy()
        case _:
            # Name-Based Fallback guarding against dynamic module/enum identity mismatches.
            match str(resolved).lower():
                case "linux":
                    return LinuxProfileStrategy()
                case "macos":
                    return MacOSProfileStrategy()
                case "windows":
                    return WindowsProfileStrategy()
                case "android":
                    return AndroidProfileStrategy()
                case _:
                    return UnknownProfileStrategy()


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
            with contextlib.closing(sqlite3.connect(uri, uri=True)) as conn:
                row = conn.execute(query, params).fetchone()
                if row is not None:
                    return True
        except (sqlite3.Error, OSError):
            continue
    return False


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

    cmd = [
        binary,
        f"--user-data-dir={resolved_dir.resolve()}",
        "--no-first-run",
        "--no-default-browser-check",
        url,
    ]
    try:
        subprocess.run(cmd, check=False)
    except OSError as exc:
        raise LLMInfrastructureError(
            f"Failed to launch native browser '{binary}' for Gemini Web sign-in: {exc}"
        ) from exc

    return inspect_gemini_web_profile(resolved_dir, strategy=active_strategy)
