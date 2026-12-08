"""Google Docs SSOT fetcher protocol and TTL disk cache for SkillDocumentLoader.

Conforms to:
    - ADR-086: Automatic Google Docs SSOT Sync & Recursive Dependency Resolution
    - SPEC-086: SkillDocumentLoader Google Docs SSOT Auto-Sync & Recursive Skill Resolution
"""

from __future__ import annotations

import os
import re
import subprocess
import time
from collections.abc import Callable
from pathlib import Path
from typing import Final, Protocol

import structlog

logger = structlog.get_logger(__name__)

_SAFE_CACHE_TOKEN_RE = re.compile(r"[^A-Za-z0-9._-]+")
_UTF8_ENCODING: Final[str] = "utf-8"
_DEFAULT_GDOCS_EXECUTABLE: Final[str] = "gdocs"
_DEFAULT_TIMEOUT_SECONDS: Final[float] = 15.0
_DEFAULT_TTL_SECONDS: Final[int] = 300
_CACHE_EXTENSION: Final[str] = ".md"
_TEMP_SUFFIX: Final[str] = ".tmp"
_TAB_SEPARATOR: Final[str] = "__"


class RemoteDocFetchError(RuntimeError):
    """Raised when a remote Google Doc cannot be fetched."""


class RemoteDocFetcher(Protocol):
    """Port protocol for fetching a Google Doc tab as Markdown text."""

    def fetch(self, doc_id: str, tab_id: str | None = None) -> str:
        """Fetch raw Markdown content for ``doc_id`` (optionally scoped to ``tab_id``)."""
        ...


class GDocsCliDocFetcher:
    """Adapter executing ``gdocs readonly read`` via subprocess without shell expansion."""

    def __init__(
        self,
        timeout_seconds: float = _DEFAULT_TIMEOUT_SECONDS,
        executable: str = _DEFAULT_GDOCS_EXECUTABLE,
    ) -> None:
        self._timeout_seconds = timeout_seconds
        self._executable = executable

    def fetch(self, doc_id: str, tab_id: str | None = None) -> str:
        """Fetch Google Doc content via the ``gdocs`` CLI.

        Args:
            doc_id: Google Docs document identifier.
            tab_id: Optional document tab identifier (e.g., ``"t.0"``).

        Returns:
            Stripped Markdown text returned by ``gdocs readonly read``.

        Raises:
            RemoteDocFetchError: If the CLI is missing, times out, fails, or returns empty output.
        """
        cmd: list[str] = [self._executable, "readonly", "read", doc_id]
        if tab_id:
            cmd.extend(["--tab", tab_id])

        try:
            completed = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self._timeout_seconds,
                check=False,
            )
        except (FileNotFoundError, OSError, subprocess.TimeoutExpired) as exc:
            raise RemoteDocFetchError(
                f"Failed to execute gdocs CLI for doc_id={doc_id}: {exc}"
            ) from exc

        if completed.returncode != 0:
            stderr_msg = completed.stderr.strip() or f"exit status {completed.returncode}"
            raise RemoteDocFetchError(
                f"gdocs CLI failed for doc_id={doc_id} tab_id={tab_id}: {stderr_msg}"
            )

        content = completed.stdout.strip()
        if not content:
            raise RemoteDocFetchError(
                f"gdocs CLI returned empty output for doc_id={doc_id} tab_id={tab_id}"
            )
        return content


class GDocSyncCache:
    """TTL-aware atomic disk cache with stale-while-offline fallback for remote Google Docs."""

    def __init__(
        self,
        cache_dir: Path,
        *,
        fetcher: RemoteDocFetcher | None = None,
        ttl_seconds: int = _DEFAULT_TTL_SECONDS,
        enabled: bool = True,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._cache_dir = cache_dir
        self._fetcher: RemoteDocFetcher = fetcher or GDocsCliDocFetcher()
        self._ttl_seconds = ttl_seconds
        self._enabled = enabled
        self._clock: Callable[[], float] = clock or time.time

    def cache_path_for(self, doc_id: str, tab_id: str | None = None) -> Path:
        """Return deterministic disk cache path for ``(doc_id, tab_id)``."""
        safe_doc = _SAFE_CACHE_TOKEN_RE.sub("_", doc_id.strip())
        if tab_id:
            safe_tab = _SAFE_CACHE_TOKEN_RE.sub("_", tab_id.strip())
            filename = f"{safe_doc}{_TAB_SEPARATOR}{safe_tab}{_CACHE_EXTENSION}"
        else:
            filename = f"{safe_doc}{_CACHE_EXTENSION}"
        return self._cache_dir / filename

    def _read_disk_cache(self, path: Path) -> tuple[str, float] | None:
        if not path.is_file():
            return None
        try:
            text = path.read_text(encoding=_UTF8_ENCODING).strip()
            mtime = path.stat().st_mtime
        except OSError as exc:
            logger.warning("gdoc_sync_cache_read_failed", path=str(path), error=str(exc))
            return None
        if not text:
            return None
        return text, mtime

    def _write_disk_cache_atomic(self, path: Path, content: str, timestamp: float) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = path.with_name(f"{path.name}{_TEMP_SUFFIX}")
        temp_path.write_text(content, encoding=_UTF8_ENCODING)
        os.utime(temp_path, (timestamp, timestamp))
        os.replace(temp_path, path)

    def resolve(self, doc_id: str, tab_id: str | None = None) -> str | None:
        """Resolve remote Google Doc content using TTL cache and stale-while-offline fallback.

        Args:
            doc_id: Google Docs document identifier.
            tab_id: Optional document tab identifier.

        Returns:
            Synced or cached Markdown content, or ``None`` if unavailable.
        """
        path = self.cache_path_for(doc_id, tab_id)
        cached = self._read_disk_cache(path)

        if not self._enabled:
            return cached[0] if cached is not None else None

        now = self._clock()
        if cached is not None and self._ttl_seconds > 0:
            cached_text, mtime = cached
            if (now - mtime) <= self._ttl_seconds:
                return cached_text

        try:
            fresh = self._fetcher.fetch(doc_id, tab_id=tab_id)
        except RemoteDocFetchError as exc:
            logger.warning(
                "gdoc_sync_fetch_failed_fallback",
                doc_id=doc_id,
                tab_id=tab_id,
                has_stale_cache=cached is not None,
                error=str(exc),
            )
            return cached[0] if cached is not None else None

        try:
            self._write_disk_cache_atomic(path, fresh, now)
        except OSError as exc:
            logger.warning(
                "gdoc_sync_cache_write_failed",
                doc_id=doc_id,
                tab_id=tab_id,
                path=str(path),
                error=str(exc),
            )
        return fresh
