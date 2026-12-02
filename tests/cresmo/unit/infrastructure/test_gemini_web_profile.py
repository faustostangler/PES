"""Hermetic unit tests for OS-agnostic Gemini Web profile inspection & bootstrap (ADR-082 / SPEC-082)."""

from __future__ import annotations

import contextlib
import errno
import os
import sqlite3
import subprocess
import sys
import types
from enum import StrEnum
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile import (
    AUTH_COOKIE_NAMES,
    AndroidProfileStrategy,
    GeminiWebProfileStatus,
    HostPlatform,
    LinuxProfileStrategy,
    MacOSProfileStrategy,
    ProfileLockState,
    UnknownProfileStrategy,
    WindowsProfileStrategy,
    bootstrap_gemini_web_profile,
    cleanup_stale_profile_locks,
    detect_host_platform,
    get_platform_profile_strategy,
    inspect_gemini_web_profile,
    resolve_native_browser_binary,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies import (
    _default_windows_lock_probe,
    _is_pid_alive,
    _windows_browser_candidates,
)


def _create_cookies_db(db_path: Path, rows: list[tuple[str, str]]) -> None:
    """Create a minimal Chromium SQLite Cookies database with host_key and name rows."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        conn.execute(
            "CREATE TABLE cookies (host_key TEXT NOT NULL, name TEXT NOT NULL, value TEXT DEFAULT '')"
        )
        conn.executemany(
            "INSERT INTO cookies (host_key, name, value) VALUES (?, ?, 'secret_ignored')",
            rows,
        )
        conn.commit()


class TestPlatformDetectionAndStrategy:
    """Verify OS-agnostic platform detection and strategy dispatch (AC-11)."""

    def test_detect_host_platform_variants(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("ANDROID_ROOT", raising=False)
        monkeypatch.delenv("ANDROID_DATA", raising=False)
        assert detect_host_platform("linux") is HostPlatform.LINUX
        assert detect_host_platform("linux2") is HostPlatform.LINUX
        assert detect_host_platform("darwin") is HostPlatform.MACOS
        assert detect_host_platform("win32") is HostPlatform.WINDOWS
        assert detect_host_platform("cygwin") is HostPlatform.WINDOWS
        assert detect_host_platform("android") is HostPlatform.ANDROID
        assert detect_host_platform("freebsd14") is HostPlatform.UNKNOWN

        monkeypatch.setenv("ANDROID_ROOT", "/system")
        assert detect_host_platform("linux") is HostPlatform.ANDROID

    def test_get_platform_profile_strategy_mappings(self) -> None:
        assert isinstance(get_platform_profile_strategy(HostPlatform.LINUX), LinuxProfileStrategy)
        assert isinstance(get_platform_profile_strategy(HostPlatform.MACOS), MacOSProfileStrategy)
        assert isinstance(
            get_platform_profile_strategy(HostPlatform.WINDOWS), WindowsProfileStrategy
        )
        assert isinstance(
            get_platform_profile_strategy(HostPlatform.ANDROID), AndroidProfileStrategy
        )
        assert isinstance(
            get_platform_profile_strategy(HostPlatform.UNKNOWN), UnknownProfileStrategy
        )


class TestCookieDatabaseInspection:
    """Verify read-only SQLite cookie inspection across profile states (AC-02, AC-04)."""

    def test_missing_directory_returns_not_ready(self, tmp_path: Path) -> None:
        missing = tmp_path / "nonexistent_profile"
        status = inspect_gemini_web_profile(missing, platform=HostPlatform.LINUX)
        assert isinstance(status, GeminiWebProfileStatus)
        assert status.exists is False
        assert status.has_auth_cookies is False
        assert status.is_ready is False
        reason = status.diagnostic_reason()
        assert reason is not None
        assert "cresmo login-web" in reason

    def test_anonymous_cookies_only_returns_not_authenticated(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "profile"
        _create_cookies_db(
            profile_dir / "Default" / "Cookies",
            [
                (".gemini.google.com", "_ga"),
                (".google.com", "NID"),
                ("gemini.google.com", "COMPASS"),
            ],
        )
        status = inspect_gemini_web_profile(profile_dir, platform=HostPlatform.LINUX)
        assert status.exists is True
        assert status.has_auth_cookies is False
        assert status.is_ready is False
        reason = status.diagnostic_reason()
        assert reason is not None
        assert "cresmo login-web" in reason

    @pytest.mark.parametrize("cookie_name", sorted(AUTH_COOKIE_NAMES))
    def test_valid_google_auth_cookies_mark_profile_ready(
        self, tmp_path: Path, cookie_name: str
    ) -> None:
        profile_dir = tmp_path / "profile"
        _create_cookies_db(
            profile_dir / "Default" / "Cookies",
            [(".google.com", cookie_name)],
        )
        status = inspect_gemini_web_profile(profile_dir, platform=HostPlatform.LINUX)
        assert status.exists is True
        assert status.is_locked is False
        assert status.has_auth_cookies is True
        assert status.is_ready is True
        assert status.diagnostic_reason() is None

    def test_windows_network_cookies_layout_supported(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "win_profile"
        _create_cookies_db(
            profile_dir / "Default" / "Network" / "Cookies",
            [(".google.com", "__Secure-1PSID")],
        )
        strategy = WindowsProfileStrategy(lock_probe=lambda _p: False)
        status = inspect_gemini_web_profile(profile_dir, strategy=strategy)
        assert status.platform is HostPlatform.WINDOWS
        assert status.has_auth_cookies is True
        assert status.is_ready is True

    def test_corrupted_sqlite_file_degrades_gracefully(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "corrupt_profile"
        cookies_path = profile_dir / "Default" / "Cookies"
        cookies_path.parent.mkdir(parents=True, exist_ok=True)
        cookies_path.write_bytes(b"not a valid sqlite database")

        status = inspect_gemini_web_profile(profile_dir, platform=HostPlatform.LINUX)
        assert status.exists is True
        assert status.has_auth_cookies is False
        assert status.is_ready is False
        assert status.diagnostic_reason() is not None


class TestLockInspectionAndCleanup:
    """Verify OS-agnostic Chromium lock detection and stale lock cleanup (AC-03, AC-11)."""

    def test_posix_dangling_symlink_alive_pid_is_locked(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        profile_dir = tmp_path / "linux_locked"
        _create_cookies_db(profile_dir / "Default" / "Cookies", [(".google.com", "SID")])
        (profile_dir / "SingletonLock").symlink_to("myhost-424242")

        monkeypatch.setattr("socket.gethostname", lambda: "myhost")
        monkeypatch.setattr("os.kill", lambda pid, sig: None)

        status = inspect_gemini_web_profile(profile_dir, platform=HostPlatform.LINUX)
        assert status.is_locked is True
        assert status.holder_pid == 424242
        assert status.has_stale_lock is False
        assert status.is_ready is False
        reason = status.diagnostic_reason()
        assert reason is not None
        assert "424242" in reason

        # Live lock must never be deleted during stale cleanup
        removed = cleanup_stale_profile_locks(profile_dir, platform=HostPlatform.LINUX)
        assert removed == 0
        assert (profile_dir / "SingletonLock").is_symlink()

    def test_posix_dangling_symlink_dead_pid_is_stale_and_cleaned(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        profile_dir = tmp_path / "macos_stale"
        _create_cookies_db(profile_dir / "Default" / "Cookies", [(".google.com", "SID")])
        (profile_dir / "SingletonLock").symlink_to("macbook-999999")
        (profile_dir / "SingletonCookie").symlink_to("12345678")
        (profile_dir / "SingletonSocket").symlink_to("/tmp/fake.sock")

        monkeypatch.setattr("socket.gethostname", lambda: "macbook")

        def _dead_pid(_pid: int, _sig: int) -> None:
            raise ProcessLookupError(3, "No such process")

        monkeypatch.setattr("os.kill", _dead_pid)

        status = inspect_gemini_web_profile(profile_dir, platform=HostPlatform.MACOS)
        assert status.is_locked is False
        assert status.has_stale_lock is True
        assert status.holder_pid == 999999
        assert status.is_ready is True

        removed = cleanup_stale_profile_locks(profile_dir, platform=HostPlatform.MACOS)
        assert removed == 3
        assert not (profile_dir / "SingletonLock").is_symlink()
        assert not (profile_dir / "SingletonCookie").is_symlink()
        assert not (profile_dir / "SingletonSocket").is_symlink()

    def test_posix_foreign_host_and_regular_file_are_conservatively_locked(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr("socket.gethostname", lambda: "local-host")
        foreign = tmp_path / "foreign"
        foreign.mkdir()
        (foreign / "SingletonLock").symlink_to("other-host-1234")
        assert inspect_gemini_web_profile(foreign, platform=HostPlatform.LINUX).is_locked is True

        regular = tmp_path / "regular"
        regular.mkdir()
        (regular / "SingletonLock").write_text("locked", encoding="utf-8")
        assert inspect_gemini_web_profile(regular, platform=HostPlatform.LINUX).is_locked is True

    def test_windows_lockfile_active_and_stale(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "win_locked"
        profile_dir.mkdir()
        (profile_dir / "lockfile").write_bytes(b"")

        active_strategy = WindowsProfileStrategy(lock_probe=lambda _p: True)
        active_lock = active_strategy.inspect_lock(profile_dir)
        assert active_lock.is_locked is True
        assert active_strategy.cleanup_stale_locks(profile_dir) == 0
        assert (profile_dir / "lockfile").exists()

        stale_strategy = WindowsProfileStrategy(lock_probe=lambda _p: False)
        stale_lock = stale_strategy.inspect_lock(profile_dir)
        assert stale_lock.is_locked is False
        assert stale_lock.is_stale is True
        assert stale_strategy.cleanup_stale_locks(profile_dir) == 1
        assert not (profile_dir / "lockfile").exists()

    def test_android_strategy_extension_slot_behavior(self, tmp_path: Path) -> None:
        strategy = AndroidProfileStrategy()
        lock_state = strategy.inspect_lock(tmp_path)
        assert lock_state == ProfileLockState(is_locked=False, is_stale=False)
        assert strategy.cleanup_stale_locks(tmp_path) == 0
        strategy.secure_directory_permissions(tmp_path)
        with pytest.raises(LLMInfrastructureError, match=r"Android.*ADR-082"):
            strategy.resolve_browser_binary("chrome")


class TestBrowserDiscoveryAndBootstrap:
    """Verify native binary resolution and clean non-CDP bootstrap (AC-05, AC-11)."""

    def test_resolve_native_browser_binary_linux_and_missing(self) -> None:
        with patch(
            "shutil.which",
            side_effect=lambda cmd: "/usr/bin/google-chrome" if cmd == "google-chrome" else None,
        ):
            assert (
                resolve_native_browser_binary("chrome", platform=HostPlatform.LINUX)
                == "/usr/bin/google-chrome"
            )

        with patch("shutil.which", return_value=None):
            with pytest.raises(LLMInfrastructureError, match="cresmo login-web|Chrome|Chromium"):
                resolve_native_browser_binary("chrome", platform=HostPlatform.LINUX)

    def test_resolve_native_browser_binary_windows_and_macos(self, tmp_path: Path) -> None:
        fake_mac_chrome = tmp_path / "Google Chrome"
        fake_mac_chrome.write_text("#!/bin/sh\n", encoding="utf-8")
        with (
            patch("shutil.which", return_value=None),
            patch(
                "cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies._MACOS_BROWSER_CANDIDATES",
                (str(fake_mac_chrome),),
            ),
        ):
            assert resolve_native_browser_binary("chrome", platform=HostPlatform.MACOS) == str(
                fake_mac_chrome
            )

        fake_win_chrome = tmp_path / "chrome.exe"
        fake_win_chrome.write_text("exe", encoding="utf-8")
        with (
            patch("shutil.which", return_value=None),
            patch(
                "cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies._windows_browser_candidates",
                return_value=(fake_win_chrome,),
            ),
        ):
            assert resolve_native_browser_binary("chrome", platform=HostPlatform.WINDOWS) == str(
                fake_win_chrome
            )

    def test_bootstrap_launches_native_browser_without_cdp_flags(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        profile_dir = tmp_path / "fresh_profile"
        monkeypatch.setattr("socket.gethostname", lambda: "myhost")

        def _fake_run(cmd: list[str], check: bool = False) -> subprocess.CompletedProcess[str]:
            assert check is False
            assert cmd[0] == "/usr/bin/google-chrome"
            assert f"--user-data-dir={profile_dir.resolve()}" in cmd
            assert "https://gemini.google.com/" in cmd
            joined = " ".join(cmd)
            assert "--enable-automation" not in joined
            assert "--remote-debugging-port" not in joined
            _create_cookies_db(
                profile_dir / "Default" / "Cookies",
                [(".google.com", "__Secure-1PSID")],
            )
            return subprocess.CompletedProcess(cmd, 0)

        with (
            patch("shutil.which", return_value="/usr/bin/google-chrome"),
            patch("subprocess.run", side_effect=_fake_run) as mock_run,
        ):
            status = bootstrap_gemini_web_profile(
                profile_dir,
                url="https://gemini.google.com/",
                browser_channel="chrome",
                platform=HostPlatform.LINUX,
            )

        mock_run.assert_called_once()
        assert status.is_ready is True
        if os.name == "posix":
            assert (profile_dir.stat().st_mode & 0o777) == 0o700

    def test_bootstrap_refuses_locked_profile(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        profile_dir = tmp_path / "locked_profile"
        profile_dir.mkdir()
        (profile_dir / "SingletonLock").symlink_to("myhost-12345")
        monkeypatch.setattr("socket.gethostname", lambda: "myhost")
        monkeypatch.setattr("os.kill", lambda _pid, _sig: None)

        with patch("subprocess.run") as mock_run:
            with pytest.raises(LLMInfrastructureError, match="locked"):
                bootstrap_gemini_web_profile(profile_dir, platform=HostPlatform.LINUX)
            mock_run.assert_not_called()

    def test_bootstrap_wraps_subprocess_oserror(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "oserror_profile"
        with (
            patch("shutil.which", return_value="/usr/bin/google-chrome"),
            patch("subprocess.run", side_effect=OSError("exec format error")),
        ):
            with pytest.raises(LLMInfrastructureError, match="Failed to launch native browser"):
                bootstrap_gemini_web_profile(profile_dir, platform=HostPlatform.LINUX)


class TestUnknownAndWindowsEdgePaths:
    """Verify fallback strategies, Name-Based Fallback, and native Windows probe (AC-03, AC-11)."""

    def test_unknown_strategy_and_name_based_fallback(self, tmp_path: Path) -> None:
        fallback_strat = get_platform_profile_strategy("windows")  # type: ignore[arg-type]
        assert isinstance(fallback_strat, WindowsProfileStrategy)
        unknown_by_str = get_platform_profile_strategy("solaris")  # type: ignore[arg-type]
        assert isinstance(unknown_by_str, UnknownProfileStrategy)

        unknown = UnknownProfileStrategy()
        assert unknown.cleanup_stale_locks(tmp_path) == 0
        unknown.secure_directory_permissions(tmp_path)
        assert unknown.inspect_lock(tmp_path).is_locked is False
        (tmp_path / "lockfile").write_bytes(b"")
        assert unknown.inspect_lock(tmp_path).is_locked is True
        assert len(unknown.resolve_cookies_db_paths(tmp_path)) == 2
        with patch(
            "shutil.which",
            side_effect=lambda cmd: "/usr/bin/chromium" if cmd == "chromium" else None,
        ):
            assert unknown.resolve_browser_binary("chromium") == "/usr/bin/chromium"

    def test_windows_channel_ordering_and_default_lock_probe(self, tmp_path: Path) -> None:
        from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies import (
            _default_windows_lock_probe,
        )

        win = WindowsProfileStrategy()
        with patch(
            "shutil.which",
            side_effect=lambda cmd: "C:\\chromium.exe" if cmd == "chromium.exe" else None,
        ):
            assert win.resolve_browser_binary("chromium") == "C:\\chromium.exe"

        missing_lock = tmp_path / "missing_lockfile"
        assert _default_windows_lock_probe(missing_lock) is False

        active_lock = tmp_path / "lockfile"
        active_lock.write_bytes(b"0")
        assert _default_windows_lock_probe(active_lock) is False

        if os.name == "posix":
            import fcntl

            with active_lock.open("rb+") as held:
                fcntl.flock(held.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                try:
                    assert _default_windows_lock_probe(active_lock) is True
                finally:
                    fcntl.flock(held.fileno(), fcntl.LOCK_UN)

        assert cleanup_stale_profile_locks(tmp_path / "does_not_exist") == 0


class TestProfileEdgeCasesAndStrategies:
    """Comprehensive hermetic coverage for OS strategies, lock edge cases, and fallbacks."""

    def test_detect_host_platform_android_data_msys_and_whitespace(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("ANDROID_ROOT", raising=False)
        monkeypatch.delenv("ANDROID_DATA", raising=False)
        assert detect_host_platform("  Darwin ") is HostPlatform.MACOS
        assert detect_host_platform("msys2") is HostPlatform.WINDOWS

        monkeypatch.setenv("ANDROID_DATA", "/data")
        assert detect_host_platform("linux") is HostPlatform.ANDROID

    def test_get_platform_profile_strategy_name_based_fallback(self) -> None:
        class _ForeignPlatform(StrEnum):
            LINUX = "LINUX"
            MACOS = "MacOS"
            WINDOWS = "Windows"
            ANDROID = "Android"
            SOLARIS = "Solaris"

        assert isinstance(
            get_platform_profile_strategy(_ForeignPlatform.LINUX),  # type: ignore[arg-type]
            LinuxProfileStrategy,
        )
        assert isinstance(
            get_platform_profile_strategy(_ForeignPlatform.MACOS),  # type: ignore[arg-type]
            MacOSProfileStrategy,
        )
        assert isinstance(
            get_platform_profile_strategy(_ForeignPlatform.WINDOWS),  # type: ignore[arg-type]
            WindowsProfileStrategy,
        )
        assert isinstance(
            get_platform_profile_strategy(_ForeignPlatform.ANDROID),  # type: ignore[arg-type]
            AndroidProfileStrategy,
        )
        assert isinstance(
            get_platform_profile_strategy(_ForeignPlatform.SOLARIS),  # type: ignore[arg-type]
            UnknownProfileStrategy,
        )

    def test_diagnostic_reason_exact_messages(self, tmp_path: Path) -> None:
        locked_no_pid = GeminiWebProfileStatus(
            user_data_dir=tmp_path,
            exists=True,
            is_locked=True,
            has_auth_cookies=True,
            holder_pid=None,
        )
        assert locked_no_pid.diagnostic_reason() == (
            f"Gemini Web profile '{tmp_path}' is currently locked by an active "
            "browser process. Close that browser window before running synthesis."
        )

        missing = GeminiWebProfileStatus(
            user_data_dir=tmp_path,
            exists=False,
            is_locked=False,
            has_auth_cookies=False,
        )
        assert missing.diagnostic_reason() == (
            f"Gemini Web profile directory '{tmp_path}' does not exist. "
            "Run 'cresmo login-web' to sign in to your Google account."
        )

    def test_is_pid_alive_boundaries_and_exceptions(self, monkeypatch: pytest.MonkeyPatch) -> None:
        kill_calls: list[tuple[int, int]] = []

        def _record_kill(pid: int, sig: int) -> None:
            kill_calls.append((pid, sig))

        monkeypatch.setattr("os.kill", _record_kill)
        assert _is_pid_alive(0) is False
        assert _is_pid_alive(-5) is False
        assert kill_calls == []

        assert _is_pid_alive(1) is True
        assert kill_calls == [(1, 0)]

        def _raise_perm(_pid: int, _sig: int) -> None:
            raise PermissionError("Operation not permitted")

        monkeypatch.setattr("os.kill", _raise_perm)
        assert _is_pid_alive(42) is True

        def _raise_oserror(_pid: int, _sig: int) -> None:
            raise OSError(errno.EINVAL, "Invalid argument")

        monkeypatch.setattr("os.kill", _raise_oserror)
        assert _is_pid_alive(42) is False

    def test_posix_lock_edge_cases_and_cleanup_errors(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr("socket.gethostname", lambda: "my-host")
        strategy = LinuxProfileStrategy()

        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()
        empty_state = strategy.inspect_lock(empty_dir)
        assert empty_state == ProfileLockState(is_locked=False, is_stale=False, lock_paths=())
        assert strategy.cleanup_stale_locks(empty_dir) == 0

        cookie_only = tmp_path / "cookie_only"
        cookie_only.mkdir()
        cookie_file = cookie_only / "SingletonCookie"
        cookie_file.write_text("1234", encoding="utf-8")
        cookie_state = strategy.inspect_lock(cookie_only)
        assert cookie_state == ProfileLockState(
            is_locked=False, is_stale=True, lock_paths=(cookie_file,)
        )

        reg_dir = tmp_path / "regular"
        reg_dir.mkdir()
        reg_lock = reg_dir / "SingletonLock"
        reg_lock.write_text("lock", encoding="utf-8")
        assert strategy.inspect_lock(reg_dir) == ProfileLockState(
            is_locked=True, is_stale=False, lock_paths=(reg_lock,)
        )
        assert strategy.cleanup_stale_locks(reg_dir) == 0

        readlink_err_dir = tmp_path / "readlink_err"
        readlink_err_dir.mkdir()
        err_lock = readlink_err_dir / "SingletonLock"
        err_lock.symlink_to("my-host-123")
        with patch("os.readlink", side_effect=OSError("readlink failed")):
            assert strategy.inspect_lock(readlink_err_dir) == ProfileLockState(
                is_locked=True, is_stale=False, lock_paths=(err_lock,)
            )

        no_dash_dir = tmp_path / "no_dash"
        no_dash_dir.mkdir()
        no_dash_lock = no_dash_dir / "SingletonLock"
        no_dash_lock.symlink_to("nohyphen")
        assert strategy.inspect_lock(no_dash_dir) == ProfileLockState(
            is_locked=True, is_stale=False, lock_paths=(no_dash_lock,)
        )

        bad_pid_dir = tmp_path / "bad_pid"
        bad_pid_dir.mkdir()
        bad_pid_lock = bad_pid_dir / "SingletonLock"
        bad_pid_lock.symlink_to("my-host-notapid")
        assert strategy.inspect_lock(bad_pid_dir) == ProfileLockState(
            is_locked=True, is_stale=False, lock_paths=(bad_pid_lock,)
        )

        hyphen_host_dir = tmp_path / "hyphen_host"
        hyphen_host_dir.mkdir()
        (hyphen_host_dir / "SingletonLock").symlink_to("my-host-777777")
        (hyphen_host_dir / "SingletonCookie").symlink_to("cookie")
        monkeypatch.setattr(
            "os.kill", lambda _pid, _sig: (_ for _ in ()).throw(ProcessLookupError())
        )
        hyphen_state = strategy.inspect_lock(hyphen_host_dir)
        assert hyphen_state.is_locked is False
        assert hyphen_state.is_stale is True
        assert hyphen_state.holder_pid == 777777

        alive_dir = tmp_path / "alive_host"
        alive_dir.mkdir()
        alive_lock = alive_dir / "SingletonLock"
        alive_lock.symlink_to("my-host-555")
        monkeypatch.setattr("os.kill", lambda _pid, _sig: None)
        assert strategy.inspect_lock(alive_dir) == ProfileLockState(
            is_locked=True, is_stale=False, holder_pid=555, lock_paths=(alive_lock,)
        )

        monkeypatch.setattr(
            "os.kill", lambda _pid, _sig: (_ for _ in ()).throw(ProcessLookupError())
        )
        orig_unlink = Path.unlink
        unlink_calls: list[tuple[Path, bool]] = []

        def _flaky_unlink(self: Path, missing_ok: bool = False) -> None:
            unlink_calls.append((self, missing_ok))
            if self.name == "SingletonLock":
                raise OSError("Permission denied")
            orig_unlink(self, missing_ok=missing_ok)

        with patch.object(Path, "unlink", _flaky_unlink):
            removed = strategy.cleanup_stale_locks(hyphen_host_dir)
        assert removed == 1
        assert all(missing_ok is True for _, missing_ok in unlink_calls)
        assert not (hyphen_host_dir / "SingletonCookie").exists()

    def test_cleanup_stale_profile_locks_missing_dir_and_strategy_dispatch(
        self, tmp_path: Path
    ) -> None:
        missing = tmp_path / "missing_dir"
        assert cleanup_stale_profile_locks(missing) == 0

        existing = tmp_path / "existing_dir"
        existing.mkdir()
        mock_strategy = MagicMock()
        mock_strategy.cleanup_stale_locks.return_value = 2
        assert cleanup_stale_profile_locks(existing, strategy=mock_strategy) == 2
        mock_strategy.cleanup_stale_locks.assert_called_once_with(existing)

        (existing / "lockfile").write_bytes(b"")
        with patch.object(WindowsProfileStrategy, "cleanup_stale_locks", return_value=1) as m_win:
            assert cleanup_stale_profile_locks(existing, platform=HostPlatform.WINDOWS) == 1
            m_win.assert_called_once_with(existing)

    def test_sqlite_inspection_falls_back_after_corrupted_primary_db(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "fallback_cookie_db"
        corrupt_primary = profile_dir / "Default" / "Network" / "Cookies"
        corrupt_primary.parent.mkdir(parents=True, exist_ok=True)
        corrupt_primary.write_bytes(b"corrupt")
        _create_cookies_db(profile_dir / "Default" / "Cookies", [(".google.com", "SID")])

        status = inspect_gemini_web_profile(profile_dir, platform=HostPlatform.LINUX)
        assert status.has_auth_cookies is True
        assert status.is_ready is True

    def test_inspect_gemini_web_profile_missing_and_existing_metadata(self, tmp_path: Path) -> None:
        missing = tmp_path / "absent"
        missing_status = inspect_gemini_web_profile(missing, platform=HostPlatform.MACOS)
        assert missing_status.user_data_dir == missing
        assert missing_status.exists is False
        assert missing_status.is_locked is False
        assert missing_status.platform is HostPlatform.MACOS

        present = tmp_path / "present"
        present.mkdir()
        present_status = inspect_gemini_web_profile(present, platform=HostPlatform.MACOS)
        assert present_status.user_data_dir == present
        assert present_status.exists is True
        assert present_status.platform is HostPlatform.MACOS

    def test_strategy_cookie_paths_permissions_and_browser_binaries(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        expected_desktop = (
            tmp_path / "Default" / "Network" / "Cookies",
            tmp_path / "Default" / "Cookies",
        )
        for strat_cls in (
            LinuxProfileStrategy,
            MacOSProfileStrategy,
            WindowsProfileStrategy,
            UnknownProfileStrategy,
            AndroidProfileStrategy,
        ):
            assert strat_cls().resolve_cookies_db_paths(tmp_path) == expected_desktop

        mac = MacOSProfileStrategy()
        linux = LinuxProfileStrategy()
        perm_dir = tmp_path / "perms"
        perm_dir.mkdir()
        mac.secure_directory_permissions(perm_dir)
        if os.name == "posix":
            assert (perm_dir.stat().st_mode & 0o777) == 0o700
        with patch.object(Path, "chmod", side_effect=OSError("chmod failed")):
            linux.secure_directory_permissions(perm_dir)
            mac.secure_directory_permissions(perm_dir)

        WindowsProfileStrategy().secure_directory_permissions(perm_dir)
        UnknownProfileStrategy().secure_directory_permissions(perm_dir)

        which_calls: list[str] = []

        def _which_chromium(cmd: str) -> str | None:
            which_calls.append(cmd)
            return "/usr/bin/chromium" if cmd == "chromium" else None

        with patch("shutil.which", side_effect=_which_chromium):
            assert (
                resolve_native_browser_binary(" CHROMIUM ", platform=HostPlatform.LINUX)
                == "/usr/bin/chromium"
            )
        assert which_calls[0] == "chromium"

        which_calls.clear()
        with patch("shutil.which", side_effect=_which_chromium):
            assert linux.resolve_browser_binary("unknown-chan") == "/usr/bin/chromium"
        assert which_calls[:2] == ["google-chrome", "google-chrome-stable"]

        which_calls.clear()
        with patch("shutil.which", side_effect=_which_chromium):
            assert linux.resolve_browser_binary(None) == "/usr/bin/chromium"
        assert which_calls[:2] == ["google-chrome", "google-chrome-stable"]

        which_calls.clear()
        with (
            patch("shutil.which", side_effect=_which_chromium),
            patch(
                "cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies._MACOS_BROWSER_CANDIDATES",
                (),
            ),
        ):
            assert mac.resolve_browser_binary("chromium") == "/usr/bin/chromium"
            assert which_calls[0] == "chromium"
            which_calls.clear()
            assert mac.resolve_browser_binary("unknown-chan") == "/usr/bin/chromium"
            assert which_calls[:2] == ["google-chrome", "google-chrome-stable"]
            which_calls.clear()
            assert mac.resolve_browser_binary(None) == "/usr/bin/chromium"
            assert which_calls[:2] == ["google-chrome", "google-chrome-stable"]

        with patch("shutil.which", return_value=None):
            with pytest.raises(LLMInfrastructureError) as exc_linux:
                linux.resolve_browser_binary("chrome")
            assert str(exc_linux.value) == (
                "No Chrome or Chromium browser executable found for Linux. "
                "Install Google Chrome/Chromium to run 'cresmo login-web'."
            )

            with patch(
                "cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies._MACOS_BROWSER_CANDIDATES",
                (),
            ):
                with pytest.raises(LLMInfrastructureError, match="for macOS\\."):
                    mac.resolve_browser_binary("chrome")

            with patch(
                "cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies._windows_browser_candidates",
                return_value=(),
            ):
                with pytest.raises(LLMInfrastructureError, match="for Windows\\."):
                    WindowsProfileStrategy().resolve_browser_binary("chrome")

            with pytest.raises(LLMInfrastructureError, match="for Unknown OS\\."):
                UnknownProfileStrategy().resolve_browser_binary("chrome")

        win_which_calls: list[str] = []

        def _which_win(cmd: str) -> str | None:
            win_which_calls.append(cmd)
            return f"C:\\{cmd}" if cmd == "chromium.exe" else None

        with (
            patch("shutil.which", side_effect=_which_win),
            patch(
                "cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies._windows_browser_candidates",
                return_value=(),
            ),
        ):
            assert WindowsProfileStrategy().resolve_browser_binary("chrome") == "C:\\chromium.exe"
        assert win_which_calls == ["chrome.exe", "chrome", "chromium.exe"]

        monkeypatch.setenv("PROGRAMFILES", "/pf")
        monkeypatch.setenv("PROGRAMFILES(X86)", "/pf86")
        monkeypatch.setenv("LOCALAPPDATA", "/local")
        assert _windows_browser_candidates() == (
            Path("/pf/Google/Chrome/Application/chrome.exe"),
            Path("/pf/Chromium/Application/chrome.exe"),
            Path("/pf86/Google/Chrome/Application/chrome.exe"),
            Path("/pf86/Chromium/Application/chrome.exe"),
            Path("/local/Google/Chrome/Application/chrome.exe"),
            Path("/local/Chromium/Application/chrome.exe"),
        )

        with pytest.raises(LLMInfrastructureError) as exc_android:
            AndroidProfileStrategy().resolve_browser_binary("chrome")
        assert str(exc_android.value) == (
            "Native interactive browser bootstrap is not yet implemented for Android "
            "(WebView/ADB sandbox extension slot; see ADR-082)."
        )

        custom_strat = MagicMock()
        custom_strat.resolve_browser_binary.return_value = "/custom/chrome"
        assert resolve_native_browser_binary("canary", strategy=custom_strat) == "/custom/chrome"
        custom_strat.resolve_browser_binary.assert_called_once_with(browser_channel="canary")

    def test_windows_lock_probe_and_strategy_edges(self, tmp_path: Path) -> None:
        missing_lock = tmp_path / "missing_lockfile"
        assert _default_windows_lock_probe(missing_lock) is False

        real_lock = tmp_path / "lockfile"
        real_lock.write_bytes(b"")
        with patch("os.open", wraps=os.open) as mock_posix_open:
            assert _default_windows_lock_probe(real_lock) is False
            mock_posix_open.assert_called_once_with(real_lock, os.O_RDONLY)

        with patch("fcntl.flock", side_effect=OSError("locked")):
            assert _default_windows_lock_probe(real_lock) is True

        with patch("os.open", side_effect=OSError("sharing violation")):
            assert _default_windows_lock_probe(real_lock) is True

        fake_msvcrt = types.SimpleNamespace(
            LK_NBLCK=6,
            LK_UNLCK=0,
            locking=MagicMock(side_effect=[None, None]),
        )
        with (
            patch("os.name", "nt"),
            patch("os.O_RDWR", 2, create=True),
            patch("os.open", return_value=99) as mock_nt_open,
            patch("os.close") as mock_close,
            patch.dict(sys.modules, {"msvcrt": fake_msvcrt}),
        ):
            assert _default_windows_lock_probe(real_lock) is False
            mock_nt_open.assert_called_once_with(real_lock, 2)
            fake_msvcrt.locking.assert_any_call(99, 6, 1)
            fake_msvcrt.locking.assert_any_call(99, 0, 1)
            mock_close.assert_called_once_with(99)

        fake_msvcrt_locked = types.SimpleNamespace(
            LK_NBLCK=6,
            LK_UNLCK=0,
            locking=MagicMock(side_effect=OSError("locked")),
        )
        with (
            patch("os.name", "nt"),
            patch("os.O_RDWR", 2, create=True),
            patch("os.open", return_value=99),
            patch("os.close") as mock_close,
            patch.dict(sys.modules, {"msvcrt": fake_msvcrt_locked}),
        ):
            assert _default_windows_lock_probe(real_lock) is True
            mock_close.assert_called_once_with(99)

        for incomplete_msvcrt in (
            types.SimpleNamespace(),
            types.SimpleNamespace(LK_NBLCK=6, LK_UNLCK=0, locking=None),
            types.SimpleNamespace(LK_NBLCK=None, LK_UNLCK=0, locking=MagicMock()),
        ):
            with (
                patch("os.name", "nt"),
                patch("os.O_RDWR", 2, create=True),
                patch("os.open", return_value=99),
                patch("os.close") as mock_close,
                patch.dict(sys.modules, {"msvcrt": incomplete_msvcrt}),
            ):
                assert _default_windows_lock_probe(real_lock) is False
                mock_close.assert_called_once_with(99)

        probed_paths: list[Path] = []

        def _record_probe(path: Path) -> bool:
            probed_paths.append(path)
            return False

        win_strat = WindowsProfileStrategy(lock_probe=_record_probe)
        win_dir = tmp_path / "win_dir"
        win_dir.mkdir()
        assert win_strat.inspect_lock(win_dir) == ProfileLockState(is_locked=False, is_stale=False)

        singleton_only = tmp_path / "win_singleton"
        singleton_only.mkdir()
        s_lock = singleton_only / "SingletonLock"
        s_lock.symlink_to("host-1")
        assert win_strat.inspect_lock(singleton_only) == ProfileLockState(
            is_locked=True, is_stale=False, lock_paths=(s_lock,)
        )

        lock_dir = tmp_path / "win_lockfile"
        lock_dir.mkdir()
        lf = lock_dir / "lockfile"
        lf.write_bytes(b"")
        assert win_strat.inspect_lock(lock_dir) == ProfileLockState(
            is_locked=False, is_stale=True, lock_paths=(lf,)
        )
        assert probed_paths == [lf]

        win_unlink_calls: list[bool] = []

        def _win_unlink_err(_self: Path, missing_ok: bool = False) -> None:
            win_unlink_calls.append(missing_ok)
            raise OSError("locked")

        with patch.object(Path, "unlink", _win_unlink_err):
            assert win_strat.cleanup_stale_locks(lock_dir) == 0
        assert win_unlink_calls == [True]

    def test_unknown_profile_strategy_full_contract(self, tmp_path: Path) -> None:
        strategy = UnknownProfileStrategy()
        empty_dir = tmp_path / "unk_empty"
        empty_dir.mkdir()
        assert strategy.inspect_lock(empty_dir) == ProfileLockState(
            is_locked=False, is_stale=False, lock_paths=()
        )
        assert strategy.cleanup_stale_locks(empty_dir) == 0

        locked_dir = tmp_path / "unk_locked"
        locked_dir.mkdir()
        lf = locked_dir / "lockfile"
        lf.write_bytes(b"")
        assert strategy.inspect_lock(locked_dir) == ProfileLockState(
            is_locked=True, is_stale=False, lock_paths=(lf,)
        )

        unk_which_calls: list[str] = []

        def _unk_which(cmd: str) -> str | None:
            unk_which_calls.append(cmd)
            return f"/usr/bin/{cmd}" if cmd == "chromium-browser" else None

        with patch("shutil.which", side_effect=_unk_which):
            assert strategy.resolve_browser_binary("chrome") == "/usr/bin/chromium-browser"
        assert unk_which_calls == [
            "google-chrome",
            "google-chrome-stable",
            "chromium",
            "chromium-browser",
        ]

        def _unk_which_chromium(cmd: str) -> str | None:
            unk_which_calls.append(cmd)
            return f"/usr/bin/{cmd}" if cmd == "chromium" else None

        unk_which_calls.clear()
        with patch("shutil.which", side_effect=_unk_which_chromium):
            assert strategy.resolve_browser_binary("chromium") == "/usr/bin/chromium"
        assert unk_which_calls == ["chromium"]

    def test_bootstrap_nested_creation_existing_dir_strategy_and_oserror(
        self, tmp_path: Path
    ) -> None:
        nested_dir = tmp_path / "a" / "b" / "profile"
        fake_strategy = MagicMock()
        fake_strategy.platform = HostPlatform.LINUX
        fake_strategy.inspect_lock.return_value = ProfileLockState(is_locked=False, is_stale=False)
        fake_strategy.resolve_cookies_db_paths.return_value = (nested_dir / "Default" / "Cookies",)
        fake_strategy.resolve_browser_binary.return_value = "/opt/chrome"

        run_calls: list[tuple[list[str], bool]] = []

        def _ok_run(cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
            run_calls.append((cmd, check))
            return subprocess.CompletedProcess(cmd, 0)

        with patch("subprocess.run", side_effect=_ok_run):
            status = bootstrap_gemini_web_profile(
                nested_dir,
                url="https://gemini.google.com/app",
                browser_channel="chromium",
                strategy=fake_strategy,
            )

        assert nested_dir.is_dir()
        fake_strategy.resolve_browser_binary.assert_called_once_with(browser_channel="chromium")
        fake_strategy.secure_directory_permissions.assert_called_once_with(nested_dir)
        fake_strategy.cleanup_stale_locks.assert_called_once_with(nested_dir)
        assert run_calls == [
            (
                [
                    "/opt/chrome",
                    f"--user-data-dir={nested_dir.resolve()}",
                    "--no-first-run",
                    "--no-default-browser-check",
                    "https://gemini.google.com/app",
                ],
                False,
            )
        ]
        assert status.exists is True
        assert status.platform is HostPlatform.LINUX
        assert fake_strategy.inspect_lock.call_count == 1

        win_profile = tmp_path / "win_bootstrap"
        with (
            patch.object(
                WindowsProfileStrategy, "resolve_browser_binary", return_value="C:\\chrome.exe"
            ) as mock_win_bin,
            patch("subprocess.run", side_effect=_ok_run),
        ):
            win_status = bootstrap_gemini_web_profile(win_profile, platform=HostPlatform.WINDOWS)
        mock_win_bin.assert_called_once()
        assert win_status.platform is HostPlatform.WINDOWS

        with patch("subprocess.run", side_effect=OSError("Exec format error")):
            with pytest.raises(LLMInfrastructureError) as exc_info:
                bootstrap_gemini_web_profile(nested_dir, strategy=fake_strategy)
        assert str(exc_info.value) == (
            "Failed to launch native browser '/opt/chrome' for Gemini Web sign-in: Exec format error"
        )

        locked_strategy = MagicMock()
        locked_strategy.platform = HostPlatform.LINUX
        locked_strategy.inspect_lock.return_value = ProfileLockState(
            is_locked=True, is_stale=False, holder_pid=888
        )
        locked_strategy.resolve_cookies_db_paths.return_value = ()
        with pytest.raises(LLMInfrastructureError, match="Close that browser window"):
            bootstrap_gemini_web_profile(nested_dir, strategy=locked_strategy)
