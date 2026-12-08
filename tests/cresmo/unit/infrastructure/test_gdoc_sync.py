"""Hermetic unit tests for GDocSyncCache and GDocsCliDocFetcher (ADR-086 / SPEC-086)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from cresmo.infrastructure.adapters.prompts.gdoc_sync import (
    GDocsCliDocFetcher,
    GDocSyncCache,
    RemoteDocFetchError,
)


class FakeRemoteDocFetcher:
    """Deterministic in-memory RemoteDocFetcher test double."""

    def __init__(
        self,
        responses: list[str | Exception],
    ) -> None:
        self._responses = list(responses)
        self.calls: list[tuple[str, str | None]] = []

    def fetch(self, doc_id: str, tab_id: str | None = None) -> str:
        self.calls.append((doc_id, tab_id))
        if not self._responses:
            raise AssertionError("Unexpected extra fetch call.")
        outcome = self._responses.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class FakeClock:
    """Mutable monotonic/epoch clock for deterministic TTL testing."""

    def __init__(self, initial: float = 1_000.0) -> None:
        self.now = initial

    def __call__(self) -> float:
        return self.now


class TestGDocSyncCache:
    """Unit tests for TTL disk caching and stale-while-offline graceful degradation."""

    def test_fetches_writes_cache_and_serves_within_ttl(self, tmp_path: Path) -> None:
        fetcher = FakeRemoteDocFetcher(["# Universal Rules v1"])
        clock = FakeClock(initial=1_000.0)
        cache = GDocSyncCache(
            cache_dir=tmp_path / "gdocs",
            fetcher=fetcher,
            ttl_seconds=300,
            clock=clock,
        )

        first = cache.resolve("doc-123", tab_id="t.0")
        assert first == "# Universal Rules v1"
        assert fetcher.calls == [("doc-123", "t.0")]
        cache_file = cache.cache_path_for("doc-123", tab_id="t.0")
        assert cache_file.is_file()
        assert cache_file.read_text(encoding="utf-8") == "# Universal Rules v1"

        # Advance clock within TTL -> must NOT invoke fetcher again
        clock.now = 1_250.0
        second = cache.resolve("doc-123", tab_id="t.0")
        assert second == "# Universal Rules v1"
        assert len(fetcher.calls) == 1

    def test_refreshes_cache_when_ttl_expires(self, tmp_path: Path) -> None:
        fetcher = FakeRemoteDocFetcher(["# v1", "# v2"])
        clock = FakeClock(initial=1_000.0)
        cache = GDocSyncCache(
            cache_dir=tmp_path / "gdocs",
            fetcher=fetcher,
            ttl_seconds=60,
            clock=clock,
        )

        assert cache.resolve("doc-123") == "# v1"
        clock.now = 1_061.0
        assert cache.resolve("doc-123") == "# v2"
        assert len(fetcher.calls) == 2
        assert cache.cache_path_for("doc-123").read_text(encoding="utf-8") == "# v2"

    def test_falls_back_to_stale_cache_when_remote_fetch_fails(self, tmp_path: Path) -> None:
        fetcher = FakeRemoteDocFetcher(["# Cached v1", RemoteDocFetchError("network down")])
        clock = FakeClock(initial=1_000.0)
        cache = GDocSyncCache(
            cache_dir=tmp_path / "gdocs",
            fetcher=fetcher,
            ttl_seconds=60,
            clock=clock,
        )

        assert cache.resolve("doc-123", tab_id="t.0") == "# Cached v1"
        clock.now = 2_000.0
        assert cache.resolve("doc-123", tab_id="t.0") == "# Cached v1"
        assert len(fetcher.calls) == 2

    def test_returns_none_when_cold_and_remote_fetch_fails(self, tmp_path: Path) -> None:
        fetcher = FakeRemoteDocFetcher([RemoteDocFetchError("gdocs binary missing")])
        cache = GDocSyncCache(
            cache_dir=tmp_path / "gdocs",
            fetcher=fetcher,
            ttl_seconds=300,
        )

        assert cache.resolve("doc-cold") is None
        assert fetcher.calls == [("doc-cold", None)]

    def test_disabled_sync_never_calls_fetcher_and_reads_existing_cache(
        self, tmp_path: Path
    ) -> None:
        fetcher = FakeRemoteDocFetcher([AssertionError("Fetcher must not be called when disabled")])
        cache = GDocSyncCache(
            cache_dir=tmp_path / "gdocs",
            fetcher=fetcher,
            ttl_seconds=300,
            enabled=False,
        )

        assert cache.resolve("doc-123") is None
        path = cache.cache_path_for("doc-123")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Pre-seeded Cache", encoding="utf-8")
        assert cache.resolve("doc-123") == "# Pre-seeded Cache"
        assert fetcher.calls == []


class TestGDocsCliDocFetcher:
    """Hermetic unit tests for GDocsCliDocFetcher subprocess invocation."""

    def test_fetch_builds_expected_command_with_tab_and_returns_stdout(self) -> None:
        completed = subprocess.CompletedProcess(
            args=["gdocs", "readonly", "read", "doc-abc", "--tab", "t.0"],
            returncode=0,
            stdout="# Live Doc Content\n",
            stderr="",
        )
        with patch("subprocess.run", return_value=completed) as mock_run:
            fetcher = GDocsCliDocFetcher(timeout_seconds=12.0)
            result = fetcher.fetch("doc-abc", tab_id="t.0")

        assert result == "# Live Doc Content"
        mock_run.assert_called_once_with(
            ["gdocs", "readonly", "read", "doc-abc", "--tab", "t.0"],
            capture_output=True,
            text=True,
            timeout=12.0,
            check=False,
        )

    def test_fetch_raises_on_nonzero_exit_or_missing_binary(self) -> None:
        failed = subprocess.CompletedProcess(
            args=["gdocs", "readonly", "read", "doc-abc"],
            returncode=1,
            stdout="",
            stderr="auth expired",
        )
        with patch("subprocess.run", return_value=failed):
            with pytest.raises(RemoteDocFetchError, match="auth expired"):
                GDocsCliDocFetcher().fetch("doc-abc")

        with patch("subprocess.run", side_effect=FileNotFoundError("gdocs")):
            with pytest.raises(RemoteDocFetchError):
                GDocsCliDocFetcher().fetch("doc-abc")
