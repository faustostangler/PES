"""Hermetic unit tests for batch-scoped GeminiWebBrowserSession (ADR-084 / SPEC-084)."""

from __future__ import annotations

import builtins
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, call, patch

import pytest

from cresmo.application.pipeline.coordinator import CresmoPipeline
from cresmo.application.ports.llm_synthesis_port import LlmSynthesisPort
from cresmo.application.use_cases.run_synthesis import RunSynthesisUseCase
from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile import (
    GeminiWebProfileStatus,
    HostPlatform,
)
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_browser import (
    GeminiWebPromptRequest,
    execute_web_turn,
)
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session import (
    BROWSER_WORKER_THREAD_PREFIX,
    GeminiWebBrowserSession,
    GeminiWebSessionKey,
)
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (
    GeminiWebLlmSynthesisAdapter,
)


def _ready_status(profile_dir: Path) -> GeminiWebProfileStatus:
    return GeminiWebProfileStatus(
        user_data_dir=profile_dir,
        exists=True,
        is_locked=False,
        has_auth_cookies=True,
        platform=HostPlatform.LINUX,
    )


def _unauthenticated_status(profile_dir: Path) -> GeminiWebProfileStatus:
    return GeminiWebProfileStatus(
        user_data_dir=profile_dir,
        exists=False,
        is_locked=False,
        has_auth_cookies=False,
        platform=HostPlatform.LINUX,
    )


class TestHexagonalPurityAndValueObjectInvariants:
    """Verify AC-01 (zero lifecycle leak into ports/adapter/app) and session key VO."""

    def test_ports_adapter_and_application_expose_zero_browser_lifecycle_methods(self) -> None:
        for target in (
            LlmSynthesisPort,
            GeminiWebLlmSynthesisAdapter,
            CresmoPipeline,
            RunSynthesisUseCase,
        ):
            assert not hasattr(target, "close")
            assert not hasattr(target, "__enter__")
            assert not hasattr(target, "__exit__")
            assert not hasattr(target, "_session")

        standalone_adapter = GeminiWebLlmSynthesisAdapter()
        assert standalone_adapter._transport is execute_web_turn

    def test_session_key_normalizes_profile_path_and_runtime_options(self, tmp_path: Path) -> None:
        request = GeminiWebPromptRequest(
            prompt_text="Hello",
            user_data_dir=tmp_path / "subdir" / ".." / "profile",
            headless=True,
            browser_channel="chrome",
        )
        key = GeminiWebSessionKey.from_request(request)
        assert key == GeminiWebSessionKey(
            user_data_dir=(tmp_path / "profile").resolve(),
            headless=True,
            browser_channel="chrome",
        )


