"""OS-specific Chromium profile lock, cookie layout, and binary strategies (Stepdown order)."""

from __future__ import annotations

import os
import shutil
import socket
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Final

import structlog

from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.models import (
    GEMINI_WEB_LOGIN_COMMAND,
    HostPlatform,
    PlatformProfileStrategy,
    ProfileLockState,
)
from cresmo.infrastructure.config.llm_providers import DEFAULT_GEMINI_WEB_BROWSER_CHANNEL

logger = structlog.get_logger(__name__)

_POSIX_SINGLETON_LOCK_FILES: Final[tuple[str, ...]] = (
    "SingletonLock",
    "SingletonCookie",
    "SingletonSocket",
)
_POSIX_PRIMARY_LOCK: Final[str] = "SingletonLock"
_WINDOWS_LOCKFILE: Final[str] = "lockfile"
_DIR_PERMISSIONS_OWNER_ONLY: Final[int] = 0o700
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


def detect_host_platform(sys_platform: str | None = None) -> HostPlatform:
    """Detect canonical HostPlatform from sys.platform and Android environment markers."""
    raw_platform = (sys_platform if sys_platform is not None else sys.platform).strip().lower()
    if (
        "android" in raw_platform
        or os.environ.get("ANDROID_ROOT")
        or os.environ.get("ANDROID_DATA")
    ):
        return HostPlatform.ANDROID
    if raw_platform.startswith("linux"):
        return HostPlatform.LINUX
    if raw_platform == "darwin":
        return HostPlatform.MACOS
    if raw_platform.startswith(("win32", "cygwin", "msys")):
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


class LinuxProfileStrategy:
    """Linux Chromium strategy handling POSIX SingletonLock symlinks and 0o700 perms."""

    platform: HostPlatform = HostPlatform.LINUX

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        """Inspect POSIX SingletonLock symlink state on Linux."""
        return _inspect_posix_singleton_lock(user_data_dir)

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        """Delete stale POSIX lock artifacts when no holder PID is alive."""
        return _cleanup_posix_stale_locks(user_data_dir)

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        """Return ordered Chromium SQLite Cookies paths on Linux."""
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        """Resolve native Chrome or Chromium binary on Linux."""
        candidates = _resolve_channel_candidates(browser_channel, _CHANNEL_BINARY_CANDIDATES)
        return _resolve_binary_from_candidates(candidates, platform_label="Linux")

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        """Enforce owner-only 0o700 directory permissions on Linux."""
        _secure_posix_permissions(user_data_dir)


class MacOSProfileStrategy:
    """macOS Chromium strategy handling POSIX SingletonLock symlinks and .app bundles."""

    platform: HostPlatform = HostPlatform.MACOS

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        """Inspect POSIX SingletonLock symlink state on macOS."""
        return _inspect_posix_singleton_lock(user_data_dir)

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        """Delete stale POSIX lock artifacts when no holder PID is alive."""
        return _cleanup_posix_stale_locks(user_data_dir)

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        """Return ordered Chromium SQLite Cookies paths on macOS."""
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        """Resolve native .app bundle or PATH Chromium executable on macOS."""
        path_candidates = _resolve_channel_candidates(browser_channel, _CHANNEL_BINARY_CANDIDATES)
        return _resolve_binary_from_candidates(
            (*_MACOS_BROWSER_CANDIDATES, *path_candidates),
            platform_label="macOS",
        )

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        """Enforce owner-only 0o700 directory permissions on macOS."""
        _secure_posix_permissions(user_data_dir)


class WindowsProfileStrategy:
    """Windows Chromium strategy handling lockfile exclusivity and Network/Cookies layout."""

    platform: HostPlatform = HostPlatform.WINDOWS

    def __init__(self, *, lock_probe: Callable[[Path], bool] | None = None) -> None:
        self._lock_probe: Callable[[Path], bool] = lock_probe or _default_windows_lock_probe

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        """Inspect Windows Chromium lockfile exclusivity or stray SingletonLock."""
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
        """Delete unlocked stale Windows lockfiles safely."""
        return _unlink_stale_lock_paths(self.inspect_lock(user_data_dir))

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        """Return ordered Chromium SQLite Cookies paths on Windows."""
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        """Resolve native Chrome or Chromium executable on Windows."""
        path_candidates = _resolve_channel_candidates(
            browser_channel, _WINDOWS_CHANNEL_EXECUTABLES
        )
        candidates = (
            *path_candidates,
            *(str(candidate_path) for candidate_path in _windows_browser_candidates()),
        )
        return _resolve_binary_from_candidates(candidates, platform_label="Windows")

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        """No-op on Windows because NTFS ACLs do not map to POSIX chmod bits."""
        _ = user_data_dir


class AndroidProfileStrategy:
    """Android architectural extension slot for future WebView/ADB profile support (ADR-082)."""

    platform: HostPlatform = HostPlatform.ANDROID

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        """Return unlocked state because Android WebView sandboxes omit desktop lockfiles."""
        _ = user_data_dir
        return ProfileLockState(is_locked=False, is_stale=False)

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        """No-op cleanup for Android extension slot."""
        _ = user_data_dir
        return 0

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        """Return candidate Chromium cookie database paths for Android."""
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        """Raise actionable error explaining Android native interactive bootstrap slot."""
        _ = browser_channel
        raise LLMInfrastructureError(
            "Native interactive browser bootstrap is not yet implemented for Android "
            "(WebView/ADB sandbox extension slot; see ADR-082)."
        )

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        """No-op permission enforcement for Android app-private sandbox."""
        _ = user_data_dir


