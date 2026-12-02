"""Batch-scoped persistent Playwright browser session for Gemini Web (ADR-084).

Owns a lazy, single-thread-pinned Playwright runtime managed exclusively by
Composition Root RAII context managers (`bootstrap/composition.py`) without
leaking lifecycle methods into `LlmSynthesisPort` or Application use cases.
"""

from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Any, Final, Self

import structlog

from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile import (
    cleanup_stale_profile_locks,
    inspect_gemini_web_profile,
)
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_browser import (
    GeminiWebPromptRequest,
    launch_persistent_context,
    run_browser_turn,
)

__all__ = [
    "BROWSER_WORKER_THREAD_PREFIX",
    "GeminiWebBrowserSession",
    "GeminiWebSessionKey",
]

logger = structlog.get_logger(__name__)

BROWSER_WORKER_THREAD_PREFIX: Final[str] = "CresmoGeminiWebBrowser"
_BROWSER_WORKER_MAX_WORKERS: Final[int] = 1
_CLOSED_TARGET_ERROR_MARKERS: Final[tuple[str, ...]] = (
    "has been closed",
    "target closed",
    "browser disconnected",
    "browser has closed",
)
_AUTH_EXPIRED_ERROR_MARKERS: Final[tuple[str, ...]] = (
    "session expired",
    "not detected",
)


def _is_closed_target_error(exc: BaseException) -> bool:
    """Return True when an exception indicates a closed Playwright page, context, or browser."""
    normalized = str(exc).lower()
    return any(marker in normalized for marker in _CLOSED_TARGET_ERROR_MARKERS)


def _is_auth_expired_error(exc: BaseException) -> bool:
    """Return True when LLMInfrastructureError indicates an expired or missing Google login."""
    normalized = str(exc).lower()
    return any(marker in normalized for marker in _AUTH_EXPIRED_ERROR_MARKERS)


@dataclass(frozen=True, slots=True)
class GeminiWebSessionKey:
    """Immutable cache key identifying one persistent Chromium browser context."""

    user_data_dir: Path
    headless: bool
    browser_channel: str | None

    @classmethod
    def from_request(cls, request: GeminiWebPromptRequest) -> Self:
        """Build normalized session key from a GeminiWebPromptRequest."""
        return cls(
            user_data_dir=request.user_data_dir.expanduser().resolve(),
            headless=request.headless,
            browser_channel=request.browser_channel,
        )


class GeminiWebBrowserSession:
    """Lazy, single-thread-pinned, batch-scoped persistent Playwright session (ADR-084)."""

    def __init__(self) -> None:
        self._state_lock = threading.Lock()
        self._executor: ThreadPoolExecutor | None = None
        self._playwright: Any = None
        self._context: Any = None
        self._active_key: GeminiWebSessionKey | None = None
        self._closed: bool = False

    def __enter__(self) -> Self:
        """Enter batch resource scope without eagerly starting Chromium."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Deterministically close persistent Chromium context and worker thread."""
        self.close()

    def execute_turn(self, request: GeminiWebPromptRequest) -> str:
        """Execute one Gemini Web turn on the pinned browser thread, reusing live context."""
        with self._state_lock:
            if self._closed:
                raise LLMInfrastructureError("GeminiWebBrowserSession is already closed.")
            if self._executor is None:
                self._executor = ThreadPoolExecutor(
                    max_workers=_BROWSER_WORKER_MAX_WORKERS,
                    thread_name_prefix=BROWSER_WORKER_THREAD_PREFIX,
                )
            executor = self._executor

        return executor.submit(self._execute_turn_on_worker, request).result()

    def close(self) -> None:
        """Idempotently close browser context, stop Playwright, and shut down worker thread."""
        with self._state_lock:
            if self._closed:
                return
            self._closed = True
            executor = self._executor
            self._executor = None

        if executor is None:
            return

        try:
            executor.submit(self._teardown_browser_on_worker).result()
        finally:
            executor.shutdown(wait=True)

    def _execute_turn_on_worker(self, request: GeminiWebPromptRequest) -> str:
        """Run one turn on the pinned worker thread with crash relaunch and auth eviction."""
        session_key = GeminiWebSessionKey.from_request(request)
        was_warm = self._context is not None and self._active_key == session_key
        self._ensure_context_on_worker(request, session_key)

        try:
            return run_browser_turn(self._context, request)
        except LLMInfrastructureError as exc:
            if _is_auth_expired_error(exc):
                self._teardown_browser_on_worker()
            raise
        except Exception as exc:
            if was_warm and _is_closed_target_error(exc):
                logger.warning("gemini_web_session_relaunch_after_crash", error=str(exc))
                self._teardown_browser_on_worker()
                self._ensure_context_on_worker(request, session_key)
                return run_browser_turn(self._context, request)
            raise

    def _ensure_context_on_worker(
        self,
        request: GeminiWebPromptRequest,
        session_key: GeminiWebSessionKey,
    ) -> None:
        """Reuse matching open BrowserContext or pre-gate and launch a fresh persistent context."""
        if self._context is not None and self._active_key == session_key:
            return
        if self._context is not None:
            self._teardown_browser_on_worker()

        status = inspect_gemini_web_profile(request.user_data_dir)
        reason = status.diagnostic_reason()
        if reason is not None:
            raise LLMInfrastructureError(reason)

        try:
            from playwright.sync_api import (
                sync_playwright,
            )
        except ImportError as exc:
            raise LLMInfrastructureError(
                "GeminiWebLlmSynthesisAdapter requires the optional 'playwright' dependency. "
                "Install it with: uv sync --extra web"
            ) from exc

        cleanup_stale_profile_locks(request.user_data_dir)

        playwright_runtime = sync_playwright().start()
        try:
            context = launch_persistent_context(playwright_runtime, request)
        except Exception:
            try:
                playwright_runtime.stop()
            except Exception as stop_exc:  # noqa: BLE001 - Preserve original launch error
                logger.warning("gemini_web_playwright_stop_failed", error=str(stop_exc))
            raise

        self._playwright = playwright_runtime
        self._context = context
        self._active_key = session_key

    def _teardown_browser_on_worker(self) -> None:
        """Deterministically close active BrowserContext and Playwright runtime on worker thread."""
        context = self._context
        playwright_runtime = self._playwright
        self._context = None
        self._playwright = None
        self._active_key = None

        if context is not None:
            try:
                context.close()
            except Exception as exc:  # noqa: BLE001 - Teardown must never mask caller outcomes
                logger.warning("gemini_web_context_close_failed", error=str(exc))

        if playwright_runtime is not None:
            try:
                playwright_runtime.stop()
            except Exception as exc:  # noqa: BLE001 - Teardown must never mask caller outcomes
                logger.warning("gemini_web_playwright_stop_failed", error=str(exc))