class TestLazyActivationAndMultiTurnReuse:
    """Verify AC-02, AC-03, AC-04, and AC-08 for GeminiWebBrowserSession."""

    def test_unused_session_never_imports_playwright_or_spawns_thread(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        real_import = builtins.__import__
        playwright_attempted = False

        def _spy_import(
            name: str,
            globals: Any = None,
            locals: Any = None,
            fromlist: Any = (),
            level: int = 0,
        ) -> Any:
            nonlocal playwright_attempted
            if name == "playwright" or name.startswith("playwright."):
                playwright_attempted = True
            return real_import(name, globals, locals, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", _spy_import)
        with GeminiWebBrowserSession() as session:
            assert session._executor is None
            assert session._playwright is None
            assert session._context is None
            assert session._active_key is None
            assert session._closed is False
        assert session._closed is True
        assert session._executor is None
        # Idempotent second close
        session.close()
        assert playwright_attempted is False

    def test_multi_turn_batch_opens_browser_once_and_skips_self_lock_pregate(
        self, tmp_path: Path
    ) -> None:
        profile_dir = tmp_path / "profile"
        profile_dir.mkdir()

        mock_context = MagicMock()
        mock_pw = MagicMock()
        mock_pw_starter = MagicMock()
        mock_pw_starter.start.return_value = mock_pw
        requests = [
            GeminiWebPromptRequest(
                prompt_text=f"Prompt {idx}",
                user_data_dir=profile_dir,
            )
            for idx in range(1, 4)
        ]

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ) as mock_inspect,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ) as mock_cleanup,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                return_value=mock_context,
            ) as mock_launch,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.run_browser_turn",
                side_effect=["Answer 1", "Answer 2", "Answer 3"],
            ) as mock_turn,
            patch("playwright.sync_api.sync_playwright", return_value=mock_pw_starter) as mock_spw,
        ):
            with GeminiWebBrowserSession() as session:
                outputs = [session.execute_turn(req) for req in requests]
                assert session._executor is not None
                with patch.object(
                    session._executor, "shutdown", wraps=session._executor.shutdown
                ) as mock_shutdown:
                    session.close()
                    mock_shutdown.assert_called_once_with(wait=True)
                assert session._executor is None

        assert outputs == ["Answer 1", "Answer 2", "Answer 3"]
        mock_spw.assert_called_once_with()
        mock_pw_starter.start.assert_called_once_with()
        mock_inspect.assert_called_once_with(profile_dir)
        mock_cleanup.assert_called_once_with(profile_dir)
        mock_launch.assert_called_once_with(mock_pw, requests[0])
        assert mock_turn.call_args_list == [call(mock_context, req) for req in requests]
        mock_context.close.assert_called_once_with()
        mock_pw.stop.assert_called_once_with()

    def test_all_playwright_calls_pin_to_single_named_worker_thread(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "profile"
        profile_dir.mkdir()
        observed_threads: list[tuple[str, int, str]] = []

        def _record(step: str) -> None:
            current = threading.current_thread()
            observed_threads.append((step, threading.get_ident(), current.name))

        mock_context = MagicMock()
        mock_context.close.side_effect = lambda: _record("context_close")
        mock_pw = MagicMock()
        mock_pw.stop.side_effect = lambda: _record("playwright_stop")

        mock_pw_starter = MagicMock()

        def _start_pw() -> Any:
            _record("playwright_start")
            return mock_pw

        mock_pw_starter.start.side_effect = _start_pw

        def _launch(_pw: Any, _req: GeminiWebPromptRequest) -> Any:
            _record("launch_context")
            return mock_context

        def _run_turn(_ctx: Any, req: GeminiWebPromptRequest) -> str:
            _record(f"turn:{req.prompt_text}")
            return f"ok:{req.prompt_text}"

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                side_effect=_launch,
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.run_browser_turn",
                side_effect=_run_turn,
            ),
            patch("playwright.sync_api.sync_playwright", return_value=mock_pw_starter),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.ThreadPoolExecutor",
                wraps=ThreadPoolExecutor,
            ) as mock_tpe,
        ):
            results: dict[str, str] = {}
            errors: list[BaseException] = []
            with GeminiWebBrowserSession() as session:

                def _caller(label: str) -> None:
                    try:
                        results[label] = session.execute_turn(
                            GeminiWebPromptRequest(prompt_text=label, user_data_dir=profile_dir)
                        )
                    except BaseException as exc:  # noqa: BLE001
                        errors.append(exc)

                t1 = threading.Thread(target=_caller, args=("A",))
                t2 = threading.Thread(target=_caller, args=("B",))
                t1.start()
                t2.start()
                t1.join()
                t2.join()

        assert errors == []
        assert results == {"A": "ok:A", "B": "ok:B"}
        assert len(observed_threads) == 6
        thread_ids = {tid for _, tid, _ in observed_threads}
        assert len(thread_ids) == 1
        assert all(name.startswith(BROWSER_WORKER_THREAD_PREFIX) for _, _, name in observed_threads)
        mock_tpe.assert_called_once_with(
            max_workers=1,
            thread_name_prefix=BROWSER_WORKER_THREAD_PREFIX,
        )