class UnknownProfileStrategy:
    """Conservative fallback strategy for unrecognized host operating systems."""

    platform: HostPlatform = HostPlatform.UNKNOWN

    def inspect_lock(self, user_data_dir: Path) -> ProfileLockState:
        """Conservatively treat any present lock file as locked on unknown platforms."""
        lockfile = user_data_dir / _WINDOWS_LOCKFILE
        singleton = user_data_dir / _POSIX_PRIMARY_LOCK
        present = tuple(
            candidate_path for candidate_path in (lockfile, singleton) if _path_present(candidate_path)
        )
        return ProfileLockState(is_locked=bool(present), is_stale=False, lock_paths=present)

    def cleanup_stale_locks(self, user_data_dir: Path) -> int:
        """Skip automatic lock deletion on unrecognized platforms."""
        _ = user_data_dir
        return 0

    def resolve_cookies_db_paths(self, user_data_dir: Path) -> tuple[Path, ...]:
        """Return standard Chromium cookie paths on unknown platforms."""
        return _resolve_desktop_cookies_db_paths(user_data_dir)

    def resolve_browser_binary(self, browser_channel: str | None = None) -> str:
        """Resolve standard Chromium binary candidates on unknown platforms."""
        candidates = _resolve_channel_candidates(browser_channel, _CHANNEL_BINARY_CANDIDATES)
        return _resolve_binary_from_candidates(candidates, platform_label="Unknown OS")

    def secure_directory_permissions(self, user_data_dir: Path) -> None:
        """No-op permission enforcement on unknown platforms."""
        _ = user_data_dir


def _resolve_channel_candidates(
    browser_channel: str | None,
    candidates_by_channel: dict[str, tuple[str, ...]],
) -> tuple[str, ...]:
    channel_key = (browser_channel or DEFAULT_GEMINI_WEB_BROWSER_CHANNEL).strip().lower()
    return candidates_by_channel.get(
        channel_key,
        candidates_by_channel[DEFAULT_GEMINI_WEB_BROWSER_CHANNEL],
    )


def _secure_posix_permissions(user_data_dir: Path) -> None:
    try:
        user_data_dir.chmod(_DIR_PERMISSIONS_OWNER_ONLY)
    except OSError as exc:
        logger.debug("posix_chmod_failed", path=str(user_data_dir), error=str(exc))


def _resolve_desktop_cookies_db_paths(user_data_dir: Path) -> tuple[Path, ...]:
    return tuple(user_data_dir.joinpath(*parts) for parts in _DESKTOP_COOKIES_REL_PATHS)


def _inspect_posix_singleton_lock(user_data_dir: Path) -> ProfileLockState:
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


def _cleanup_posix_stale_locks(user_data_dir: Path) -> int:
    return _unlink_stale_lock_paths(_inspect_posix_singleton_lock(user_data_dir))


def _unlink_stale_lock_paths(lock_state: ProfileLockState) -> int:
    if lock_state.is_locked or not lock_state.is_stale:
        return 0
    removed = 0
    for lock_path in lock_state.lock_paths:
        try:
            lock_path.unlink(missing_ok=True)
            removed += 1
        except OSError as exc:
            logger.debug("stale_lock_unlink_failed", lock_path=str(lock_path), error=str(exc))
    return removed


def _resolve_binary_from_candidates(
    candidates: tuple[str, ...],
    *,
    platform_label: str,
) -> str:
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
    if not lock_path.exists():
        return False
    flags = os.O_RDWR if os.name == "nt" else os.O_RDONLY
    try:
        file_descriptor = os.open(lock_path, flags)
    except OSError:
        return True
    try:
        if os.name == "nt":
            import msvcrt  # Windows-only stdlib lock module

            locking_fn = getattr(msvcrt, "locking", None)
            lock_non_blocking = getattr(msvcrt, "LK_NBLCK", None)
            lock_unlock = getattr(msvcrt, "LK_UNLCK", None)
            if (
                callable(locking_fn)
                and isinstance(lock_non_blocking, int)
                and isinstance(lock_unlock, int)
            ):
                try:
                    locking_fn(file_descriptor, lock_non_blocking, 1)
                    locking_fn(file_descriptor, lock_unlock, 1)
                except OSError:
                    return True
            return False

        import fcntl  # POSIX-only stdlib lock module

        try:
            fcntl.flock(file_descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(file_descriptor, fcntl.LOCK_UN)
        except OSError:
            return True
        return False
    finally:
        os.close(file_descriptor)


def _windows_browser_candidates() -> tuple[Path, ...]:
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
            for relative_binary_path in relative_bins:
                candidates.append(Path(root) / relative_binary_path)
    return tuple(candidates)


def _path_present(path: Path) -> bool:
    return path.is_symlink() or path.exists()


def _is_pid_alive(pid: int) -> bool:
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


__all__ = [
    "AndroidProfileStrategy",
    "LinuxProfileStrategy",
    "MacOSProfileStrategy",
    "UnknownProfileStrategy",
    "WindowsProfileStrategy",
    "detect_host_platform",
    "get_platform_profile_strategy",
]