class TestSelfHealingPreGateAndTeardownResilience:
    """Verify AC-05 and SPEC-084 §5 boundary conditions."""

    def test_pregate_fails_before_playwright_import_when_unauthenticated(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        profile_dir = tmp_path / "missing_profile"
        real_import = builtins.__import__
        playwright_attempted = False

        def _spy_import(
            name: str,
            globals: Any = None,
            locals: Any = None,
            fromlist: Any = (),
            level: int = 0,
        ) -> Any:
            nonlocal playwright_attempted
            if name == "playwright" or name.startswith("playwright."):
                playwright_attempted = True
            return real_import(name, globals, locals, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", _spy_import)
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_unauthenticated_status(profile_dir),
            ),
            GeminiWebBrowserSession() as session,
        ):
            with pytest.raises(LLMInfrastructureError, match="cresmo login-web"):
                session.execute_turn(
                    GeminiWebPromptRequest(prompt_text="Hello", user_data_dir=profile_dir)
                )
        assert playwright_attempted is False

    def test_missing_playwright_raises_actionable_error(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        profile_dir = tmp_path / "ready_profile"
        real_import = builtins.__import__

        def _block_pw(
            name: str,
            globals: Any = None,
            locals: Any = None,
            fromlist: Any = (),
            level: int = 0,
        ) -> Any:
            if name == "playwright" or name.startswith("playwright."):
                raise ImportError("No module named 'playwright'")
            return real_import(name, globals, locals, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", _block_pw)
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            GeminiWebBrowserSession() as session,
        ):
            with pytest.raises(LLMInfrastructureError) as exc_info:
                session.execute_turn(
                    GeminiWebPromptRequest(prompt_text="Hello", user_data_dir=profile_dir)
                )
            assert str(exc_info.value) == (
                "GeminiWebLlmSynthesisAdapter requires the optional 'playwright' dependency. "
                "Install it with: uv sync --extra web"
            )

    def test_closed_browser_mid_batch_recovers_and_retries_once(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "profile"
        profile_dir.mkdir()
        ctx_first = MagicMock()
        ctx_second = MagicMock()
        pw_first = MagicMock()
        pw_second = MagicMock()
        pw_starter = MagicMock()
        pw_starter.start.side_effect = [pw_first, pw_second]

        req1 = GeminiWebPromptRequest(prompt_text="P1", user_data_dir=profile_dir)
        req2 = GeminiWebPromptRequest(prompt_text="P2", user_data_dir=profile_dir)
        req3 = GeminiWebPromptRequest(prompt_text="P3", user_data_dir=profile_dir)

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ) as mock_inspect,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ) as mock_cleanup,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                side_effect=[ctx_first, ctx_second],
            ) as mock_launch,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.run_browser_turn",
                side_effect=[
                    "Turn 1 ok",
                    RuntimeError("Target page, context or browser has been closed"),
                    "Turn 2 recovered",
                    "Turn 3 reused",
                ],
            ) as mock_turn,
            patch("playwright.sync_api.sync_playwright", return_value=pw_starter),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.logger.warning"
            ) as mock_warn,
        ):
            with GeminiWebBrowserSession() as session:
                assert session.execute_turn(req1) == "Turn 1 ok"
                assert session.execute_turn(req2) == "Turn 2 recovered"
                assert session.execute_turn(req3) == "Turn 3 reused"

        assert mock_inspect.call_count == 2
        assert mock_cleanup.call_count == 2
        assert mock_launch.call_count == 2
        assert mock_turn.call_args_list == [
            call(ctx_first, req1),
            call(ctx_first, req2),
            call(ctx_second, req2),
            call(ctx_second, req3),
        ]
        mock_warn.assert_called_once_with(
            "gemini_web_session_relaunch_after_crash",
            error="Target page, context or browser has been closed",
        )
        ctx_first.close.assert_called_once()
        pw_first.stop.assert_called_once()
        ctx_second.close.assert_called_once()
        pw_second.stop.assert_called_once()

    def test_auth_expiry_evicts_context_without_retrying(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "profile"
        profile_dir.mkdir()
        ctx = MagicMock()
        pw = MagicMock()
        pw_starter = MagicMock()
        pw_starter.start.return_value = pw

        auth_err = LLMInfrastructureError(
            "Google Account session expired or not detected in Gemini Web profile."
        )
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                return_value=ctx,
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.run_browser_turn",
                side_effect=auth_err,
            ) as mock_turn,
            patch("playwright.sync_api.sync_playwright", return_value=pw_starter),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.logger.warning"
            ) as mock_warn,
        ):
            with GeminiWebBrowserSession() as session:
                with pytest.raises(LLMInfrastructureError, match="session expired"):
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P1", user_data_dir=profile_dir)
                    )
                assert session._context is None
                assert session._playwright is None
                assert session._active_key is None

        mock_turn.assert_called_once()
        mock_warn.assert_not_called()
        ctx.close.assert_called_once()
        pw.stop.assert_called_once()

    def test_session_key_change_recycles_context_and_closed_session_rejects_turns(
        self, tmp_path: Path
    ) -> None:
        profile_a = tmp_path / "profile_a"
        profile_b = tmp_path / "profile_b"
        profile_a.mkdir()
        profile_b.mkdir()
        ctx_a = MagicMock()
        ctx_b = MagicMock()
        pw_a = MagicMock()
        pw_b = MagicMock()
        pw_starter = MagicMock()
        pw_starter.start.side_effect = [pw_a, pw_b]

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                side_effect=[_ready_status(profile_a), _ready_status(profile_b)],
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                side_effect=[ctx_a, ctx_b],
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.run_browser_turn",
                side_effect=["A ok", "B ok"],
            ),
            patch("playwright.sync_api.sync_playwright", return_value=pw_starter),
        ):
            session = GeminiWebBrowserSession()
            with session:
                assert (
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P1", user_data_dir=profile_a)
                    )
                    == "A ok"
                )
                assert (
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P2", user_data_dir=profile_b)
                    )
                    == "B ok"
                )

            with pytest.raises(
                LLMInfrastructureError, match=r"^GeminiWebBrowserSession is already closed\.$"
            ):
                session.execute_turn(
                    GeminiWebPromptRequest(prompt_text="P3", user_data_dir=profile_b)
                )

        ctx_a.close.assert_called_once()
        pw_a.stop.assert_called_once()
        ctx_b.close.assert_called_once()
        pw_b.stop.assert_called_once()

    def test_teardown_errors_are_logged_and_never_mask_caller_exception(
        self, tmp_path: Path
    ) -> None:
        profile_dir = tmp_path / "profile"
        profile_dir.mkdir()
        ctx = MagicMock()
        ctx.close.side_effect = RuntimeError("context close failure")
        pw = MagicMock()
        pw.stop.side_effect = RuntimeError("pw stop failure")
        pw_starter = MagicMock()
        pw_starter.start.return_value = pw

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                return_value=ctx,
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.run_browser_turn",
                return_value="ok",
            ),
            patch("playwright.sync_api.sync_playwright", return_value=pw_starter),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.logger.warning"
            ) as mock_warn,
            pytest.raises(ValueError, match="batch failure"),
        ):
            with GeminiWebBrowserSession() as session:
                assert (
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P1", user_data_dir=profile_dir)
                    )
                    == "ok"
                )
                raise ValueError("batch failure")

        assert mock_warn.call_args_list == [
            call("gemini_web_context_close_failed", error="context close failure"),
            call("gemini_web_playwright_stop_failed", error="pw stop failure"),
        ]
        ctx.close.assert_called_once()
        pw.stop.assert_called_once()

    def test_warm_non_closed_error_propagates_without_relaunch_or_eviction(
        self, tmp_path: Path
    ) -> None:
        profile_dir = tmp_path / "profile"
        profile_dir.mkdir()
        ctx = MagicMock()
        pw = MagicMock()
        pw_starter = MagicMock()
        pw_starter.start.return_value = pw

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                return_value=ctx,
            ) as mock_launch,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.run_browser_turn",
                side_effect=[
                    "Turn 1 ok",
                    RuntimeError("transient network hiccup"),
                    "Turn 3 ok",
                ],
            ) as mock_turn,
            patch("playwright.sync_api.sync_playwright", return_value=pw_starter),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.logger.warning"
            ) as mock_warn,
        ):
            with GeminiWebBrowserSession() as session:
                assert (
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P1", user_data_dir=profile_dir)
                    )
                    == "Turn 1 ok"
                )
                with pytest.raises(RuntimeError, match="transient network hiccup"):
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P2", user_data_dir=profile_dir)
                    )
                assert (
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P3", user_data_dir=profile_dir)
                    )
                    == "Turn 3 ok"
                )

        mock_launch.assert_called_once()
        assert mock_turn.call_count == 3
        mock_warn.assert_not_called()
        ctx.close.assert_called_once()
        pw.stop.assert_called_once()

    def test_cold_start_and_key_switch_closed_target_errors_do_not_retry(
        self, tmp_path: Path
    ) -> None:
        profile_a = tmp_path / "profile_a"
        profile_b = tmp_path / "profile_b"
        profile_a.mkdir()
        profile_b.mkdir()

        # Case 1: Cold start (no prior context) encountering closed target must not retry.
        ctx_cold = MagicMock()
        pw_cold = MagicMock()
        pw_starter_cold = MagicMock()
        pw_starter_cold.start.return_value = pw_cold

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_a),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                return_value=ctx_cold,
            ) as mock_launch_cold,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.run_browser_turn",
                side_effect=RuntimeError("Target closed"),
            ) as mock_turn_cold,
            patch("playwright.sync_api.sync_playwright", return_value=pw_starter_cold),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.logger.warning"
            ) as mock_warn_cold,
        ):
            with GeminiWebBrowserSession() as session:
                with pytest.raises(RuntimeError, match="Target closed"):
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P1", user_data_dir=profile_a)
                    )

        mock_launch_cold.assert_called_once()
        mock_turn_cold.assert_called_once()
        mock_warn_cold.assert_not_called()

        # Case 2: Session key switch (prior context exists for profile_a, switching to profile_b)
        # is a cold launch for profile_b and must not retry on closed target.
        ctx_a = MagicMock()
        ctx_b = MagicMock()
        pw_a = MagicMock()
        pw_b = MagicMock()
        pw_starter_switch = MagicMock()
        pw_starter_switch.start.side_effect = [pw_a, pw_b]

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                side_effect=[_ready_status(profile_a), _ready_status(profile_b)],
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                side_effect=[ctx_a, ctx_b],
            ) as mock_launch_switch,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.run_browser_turn",
                side_effect=["A ok", RuntimeError("browser disconnected")],
            ) as mock_turn_switch,
            patch("playwright.sync_api.sync_playwright", return_value=pw_starter_switch),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.logger.warning"
            ) as mock_warn_switch,
        ):
            with GeminiWebBrowserSession() as session:
                assert (
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P1", user_data_dir=profile_a)
                    )
                    == "A ok"
                )
                with pytest.raises(RuntimeError, match="browser disconnected"):
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P2", user_data_dir=profile_b)
                    )

        assert mock_launch_switch.call_count == 2
        assert mock_turn_switch.call_count == 2
        mock_warn_switch.assert_not_called()
        ctx_a.close.assert_called_once()
        pw_a.stop.assert_called_once()
        ctx_b.close.assert_called_once()
        pw_b.stop.assert_called_once()

    def test_launch_failure_stops_playwright_and_preserves_original_error_if_stop_fails(
        self, tmp_path: Path
    ) -> None:
        profile_dir = tmp_path / "profile"
        profile_dir.mkdir()

        # Case 1: launch fails, playwright.stop() succeeds cleanly
        pw_ok = MagicMock()
        pw_starter_ok = MagicMock()
        pw_starter_ok.start.return_value = pw_ok

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                side_effect=RuntimeError("launch boom"),
            ),
            patch("playwright.sync_api.sync_playwright", return_value=pw_starter_ok),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.logger.warning"
            ) as mock_warn_ok,
        ):
            with GeminiWebBrowserSession() as session:
                with pytest.raises(RuntimeError, match="launch boom"):
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P1", user_data_dir=profile_dir)
                    )
                assert session._context is None
                assert session._playwright is None
                assert session._active_key is None

        pw_ok.stop.assert_called_once_with()
        mock_warn_ok.assert_not_called()

        # Case 2: launch fails AND playwright.stop() also raises — original launch error propagates
        pw_fail = MagicMock()
        pw_fail.stop.side_effect = RuntimeError("stop boom")
        pw_starter_fail = MagicMock()
        pw_starter_fail.start.return_value = pw_fail

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.cleanup_stale_profile_locks",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.launch_persistent_context",
                side_effect=RuntimeError("launch boom"),
            ),
            patch("playwright.sync_api.sync_playwright", return_value=pw_starter_fail),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session.logger.warning"
            ) as mock_warn_fail,
        ):
            with GeminiWebBrowserSession() as session:
                with pytest.raises(RuntimeError, match="launch boom"):
                    session.execute_turn(
                        GeminiWebPromptRequest(prompt_text="P1", user_data_dir=profile_dir)
                    )

        pw_fail.stop.assert_called_once_with()
        mock_warn_fail.assert_called_once_with(
            "gemini_web_playwright_stop_failed",
            error="stop boom",
        )
