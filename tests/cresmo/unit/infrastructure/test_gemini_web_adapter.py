"""Hermetic unit tests for stateless GeminiWebLlmSynthesisAdapter (ADR-082 / SPEC-082)."""

from __future__ import annotations

import builtins
import contextlib
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, call, patch

import pytest

import cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis as gemini_web_mod
from cresmo.application.ports import SpanKind, resolve_llm_generation_span_name
from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.domain.value_objects import ChatMessage, ChatPrompt, MessageRole
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile import (
    GeminiWebProfileStatus,
    HostPlatform,
)
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (
    GeminiWebLlmSynthesisAdapter,
    GeminiWebPromptRequest,
    _click_copy_button,
    _delete_current_thread,
    _execute_web_turn,
    _extract_ephemeral_thread_path,
    _extract_raw_response,
    _find_copy_button,
    _is_generating,
    _is_logged_in,
    _launch_persistent_context,
    _list_response_turns,
    _prepare_clipboard_sentinel,
    _read_turn_prose_text,
    _resolve_thread_actions_button,
    _run_browser_turn,
    _submit_prompt,
    _wait_for_stable_response,
    format_chat_prompt_for_web,
)
from tests.doubles.telemetry_fake import InMemoryTelemetryPort


def _ready_status(profile_dir: Path) -> GeminiWebProfileStatus:
    return GeminiWebProfileStatus(
        user_data_dir=profile_dir,
        exists=True,
        is_locked=False,
        has_auth_cookies=True,
        platform=HostPlatform.LINUX,
    )


def _create_authenticated_profile(profile_dir: Path) -> None:
    db_path = profile_dir / "Default" / "Cookies"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        conn.execute("CREATE TABLE cookies (host_key TEXT, name TEXT)")
        conn.execute(
            "INSERT INTO cookies (host_key, name) VALUES ('.google.com', '__Secure-1PSID')"
        )
        conn.commit()


class TestZeroShimContractAndPromptFormatting:
    """Verify complete removal of stateful session API and VO invariants (AC-01)."""

    def test_stateful_session_symbols_and_methods_removed(self) -> None:
        assert not hasattr(gemini_web_mod, "GeminiWebSessionProtocol")
        assert not hasattr(gemini_web_mod, "_PlaywrightGeminiWebSession")

        adapter = GeminiWebLlmSynthesisAdapter()
        assert adapter.headless is False
        assert adapter.keep_thread is False
        assert not hasattr(adapter, "close")
        assert not hasattr(adapter, "__enter__")
        assert not hasattr(adapter, "__exit__")
        assert not hasattr(adapter, "_get_or_create_session")
        assert not hasattr(adapter, "_session")

        with pytest.raises(TypeError):
            GeminiWebLlmSynthesisAdapter(session=MagicMock())  # type: ignore[call-arg]
        with pytest.raises(TypeError):
            GeminiWebLlmSynthesisAdapter(session_factory=MagicMock())  # type: ignore[call-arg]

    def test_gemini_web_prompt_request_invariants(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError) as exc_prompt:
            GeminiWebPromptRequest(prompt_text="   ", user_data_dir=tmp_path)
        assert str(exc_prompt.value) == "GeminiWebPromptRequest.prompt_text must be non-empty."

        with pytest.raises(ValueError) as exc_url:
            GeminiWebPromptRequest(prompt_text="hello", url="  ", user_data_dir=tmp_path)
        assert str(exc_url.value) == "GeminiWebPromptRequest.url must be non-empty."

        with pytest.raises(ValueError, match="timeout_seconds"):
            GeminiWebPromptRequest(prompt_text="hello", timeout_seconds=0.5, user_data_dir=tmp_path)

        boundary_req = GeminiWebPromptRequest(
            prompt_text="hello", timeout_seconds=1.0, user_data_dir=tmp_path
        )
        assert boundary_req.timeout_seconds == 1.0

    def test_format_chat_prompt_for_web_single_and_multi_turn(self) -> None:
        single = ChatPrompt.single_turn(user_prompt="Clean this text.")
        assert format_chat_prompt_for_web(single) == "Clean this text."

        multi = ChatPrompt(
            system_prompt="System rules.",
            messages=(
                ChatMessage(role=MessageRole.USER, content="Example input"),
                ChatMessage(role=MessageRole.ASSISTANT, content="Example output"),
                ChatMessage(role=MessageRole.USER, content="Real input"),
            ),
        )
        formatted = format_chat_prompt_for_web(multi)
        assert formatted == (
            "System rules.\n\nUSER: Example input\n\nASSISTANT: Example output\n\nUSER: Real input"
        )


class TestStatelessAdapterOrchestration:
    """Verify adapter delegation, thread-safe serialization, error wrapping, and telemetry (AC-08)."""

    def test_adapter_executes_transport_and_records_telemetry(self, tmp_path: Path) -> None:
        captured_requests: list[GeminiWebPromptRequest] = []

        def _transport(req: GeminiWebPromptRequest) -> str:
            captured_requests.append(req)
            return "  Clean web markdown  "

        telemetry = InMemoryTelemetryPort()
        adapter = GeminiWebLlmSynthesisAdapter(
            url="https://gemini.google.com/gem/abc",
            user_data_dir=tmp_path,
            headless=True,
            timeout_seconds=45.0,
            keep_thread=True,
            browser_channel="msedge",
            telemetry_port=telemetry,
            transport=_transport,
        )

        prompt = ChatPrompt.single_turn(user_prompt="Hello web", system_prompt="Be concise.")
        with patch(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.resolve_llm_generation_span_name",
            wraps=resolve_llm_generation_span_name,
        ) as mock_span_name:
            output = adapter.synthesize(
                prompt,
                temperature=0.7,
                trace_id="trace-web-1",
                session_id="sess-web-1",
                user_id="user-web-1",
            )
        mock_span_name.assert_called_once_with(fallback=False)

        assert output == "Clean web markdown"
        assert len(captured_requests) == 1
        req = captured_requests[0]
        assert "Be concise." in req.prompt_text
        assert "Hello web" in req.prompt_text
        assert req.url == "https://gemini.google.com/gem/abc"
        assert req.user_data_dir == tmp_path
        assert req.headless is True
        assert req.timeout_seconds == 45.0
        assert req.keep_thread is True
        assert req.browser_channel == "msedge"

        assert len(telemetry.spans) == 1
        span = telemetry.spans[0]
        assert span.name == resolve_llm_generation_span_name(fallback=False)
        assert span.kind is SpanKind.GENERATION
        assert span.inputs == [prompt.to_dict_list()]
        assert span.attributes["gen_ai.system"] == "gemini_web"
        assert span.attributes["gen_ai.request.model"] == "gemini-web"
        assert span.attributes["gen_ai.usage.input_tokens"] == 2
        assert span.attributes["gen_ai.usage.output_tokens"] == 3
        assert span.attributes["langfuse.session.id"] == "sess-web-1"
        assert span.attributes["langfuse.user.id"] == "user-web-1"
        assert span.attributes["cresmo.trace_id"] == "trace-web-1"
        assert span.outputs == ["Clean web markdown"]

    def test_adapter_wraps_non_infra_exception_and_passes_through_infra_error(
        self, tmp_path: Path
    ) -> None:
        root_cause = TimeoutError("Gemini Web response timed out")
        failing_adapter = GeminiWebLlmSynthesisAdapter(
            user_data_dir=tmp_path,
            transport=lambda _req: (_ for _ in ()).throw(root_cause),
        )
        with (
            patch.object(gemini_web_mod.logger, "warning") as mock_warn_exec,
            pytest.raises(LLMInfrastructureError, match="Gemini Web") as exc_info,
        ):
            failing_adapter.synthesize(ChatPrompt.single_turn(user_prompt="Hello"))
        assert exc_info.value.__cause__ is root_cause
        mock_warn_exec.assert_called_once_with("Gemini Web execution failed: %s", root_cause)

        infra_err = LLMInfrastructureError("Profile locked")
        passthrough_adapter = GeminiWebLlmSynthesisAdapter(
            user_data_dir=tmp_path,
            transport=lambda _req: (_ for _ in ()).throw(infra_err),
        )
        with (
            patch.object(gemini_web_mod.logger, "warning") as mock_warn_infra,
            pytest.raises(LLMInfrastructureError, match="Profile locked") as exc_info_2,
        ):
            passthrough_adapter.synthesize(ChatPrompt.single_turn(user_prompt="Hello"))
        assert exc_info_2.value is infra_err
        mock_warn_infra.assert_called_once_with("Gemini Web synthesis failed: %s", infra_err)

    def test_adapter_serializes_concurrent_synthesize_calls(self, tmp_path: Path) -> None:
        active = 0
        max_active = 0
        counter_lock = threading.Lock()

        def _slow_transport(_req: GeminiWebPromptRequest) -> str:
            nonlocal active, max_active
            with counter_lock:
                active += 1
                max_active = max(max_active, active)
            time.sleep(0.05)
            with counter_lock:
                active -= 1
            return "ok"

        adapter = GeminiWebLlmSynthesisAdapter(user_data_dir=tmp_path, transport=_slow_transport)
        prompt = ChatPrompt.single_turn(user_prompt="Concurrent test")

        errors: list[BaseException] = []

        def _worker() -> None:
            try:
                assert adapter.synthesize(prompt) == "ok"
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        t1 = threading.Thread(target=_worker)
        t2 = threading.Thread(target=_worker)
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        assert errors == []
        assert max_active == 1


class TestScopedPlaywrightTurnExecution:
    """Verify <5ms profile pre-gate and scoped Playwright cleanup (AC-06, AC-07)."""

    def test_pregate_fails_before_importing_playwright_when_unauthenticated(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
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
        adapter = GeminiWebLlmSynthesisAdapter(user_data_dir=tmp_path / "empty_profile")

        with pytest.raises(LLMInfrastructureError, match="cresmo login-web"):
            adapter.synthesize(ChatPrompt.single_turn(user_prompt="Hello"))
        assert playwright_attempted is False

    def test_missing_playwright_raises_actionable_error_when_profile_ready(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        profile_dir = tmp_path / "ready_profile"
        _create_authenticated_profile(profile_dir)
        real_import = builtins.__import__

        def _blocked_playwright_import(
            name: str,
            globals: Any = None,
            locals: Any = None,
            fromlist: Any = (),
            level: int = 0,
        ) -> Any:
            if name == "playwright" or name.startswith("playwright."):
                raise ImportError("No module named 'playwright'")
            return real_import(name, globals, locals, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", _blocked_playwright_import)
        adapter = GeminiWebLlmSynthesisAdapter(user_data_dir=profile_dir)

        with pytest.raises(LLMInfrastructureError) as exc_missing_pw:
            adapter.synthesize(ChatPrompt.single_turn(user_prompt="Hello"))
        assert str(exc_missing_pw.value) == (
            "GeminiWebLlmSynthesisAdapter requires the optional 'playwright' dependency. "
            "Install it with: uv sync --extra web"
        )

    def test_execute_web_turn_closes_context_in_finally_on_success_and_error(
        self, tmp_path: Path
    ) -> None:
        profile_dir = tmp_path / "ready_profile"
        profile_dir.mkdir(parents=True)

        mock_page = MagicMock()
        mock_page.url = "https://gemini.google.com/app"
        mock_page.locator.return_value.first.is_visible.return_value = False

        mock_context = MagicMock()
        mock_context.pages = [mock_page]

        mock_pw = MagicMock()
        mock_pw.chromium.launch_persistent_context.return_value = mock_context
        mock_pw_cm = MagicMock()
        mock_pw_cm.__enter__.return_value = mock_pw
        mock_pw_cm.__exit__.return_value = False

        req = GeminiWebPromptRequest(
            prompt_text="Summarize this",
            user_data_dir=profile_dir,
            keep_thread=False,
        )

        # 1. Happy path closes context and runs cleanup
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.cleanup_stale_profile_locks"
            ) as mock_cleanup,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._run_browser_turn",
                return_value="Generated answer",
            ) as mock_turn,
            patch("playwright.sync_api.sync_playwright", return_value=mock_pw_cm),
        ):
            assert _execute_web_turn(req) == "Generated answer"
            mock_cleanup.assert_called_once_with(profile_dir)
            mock_turn.assert_called_once_with(mock_context, req)
            mock_context.close.assert_called_once()

        # 2. Failure inside _run_browser_turn still closes context in finally
        mock_context.close.reset_mock()
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.cleanup_stale_profile_locks"
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._run_browser_turn",
                side_effect=LLMInfrastructureError("Session expired"),
            ),
            patch("playwright.sync_api.sync_playwright", return_value=mock_pw_cm),
        ):
            with pytest.raises(LLMInfrastructureError, match="Session expired"):
                _execute_web_turn(req)
            mock_context.close.assert_called_once()

    def test_execute_web_turn_falls_back_from_channel_to_bundled_chromium(
        self, tmp_path: Path
    ) -> None:
        profile_dir = tmp_path / "ready_profile"
        profile_dir.mkdir(parents=True)
        mock_context = MagicMock()
        mock_context.pages = [MagicMock()]

        channel_err = RuntimeError("Chrome channel missing")
        mock_pw = MagicMock()
        mock_pw.chromium.launch_persistent_context.side_effect = [
            channel_err,
            mock_context,
        ]
        mock_pw_cm = MagicMock()
        mock_pw_cm.__enter__.return_value = mock_pw
        mock_pw_cm.__exit__.return_value = False

        req = GeminiWebPromptRequest(
            prompt_text="Hello",
            user_data_dir=profile_dir,
            browser_channel="chrome",
        )
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.inspect_gemini_web_profile",
                return_value=_ready_status(profile_dir),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.cleanup_stale_profile_locks"
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._run_browser_turn",
                return_value="ok",
            ),
            patch("playwright.sync_api.sync_playwright", return_value=mock_pw_cm),
            patch.object(gemini_web_mod.logger, "warning") as mock_warn,
        ):
            assert _execute_web_turn(req) == "ok"
            assert mock_pw.chromium.launch_persistent_context.call_count == 2
            first_kwargs = mock_pw.chromium.launch_persistent_context.call_args_list[0].kwargs
            second_kwargs = mock_pw.chromium.launch_persistent_context.call_args_list[1].kwargs
            assert first_kwargs["channel"] == "chrome"
            assert "channel" not in second_kwargs
            for kwargs in (first_kwargs, second_kwargs):
                assert kwargs["user_data_dir"] == str(profile_dir.resolve())
                assert kwargs["headless"] is False
                assert kwargs["slow_mo"] == 100
                assert "Chrome/" in kwargs["user_agent"]
                assert kwargs["args"] == ["--disable-blink-features=AutomationControlled"]
                assert kwargs["ignore_default_args"] == ["--enable-automation"]
            mock_warn.assert_called_once_with(
                "Playwright channel '%s' failed (%s). Falling back to bundled Chromium.",
                "chrome",
                channel_err,
            )
            mock_context.close.assert_called_once()


class TestPlaywrightDomAndBrowserTurnHelpers:
    """Hermetic unit tests for Playwright DOM navigation, submission, extraction, and cleanup."""

    def test_launch_persistent_context_without_channel(self, tmp_path: Path) -> None:
        mock_pw = MagicMock()
        req = GeminiWebPromptRequest(
            prompt_text="Hello",
            user_data_dir=tmp_path / "profile",
            headless=True,
            browser_channel=None,
        )
        with patch(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.detect_host_platform",
            return_value=HostPlatform.MACOS,
        ):
            ctx = _launch_persistent_context(mock_pw, req)
        assert ctx is mock_pw.chromium.launch_persistent_context.return_value
        mock_pw.chromium.launch_persistent_context.assert_called_once()
        kwargs = mock_pw.chromium.launch_persistent_context.call_args.kwargs
        assert "channel" not in kwargs
        assert kwargs["headless"] is True
        assert kwargs["user_data_dir"] == str((tmp_path / "profile").resolve())
        assert "Macintosh" in kwargs["user_agent"]

        mock_pw.chromium.launch_persistent_context.reset_mock()
        with patch(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.detect_host_platform",
            return_value="unknown",
        ):
            _launch_persistent_context(mock_pw, req)
        fallback_ua = mock_pw.chromium.launch_persistent_context.call_args.kwargs["user_agent"]
        assert "X11; Linux x86_64" in fallback_ua

    def test_is_logged_in_url_and_sign_in_selector_checks(self) -> None:
        accounts_page = MagicMock()
        accounts_page.url = "https://accounts.google.com/v3/signin"
        accounts_page.locator.return_value.first.is_visible.return_value = False
        assert _is_logged_in(accounts_page) is False
        accounts_page.locator.assert_not_called()

        signin_locator = MagicMock()
        signin_locator.first.is_visible.return_value = True
        signin_page = MagicMock()
        signin_page.url = "https://gemini.google.com/app"
        signin_page.locator.return_value = signin_locator
        assert _is_logged_in(signin_page) is False
        signin_page.locator.assert_called_once_with("a[href*='ServiceLogin']")
        signin_locator.first.is_visible.assert_called_once_with(timeout=500)

        # Timeout on first selector continues to check subsequent selectors cleanly
        flaky_first = MagicMock()
        flaky_first.first.is_visible.side_effect = TimeoutError("not attached")
        ok_next = MagicMock()
        ok_next.first.is_visible.return_value = False
        ok_page = MagicMock()
        ok_page.url = "https://gemini.google.com/app"
        ok_page.locator.side_effect = [flaky_first, ok_next, ok_next, ok_next, ok_next]
        assert _is_logged_in(ok_page) is True
        assert all(c.args[0] is not None for c in ok_page.locator.call_args_list)

        # Exception on 1st selector continues to 2nd visible sign-in selector -> False
        visible_second = MagicMock()
        visible_second.first.is_visible.return_value = True
        continue_page = MagicMock()
        continue_page.url = "https://gemini.google.com/app"
        continue_page.locator.side_effect = [flaky_first, visible_second]
        assert _is_logged_in(continue_page) is False

    def test_extract_ephemeral_thread_path_guards_roots_and_notebooks(self) -> None:
        assert (
            _extract_ephemeral_thread_path("https://gemini.google.com/app/d1c10a1c172d9e7d")
            == "/app/d1c10a1c172d9e7d"
        )
        assert (
            _extract_ephemeral_thread_path("https://gemini.google.com/gem/abc123/thread999?hl=pt")
            == "/gem/abc123/thread999"
        )
        assert _extract_ephemeral_thread_path("https://gemini.google.com/") is None
        assert _extract_ephemeral_thread_path("https://gemini.google.com/app") is None
        assert _extract_ephemeral_thread_path("https://gemini.google.com/app/") is None
        assert _extract_ephemeral_thread_path("https://gemini.google.com/gem/abc123") is None
        assert _extract_ephemeral_thread_path("https://gemini.google.com/gem/abc123/") is None
        assert (
            _extract_ephemeral_thread_path(
                "https://gemini.google.com/notebook/40388fa4-764e-49b7-9452-5439947f89c4"
            )
            is None
        )
        assert _extract_ephemeral_thread_path("") is None

    def test_list_response_turns_and_read_turn_prose_exclude_thoughts(self) -> None:
        # 1. Prefers model-response containers over fallback message-content
        turn_node = MagicMock()
        model_resp_loc = MagicMock()
        model_resp_loc.all.return_value = [turn_node]
        page = MagicMock()
        page.locator.return_value = model_resp_loc
        assert _list_response_turns(page) == [turn_node]
        assert page.locator.call_args.args[0] == "model-response"

        # 2. Falls back to message-content when no model-response exists
        empty_resp_loc = MagicMock()
        empty_resp_loc.all.return_value = []
        fallback_node = MagicMock()
        fallback_loc = MagicMock()
        fallback_loc.all.return_value = [fallback_node]
        fallback_page = MagicMock()
        fallback_page.locator.side_effect = [empty_resp_loc, fallback_loc]
        assert _list_response_turns(fallback_page) == [fallback_node]
        assert "message-content" in fallback_page.locator.call_args_list[1].args[0]

        # 3. _read_turn_prose_text reads nested message-content, ignoring sibling model-thoughts
        nested_prose = MagicMock()
        nested_prose.inner_text.return_value = "  Clean prose answer  "
        nested_loc = MagicMock()
        nested_loc.all.return_value = [nested_prose]
        turn = MagicMock()
        turn.locator.return_value = nested_loc
        turn.inner_text.return_value = "Thoughts\nClean prose answer\nCopy"
        assert _read_turn_prose_text(turn) == "Clean prose answer"
        assert "message-content" in turn.locator.call_args.args[0]

        # 4. Falls back to turn.inner_text() when nested message-content is absent or raises
        turn_no_nested = MagicMock()
        turn_no_nested.locator.return_value.all.return_value = []
        turn_no_nested.inner_text.return_value = "  Direct prose  "
        assert _read_turn_prose_text(turn_no_nested) == "Direct prose"

        turn_err = MagicMock()
        turn_err.locator.side_effect = RuntimeError("detached")
        turn_err.inner_text.return_value = "  Fallback prose  "
        assert _read_turn_prose_text(turn_err) == "Fallback prose"

    def test_is_generating_detects_stop_buttons(self) -> None:
        stop_loc = MagicMock()
        stop_loc.first.is_visible.return_value = True
        gen_page = MagicMock()
        gen_page.locator.return_value = stop_loc
        assert _is_generating(gen_page) is True
        gen_page.locator.assert_called_once_with("button[aria-label*='Stop']")
        stop_loc.first.is_visible.assert_called_once_with(timeout=200)

        flaky_stop = MagicMock()
        flaky_stop.first.is_visible.side_effect = TimeoutError("detached")
        second_stop = MagicMock()
        second_stop.first.is_visible.return_value = True
        fallback_page = MagicMock()
        fallback_page.locator.side_effect = [flaky_stop, second_stop]
        assert _is_generating(fallback_page) is True
        assert [c.args[0] for c in fallback_page.locator.call_args_list] == [
            "button[aria-label*='Stop']",
            "button[aria-label*='Parar']",
        ]

        idle_loc = MagicMock()
        idle_loc.first.is_visible.return_value = False
        idle_page = MagicMock()
        idle_page.locator.return_value = idle_loc
        assert _is_generating(idle_page) is False

    def test_submit_prompt_button_click_enter_backoff_baseline_turns_and_timeout(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # 1. Textarea with visible enabled send button
        send_btn = MagicMock()
        send_btn.is_visible.return_value = True
        send_btn.is_enabled.return_value = True

        resp_loc = MagicMock()
        resp_loc.all.return_value = []
        new_turn_loc = MagicMock()

        btn_page = MagicMock()
        send_btn_loc = MagicMock()
        send_btn_loc.first = send_btn

        def _btn_locator(selector: str) -> Any:
            if selector == "model-response" or "message-content" in selector:
                return resp_loc
            return send_btn_loc

        btn_page.locator.side_effect = _btn_locator
        btn_page.locator.return_value = send_btn_loc
        resp_loc.nth.return_value = new_turn_loc

        prompt_el = MagicMock()
        prompt_el.evaluate.return_value = "textarea"
        prompt_el.input_value.return_value = "  My prompt  "

        _submit_prompt(btn_page, prompt_el, timeout_seconds=10.0)
        prompt_el.evaluate.assert_called_once_with("el => el.tagName.toLowerCase()")
        prompt_el.input_value.assert_called_once()
        send_btn.click.assert_called_once()
        resp_loc.nth.assert_called_with(0)
        new_turn_loc.wait_for.assert_called_once_with(state="visible", timeout=1000)

        # 1b. Existing conversation (baseline_turn_count=1) STILL submits and waits for nth(1)
        prior_turn = MagicMock()
        prior_turn.inner_text.return_value = "Previous reply"
        existing_turn_loc = MagicMock()
        existing_turn_loc.all.return_value = [prior_turn]
        second_turn_loc = MagicMock()
        existing_turn_loc.nth.return_value = second_turn_loc

        existing_send_btn = MagicMock()
        existing_send_btn.is_visible.return_value = True
        existing_send_btn.is_enabled.return_value = True
        existing_page = MagicMock()
        existing_page.locator.side_effect = lambda sel: (
            existing_turn_loc
            if sel == "model-response" or "message-content" in sel
            else MagicMock(first=existing_send_btn)
        )
        existing_prompt = MagicMock()
        existing_prompt.evaluate.return_value = "div"
        existing_prompt.inner_text.return_value = "Follow-up prompt"

        _submit_prompt(existing_page, existing_prompt, timeout_seconds=10.0, baseline_turn_count=1)
        existing_send_btn.click.assert_called_once()
        existing_turn_loc.nth.assert_called_with(1)
        second_turn_loc.wait_for.assert_called_once_with(state="visible", timeout=1000)

        # 1c. Disabled first send button skips to enabled second selector
        disabled_btn = MagicMock()
        disabled_btn.first.is_visible.return_value = True
        disabled_btn.first.is_enabled.return_value = False
        enabled_btn = MagicMock()
        enabled_btn.first.is_visible.return_value = True
        enabled_btn.first.is_enabled.return_value = True
        skip_resp = MagicMock()
        skip_resp.all.return_value = []
        skip_page = MagicMock()
        skip_page.locator.side_effect = [
            skip_resp,
            skip_resp,
            disabled_btn,
            enabled_btn,
            skip_resp,
        ]
        input_el = MagicMock()
        input_el.evaluate.return_value = "input"
        input_el.input_value.return_value = "Hi"
        _submit_prompt(skip_page, input_el, timeout_seconds=10.0)
        input_el.input_value.assert_called_once()
        input_el.inner_text.assert_not_called()
        disabled_btn.first.click.assert_not_called()
        enabled_btn.first.click.assert_called_once()

        # 2. Contenteditable div without send button falls back to Enter and doubles retry timeout
        hidden_btn = MagicMock()
        hidden_btn.first.is_visible.return_value = False
        retry_resp = MagicMock()
        retry_resp.all.return_value = []
        retry_nth = MagicMock()
        retry_nth.wait_for.side_effect = [TimeoutError("slow"), None]
        retry_resp.nth.return_value = retry_nth

        enter_page = MagicMock()
        enter_page.locator.side_effect = lambda sel: (
            retry_resp if sel == "model-response" or "message-content" in sel else hidden_btn
        )
        div_el = MagicMock()
        div_el.evaluate.return_value = "div"
        div_el.inner_text.return_value = "Hello Gemini"

        _submit_prompt(enter_page, div_el, timeout_seconds=10.0)
        div_el.inner_text.assert_called()
        assert div_el.focus.call_count == 2
        assert enter_page.keyboard.press.call_count == 2
        enter_page.keyboard.press.assert_called_with("Enter")
        assert [c.kwargs["timeout"] for c in retry_nth.wait_for.call_args_list] == [
            1000,
            2000,
        ]

        # 3. Empty prompt or new turn already arrived breaks without clicking/pressing Enter
        empty_resp = MagicMock()
        empty_resp.all.return_value = []
        empty_send_loc = MagicMock()
        empty_page = MagicMock()
        empty_page.locator.side_effect = lambda sel: (
            empty_resp if sel == "model-response" or "message-content" in sel else empty_send_loc
        )
        empty_el = MagicMock()
        empty_el.evaluate.return_value = "div"
        empty_el.inner_text.return_value = "   "
        _submit_prompt(empty_page, empty_el, timeout_seconds=10.0)
        empty_send_loc.first.is_visible.assert_not_called()
        empty_send_loc.first.click.assert_not_called()
        empty_page.keyboard.press.assert_not_called()
        empty_resp.nth.assert_not_called()

        arrived_turn = MagicMock()
        arrived_turn.inner_text.return_value = "Arrived reply"
        arrived_loc = MagicMock()
        arrived_loc.all.return_value = [arrived_turn]
        already_send_loc = MagicMock()
        already_page = MagicMock()
        already_page.locator.side_effect = lambda sel: (
            arrived_loc if sel == "model-response" or "message-content" in sel else already_send_loc
        )
        non_empty_el = MagicMock()
        non_empty_el.evaluate.return_value = "div"
        non_empty_el.inner_text.return_value = "Still here"
        _submit_prompt(already_page, non_empty_el, timeout_seconds=10.0, baseline_turn_count=0)
        already_send_loc.first.is_visible.assert_not_called()
        already_send_loc.first.click.assert_not_called()
        already_page.keyboard.press.assert_not_called()
        arrived_loc.nth.assert_not_called()

        # 4. Bounded timeout raises LLMInfrastructureError when deadline expires (including == deadline)
        timeout_resp = MagicMock()
        timeout_resp.all.return_value = []
        timeout_resp.nth.return_value.wait_for.side_effect = TimeoutError("still hidden")
        timeout_page = MagicMock()
        timeout_page.locator.side_effect = lambda sel: (
            timeout_resp if sel == "model-response" or "message-content" in sel else hidden_btn
        )
        ticks = iter([100.0, 100.1, 102.0])
        monkeypatch.setattr(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.time.monotonic",
            lambda: next(ticks, 105.0),
        )
        with pytest.raises(LLMInfrastructureError, match="timed out"):
            _submit_prompt(timeout_page, div_el, timeout_seconds=2.0)

        # 5. Exact zero remaining ms raises deadline error directly; 1ms remaining proceeds to wait_for
        ticks_zero = iter([100.0, 102.0])
        monkeypatch.setattr(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.time.monotonic",
            lambda: next(ticks_zero, 105.0),
        )
        with pytest.raises(LLMInfrastructureError, match="did not render a response container"):
            _submit_prompt(timeout_page, div_el, timeout_seconds=2.0)

        one_ms_resp = MagicMock()
        one_ms_resp.all.return_value = []
        one_ms_nth = MagicMock()
        one_ms_resp.nth.return_value = one_ms_nth
        one_ms_page = MagicMock()
        one_ms_page.locator.side_effect = lambda sel: (
            one_ms_resp if sel == "model-response" or "message-content" in sel else hidden_btn
        )
        ticks_one_ms = iter([100.0, 101.999])
        monkeypatch.setattr(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.time.monotonic",
            lambda: next(ticks_one_ms, 105.0),
        )
        _submit_prompt(one_ms_page, div_el, timeout_seconds=2.0)
        one_ms_nth.wait_for.assert_called_once_with(state="visible", timeout=1)

        # 6. Sub-second remaining_ms uses exact * 1000 scaling
        one_ms_nth.wait_for.reset_mock()
        ticks_subsec = iter([100.0, 100.4994])
        monkeypatch.setattr(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.time.monotonic",
            lambda: next(ticks_subsec, 105.0),
        )
        _submit_prompt(one_ms_page, div_el, timeout_seconds=1.0)
        one_ms_nth.wait_for.assert_called_once_with(state="visible", timeout=500)

    def test_extract_raw_response_clipboard_first_regression_and_fallbacks(self) -> None:
        context = MagicMock()

        # 1. Regression Anchor 1: inline <code> (> 10 chars) does NOT hijack; sibling copy-button wins
        copy_btn = MagicMock()
        copy_btn.is_visible.return_value = True
        copy_loc = MagicMock()
        copy_loc.first = copy_btn

        nested_prose = MagicMock()
        nested_prose.inner_text.return_value = (
            "Rendered Heading\nParagraph with identifier_alpha_123 inline code"
        )
        nested_prose_loc = MagicMock()
        nested_prose_loc.all.return_value = [nested_prose]

        turn_el = MagicMock()
        turn_el.locator.side_effect = lambda sel: (
            copy_loc
            if ("copy-button" in sel or "Copy" in sel or "Copiar" in sel or "copy" in sel)
            else nested_prose_loc
        )

        page = MagicMock()
        clipboard_state = {"text": "stale prior clipboard"}

        def _page_eval(script: str, *_args: Any) -> Any:
            if script == "() => navigator.clipboard.writeText('')":
                clipboard_state["text"] = ""
                return None
            if script == "navigator.clipboard.readText()":
                return clipboard_state["text"]
            raise AssertionError(f"Unexpected clipboard JS: {script!r}")

        def _on_copy_click(**_kwargs: Any) -> None:
            clipboard_state["text"] = (
                "## Rendered Heading\n\nParagraph with `identifier_alpha_123` inline code"
            )

        copy_btn.click.side_effect = _on_copy_click
        page.evaluate.side_effect = _page_eval

        result = _extract_raw_response(context, page, turn_el)
        assert result == "## Rendered Heading\n\nParagraph with `identifier_alpha_123` inline code"
        context.grant_permissions.assert_called_with(["clipboard-read", "clipboard-write"])
        copy_btn.is_visible.assert_called_once_with(timeout=500)
        copy_btn.scroll_into_view_if_needed.assert_called_once_with(timeout=2000)
        copy_btn.click.assert_called_once_with(timeout=3000)
        page.wait_for_timeout.assert_called_once_with(200)
        for loc_call in turn_el.locator.call_args_list:
            assert loc_call.args[0] != "code-block, pre, code"

        # 2. Short valid clipboard output (<= 10 chars, e.g. "## Sim") is preserved verbatim
        short_page = MagicMock()
        short_clip = {"text": ""}
        copy_btn_short = MagicMock()
        copy_btn_short.is_visible.return_value = True
        copy_btn_short.click.side_effect = lambda **_kw: short_clip.__setitem__("text", "## Sim")
        short_page.evaluate.side_effect = lambda script, *_a: (
            short_clip.__setitem__("text", "")
            if script == "() => navigator.clipboard.writeText('')"
            else short_clip["text"]
        )
        short_turn = MagicMock()
        short_turn.locator.return_value = MagicMock(first=copy_btn_short)
        assert _extract_raw_response(context, short_page, short_turn) == "## Sim"

        # 3. Pointer-interception fallback uses el.click() via evaluate
        intercept_btn = MagicMock()
        intercept_btn.is_visible.return_value = True
        intercept_btn.click.side_effect = TimeoutError("intercepted pointer events")
        intercept_state = {"text": ""}
        intercept_page = MagicMock()

        def _intercept_eval(script: str, *_args: Any) -> Any:
            if script == "() => navigator.clipboard.writeText('')":
                intercept_state["text"] = ""
                return None
            if script == "navigator.clipboard.readText()":
                return intercept_state["text"]
            raise AssertionError(f"Unexpected clipboard JS: {script!r}")

        intercept_btn.evaluate.side_effect = lambda _js: intercept_state.__setitem__(
            "text", "## Copied via JS"
        )
        intercept_page.evaluate.side_effect = _intercept_eval
        intercept_turn = MagicMock()
        intercept_turn.locator.return_value = MagicMock(first=intercept_btn)
        assert _extract_raw_response(context, intercept_page, intercept_turn) == "## Copied via JS"
        intercept_btn.evaluate.assert_called_once_with("el => el.click()")

        # 4. Page-level .last copy button fallback when turn_element has no nested copy-button
        hidden_turn_copy = MagicMock()
        hidden_turn_copy.first.is_visible.return_value = False
        page_copy_btn = MagicMock()
        page_copy_btn.is_visible.return_value = True
        page_copy_loc = MagicMock()
        page_copy_loc.last = page_copy_btn
        fallback_clip = {"text": ""}
        page_copy_btn.click.side_effect = lambda **_kw: fallback_clip.__setitem__(
            "text", "## Page-level Copy"
        )
        page_fallback = MagicMock()
        page_fallback.locator.return_value = page_copy_loc
        page_fallback.evaluate.side_effect = lambda script, *_a: (
            fallback_clip.__setitem__("text", "")
            if script == "() => navigator.clipboard.writeText('')"
            else fallback_clip["text"]
        )
        prose_only_turn = MagicMock()
        prose_only_turn.locator.return_value = hidden_turn_copy
        assert (
            _extract_raw_response(context, page_fallback, prose_only_turn) == "## Page-level Copy"
        )
        page_fallback.locator.assert_called_once_with(
            "model-response message-actions copy-button button, message-actions copy-button button"
        )
        page_copy_btn.is_visible.assert_called_once_with(timeout=500)

        # 5. Stale clipboard protection: if writeText fails and clipboard stays unchanged, fallback to prose
        stale_page = MagicMock()

        def _stale_eval(script: str, *_args: Any) -> Any:
            if script == "() => navigator.clipboard.writeText('')":
                raise RuntimeError("clipboard write denied")
            if script == "navigator.clipboard.readText()":
                return "STALE CLIPBOARD FROM PREV STAGE"
            raise AssertionError(f"Unexpected clipboard JS: {script!r}")

        stale_page.evaluate.side_effect = _stale_eval
        stale_btn = MagicMock()
        stale_btn.is_visible.return_value = True
        stale_turn = MagicMock()
        stale_turn_nested = MagicMock()
        stale_turn_nested.inner_text.return_value = "Clean fallback prose"
        stale_turn.locator.side_effect = lambda sel: (
            MagicMock(first=stale_btn)
            if ("copy" in sel.lower())
            else MagicMock(all=MagicMock(return_value=[stale_turn_nested]))
        )
        assert _extract_raw_response(context, stale_page, stale_turn) == "Clean fallback prose"

        # 5b. If writeText fails but post-click clipboard differs from prior, accept updated text
        changed_state = {"text": "STALE PRIOR"}
        changed_page = MagicMock()

        def _changed_eval(script: str, *_args: Any) -> Any:
            if script == "() => navigator.clipboard.writeText('')":
                raise RuntimeError("clipboard write denied")
            if script == "navigator.clipboard.readText()":
                return changed_state["text"]
            raise AssertionError(f"Unexpected clipboard JS: {script!r}")

        changed_page.evaluate.side_effect = _changed_eval
        changed_btn = MagicMock()
        changed_btn.is_visible.return_value = True
        changed_btn.click.side_effect = lambda **_kw: changed_state.__setitem__(
            "text", "## Updated Without Clear"
        )
        changed_turn = MagicMock()
        changed_turn.locator.return_value = MagicMock(first=changed_btn)
        assert (
            _extract_raw_response(context, changed_page, changed_turn) == "## Updated Without Clear"
        )

        # 6. Permission exception falls back cleanly to _read_turn_prose_text
        context_err = MagicMock()
        context_err.grant_permissions.side_effect = RuntimeError("clipboard blocked")
        err_turn = MagicMock()
        err_turn.locator.return_value.all.return_value = []
        err_turn.inner_text.return_value = "  Plain response text  "
        assert _extract_raw_response(context_err, page, err_turn) == "Plain response text"

    def test_clipboard_sentinel_find_and_click_copy_button_guards(self) -> None:
        clear_page = MagicMock()
        assert _prepare_clipboard_sentinel(clear_page) == (True, "")
        clear_page.evaluate.assert_called_once_with("() => navigator.clipboard.writeText('')")

        read_fallback_page = MagicMock()
        read_fallback_page.evaluate.side_effect = [
            RuntimeError("write blocked"),
            "  prior clip  ",
        ]
        assert _prepare_clipboard_sentinel(read_fallback_page) == (False, "prior clip")
        assert read_fallback_page.evaluate.call_args_list == [
            call("() => navigator.clipboard.writeText('')"),
            call("navigator.clipboard.readText()"),
        ]

        total_fail_page = MagicMock()
        total_fail_page.evaluate.side_effect = RuntimeError("clipboard unavailable")
        assert _prepare_clipboard_sentinel(total_fail_page) == (False, "")

        scroll_err_btn = MagicMock()
        scroll_err_btn.scroll_into_view_if_needed.side_effect = RuntimeError("detached")
        _click_copy_button(scroll_err_btn)
        scroll_err_btn.click.assert_called_once_with(timeout=3000)

        no_btn_turn = MagicMock()
        no_btn_turn.locator.return_value.first.is_visible.return_value = False
        no_btn_page = MagicMock()
        no_btn_page.locator.return_value.last.is_visible.return_value = False
        assert _find_copy_button(no_btn_page, no_btn_turn) is None
        no_btn_page.locator.return_value.last.is_visible.assert_called_once_with(timeout=500)

    def test_wait_for_stable_response_turns_stop_guard_and_empty_error(self) -> None:
        context = MagicMock()

        # 1. Never receives text -> raises LLMInfrastructureError (clamped to 1 poll)
        empty_page = MagicMock()
        empty_page.locator.return_value.all.return_value = []
        empty_page.locator.return_value.first.is_visible.return_value = False
        with pytest.raises(LLMInfrastructureError) as exc_capture:
            _wait_for_stable_response(context, empty_page, timeout_seconds=0.5)
        assert str(exc_capture.value) == "Failed to capture response from Gemini Web."
        empty_page.wait_for_timeout.assert_called_once_with(1000)

        # 2. Active Stop button prevents premature stabilization, then stabilizes for 3 ticks
        prior_turn = MagicMock()
        prior_turn.locator.return_value.all.return_value = []
        prior_turn.inner_text.return_value = "Old response"

        new_turn = MagicMock()
        new_turn.locator.return_value.all.return_value = []
        new_turn.inner_text.side_effect = [
            "Partial",
            "Partial",
            "Partial",  # still generating -> must NOT break!
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
        ]

        stop_states = iter([True, True, True, False, False, False, False, False])

        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._list_response_turns",
                return_value=[prior_turn, new_turn],
            ) as mock_list_turns,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._is_generating",
                side_effect=lambda _p: next(stop_states, False),
            ) as mock_is_gen,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._extract_raw_response",
                return_value="Final stable answer",
            ) as mock_extract,
        ):
            poll_page = MagicMock()
            result = _wait_for_stable_response(
                context, poll_page, timeout_seconds=10.0, baseline_turn_count=1
            )
        assert result == "Final stable answer"
        mock_list_turns.assert_called_with(poll_page)
        mock_is_gen.assert_called_with(poll_page)
        mock_extract.assert_called_once_with(context, poll_page, new_turn)
        assert poll_page.wait_for_timeout.call_count == 6

        # 2b. Identical prose held across stop->done transition resets stable_count during streaming
        turn_a = MagicMock()
        turn_a.locator.return_value.all.return_value = []
        turn_a.inner_text.return_value = "First"
        turn_b = MagicMock()
        turn_b.locator.return_value.all.return_value = []
        turn_b.inner_text.return_value = "Second"
        turn_c = MagicMock()
        turn_c.locator.return_value.all.return_value = []
        turn_c.inner_text.return_value = "Steady"
        steady_stops = iter([True, False, False, False])
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._list_response_turns",
                return_value=[turn_a, turn_b, turn_c],
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._is_generating",
                side_effect=lambda _p: next(steady_stops, False),
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._extract_raw_response",
                return_value="Steady raw",
            ) as mock_steady_extract,
        ):
            steady_page = MagicMock()
            assert (
                _wait_for_stable_response(
                    context, steady_page, timeout_seconds=6.0, baseline_turn_count=2
                )
                == "Steady raw"
            )
        mock_steady_extract.assert_called_once_with(context, steady_page, turn_c)
        assert steady_page.wait_for_timeout.call_count == 3

        # 2c. Turn count shrinking back to baseline falls back to last_text without extracting
        base_turn = MagicMock()
        base_turn.locator.return_value.all.return_value = []
        base_turn.inner_text.return_value = "Old baseline reply"
        transient_turn = MagicMock()
        transient_turn.locator.return_value.all.return_value = []
        transient_turn.inner_text.return_value = "Transient new reply"
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._list_response_turns",
                side_effect=[[base_turn, transient_turn], [base_turn]],
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._is_generating",
                return_value=False,
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._extract_raw_response",
            ) as mock_no_extract,
        ):
            shrink_page = MagicMock()
            assert (
                _wait_for_stable_response(
                    context, shrink_page, timeout_seconds=1.0, baseline_turn_count=1
                )
                == "Transient new reply"
            )
        mock_no_extract.assert_not_called()

        # 3. Disappearing final response node falls back to last_text
        disappearing = MagicMock()
        disappearing.locator.return_value.all.return_value = []
        disappearing.inner_text.side_effect = ["Captured once", ""]
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._list_response_turns",
                return_value=[disappearing],
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._is_generating",
                return_value=False,
            ),
        ):
            vanish_page = MagicMock()
            assert (
                _wait_for_stable_response(context, vanish_page, timeout_seconds=1.0)
                == "Captured once"
            )

    def test_delete_current_thread_conversation_scoped_and_notebook_protected(self) -> None:
        # 0. Selector and RPC predicate invariants
        assert "conversation-actions-icon button" in gemini_web_mod._CONVERSATION_ACTION_SELECTORS
        assert "[data-test-id='delete-button']:visible" in gemini_web_mod._DELETE_SELECTORS
        assert (
            gemini_web_mod._is_delete_rpc_response(
                MagicMock(
                    url="https://gemini.google.com/_/BardChatUi/data/batchexecute", status=200
                )
            )
            is True
        )
        assert (
            gemini_web_mod._is_delete_rpc_response(
                MagicMock(
                    url="https://gemini.google.com/_/BardChatUi/data/batchexecute", status=500
                )
            )
            is False
        )
        assert (
            gemini_web_mod._is_delete_rpc_response(
                MagicMock(url="https://gemini.google.com/app", status=200)
            )
            is False
        )

        # 1. Root /app, /gem/<id>, and /notebook/<id> URLs are skipped immediately without clicking
        for non_ephemeral_url in (
            "https://gemini.google.com/",
            "https://gemini.google.com/app",
            "https://gemini.google.com/gem/91590e226990",
            "https://gemini.google.com/notebook/40388fa4-764e-49b7-9452-5439947f89c4",
        ):
            guard_page = MagicMock()
            guard_page.url = non_ephemeral_url
            _delete_current_thread(guard_page)
            guard_page.locator.assert_not_called()

        # 2. Regression Anchor 2: /app/<id> scopes to conversations-list row, hovers, and awaits RPC
        thread_url = "https://gemini.google.com/app/d1c10a1c172d9e7d"
        expected_row_selector = gemini_web_mod._build_sidebar_row_selector("/app/d1c10a1c172d9e7d")
        assert "conversations-list" in expected_row_selector
        assert "data-conversation-id='c_d1c10a1c172d9e7d'" in expected_row_selector
        assert "a[href='/app/d1c10a1c172d9e7d']" in expected_row_selector

        conv_action_hidden = MagicMock()
        conv_action_hidden.is_visible.return_value = False
        menu_btn = MagicMock()
        menu_btn.is_visible.return_value = True

        row_action_btn = MagicMock()
        row_action_btn.is_visible.return_value = True
        thread_row = MagicMock()
        thread_row.is_visible.return_value = True
        thread_row.locator.return_value.first = row_action_btn

        delete_opt = MagicMock()
        confirm_btn = MagicMock()
        dialog_loc = MagicMock()
        dialog_loc.locator.return_value.last = confirm_btn

        events: list[str] = []
        expect_cm = MagicMock()
        expect_cm.__enter__.side_effect = lambda: events.append("enter_rpc")
        expect_cm.__exit__.side_effect = lambda *_args: events.append("exit_rpc") or False
        confirm_btn.click.side_effect = lambda **_kwargs: events.append("click_confirm")

        page = MagicMock()
        page.url = thread_url
        page.expect_response.return_value = expect_cm

        def _locator(sel: str) -> Any:
            if "conversation-actions-icon" in sel:
                return MagicMock(first=conv_action_hidden)
            if "conversations-list" in sel:
                return MagicMock(first=thread_row)
            if "side-nav-menu-button" in sel:
                return MagicMock(first=menu_btn)
            if "delete-button" in sel:
                return MagicMock(first=delete_opt)
            return dialog_loc

        page.locator.side_effect = _locator
        _delete_current_thread(page)

        conv_action_hidden.is_visible.assert_called_once_with(timeout=500)
        thread_row.is_visible.assert_called_once_with(timeout=500)
        menu_btn.is_visible.assert_not_called()
        thread_row.hover.assert_called_once_with(timeout=3000)
        row_sel = thread_row.locator.call_args.args[0]
        assert "[data-test-id='actions-menu-button'] button" in row_sel
        assert ":not([aria-label*='notebook' i])" in row_sel
        row_action_btn.wait_for.assert_called_once_with(state="visible", timeout=3000)
        row_action_btn.is_visible.assert_called_once_with(timeout=500)
        row_action_btn.click.assert_called_once_with(timeout=3000)
        delete_opt.wait_for.assert_called_once_with(state="visible", timeout=3000)
        delete_opt.click.assert_called_once_with(timeout=3000)
        confirm_btn.wait_for.assert_any_call(state="visible", timeout=3000)
        confirm_btn.click.assert_called_once_with(timeout=3000)
        confirm_btn.wait_for.assert_any_call(state="hidden", timeout=3000)
        page.expect_response.assert_called_once_with(
            gemini_web_mod._is_delete_rpc_response, timeout=5000
        )
        assert events == ["enter_rpc", "click_confirm", "exit_rpc"]
        dialog_loc.locator.assert_called_once_with(gemini_web_mod._CONFIRM_DELETE_SELECTORS)

        # 3. Active conversation-actions-icon happy path works without sidebar lookup
        active_conv_btn = MagicMock()
        active_conv_btn.is_visible.return_value = True
        active_delete = MagicMock()
        active_confirm = MagicMock()
        active_dialog = MagicMock()
        active_dialog.locator.return_value.last = active_confirm
        active_page = MagicMock()
        active_page.url = thread_url
        active_page.expect_response.return_value = MagicMock(
            __enter__=MagicMock(return_value=None),
            __exit__=MagicMock(return_value=False),
        )
        active_page.locator.side_effect = lambda sel: (
            MagicMock(first=active_conv_btn)
            if "conversation-actions-icon" in sel
            else (MagicMock(first=active_delete) if "delete-button" in sel else active_dialog)
        )
        _delete_current_thread(active_page)
        assert active_conv_btn.is_visible.call_args_list == [call(timeout=500), call(timeout=500)]
        active_conv_btn.click.assert_called_once_with(timeout=3000)
        active_page.expect_response.assert_called_once_with(
            gemini_web_mod._is_delete_rpc_response, timeout=5000
        )
        active_confirm.click.assert_called_once_with(timeout=3000)

        # 4. Hidden menu / thread row skips clicking safely without logging warning
        hidden_page = MagicMock()
        hidden_page.url = thread_url
        hidden_conv = MagicMock()
        hidden_conv.is_visible.return_value = False
        hidden_row = MagicMock()
        hidden_row.is_visible.return_value = False
        hidden_menu = MagicMock()
        hidden_menu.is_visible.return_value = False
        hidden_page.locator.side_effect = [
            MagicMock(first=hidden_conv),
            MagicMock(first=hidden_row),
            MagicMock(first=hidden_menu),
        ]
        with patch.object(gemini_web_mod.logger, "warning") as mock_hidden_warn:
            _delete_current_thread(hidden_page)
        mock_hidden_warn.assert_not_called()
        hidden_conv.click.assert_not_called()
        hidden_row.hover.assert_not_called()

        # 5. Failure during cleanup logs warning and never propagates
        err_page = MagicMock()
        err_page.url = thread_url
        boom = RuntimeError("DOM changed")
        err_page.locator.side_effect = boom
        with patch.object(gemini_web_mod.logger, "warning") as mock_warn:
            _delete_current_thread(err_page)
        mock_warn.assert_called_once_with("Failed to delete Gemini Web thread: %s", boom)

    def test_resolve_thread_actions_button_menu_expand_and_timeouts(self) -> None:
        conv_hidden = MagicMock()
        conv_hidden.is_visible.return_value = False

        thread_row = MagicMock()
        thread_row.is_visible.side_effect = [False, True]
        reopened_action = MagicMock()
        thread_row.locator.return_value.first = reopened_action

        menu_btn = MagicMock()
        menu_btn.is_visible.return_value = True

        page = MagicMock()
        page.locator.side_effect = [
            MagicMock(first=conv_hidden),
            MagicMock(first=thread_row),
            MagicMock(first=menu_btn),
        ]

        resolved = _resolve_thread_actions_button(page, "/app/thread123")
        assert resolved is reopened_action
        expected_row_selector = gemini_web_mod._build_sidebar_row_selector("/app/thread123")
        assert page.locator.call_args_list[1] == call(expected_row_selector)
        assert page.locator.call_args_list[2] == call(gemini_web_mod._MENU_SELECTORS)
        assert thread_row.is_visible.call_args_list == [call(timeout=500), call(timeout=1500)]
        menu_btn.is_visible.assert_called_once_with(timeout=500)
        menu_btn.click.assert_called_once_with(timeout=3000)
        thread_row.hover.assert_called_once_with(timeout=3000)
        thread_row.locator.assert_called_once_with(gemini_web_mod._SIDEBAR_ACTION_SELECTORS)
        reopened_action.wait_for.assert_called_once_with(state="visible", timeout=3000)

    def test_run_browser_turn_auth_failure_new_page_and_keep_thread(self, tmp_path: Path) -> None:
        profile_dir = tmp_path / "profile"

        # 1. Logged-out page on context.new_page() raises LLMInfrastructureError
        new_page = MagicMock()
        ctx_new = MagicMock()
        ctx_new.pages = []
        ctx_new.new_page.return_value = new_page
        req_clean = GeminiWebPromptRequest(
            prompt_text="Summarize",
            url="https://gemini.google.com/",
            user_data_dir=profile_dir,
            timeout_seconds=30.0,
            keep_thread=False,
        )
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._is_logged_in",
                return_value=False,
            ) as mock_login_fail,
            pytest.raises(LLMInfrastructureError) as exc_logged_out,
        ):
            _run_browser_turn(ctx_new, req_clean)
        mock_login_fail.assert_called_once_with(new_page)
        assert str(exc_logged_out.value) == (
            "Google Account session expired or not detected in Gemini Web profile "
            f"'{profile_dir}'. Run 'cresmo login-web' to authenticate."
        )
        new_page.goto.assert_called_once_with("https://gemini.google.com/", timeout=60_000)
        new_page.wait_for_timeout.assert_called_once_with(2000)

        # 2. Logged-in happy path with keep_thread=False deletes thread
        existing_page = MagicMock()
        prompt_el = MagicMock()
        existing_page.locator.return_value.first = prompt_el
        ctx_existing = MagicMock()
        ctx_existing.pages = [existing_page]
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._is_logged_in",
                return_value=True,
            ) as mock_login_ok,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._list_response_turns",
                return_value=[MagicMock()],
            ) as mock_baseline,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._submit_prompt"
            ) as mock_submit,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._wait_for_stable_response",
                return_value="Clean output",
            ) as mock_wait,
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._delete_current_thread"
            ) as mock_delete,
        ):
            assert _run_browser_turn(ctx_existing, req_clean) == "Clean output"
        mock_login_ok.assert_called_once_with(existing_page)
        mock_baseline.assert_called_once_with(existing_page)
        existing_page.locator.assert_called_once()
        assert isinstance(existing_page.locator.call_args.args[0], str)
        assert "textarea#prompt-textarea" in existing_page.locator.call_args.args[0]
        prompt_el.wait_for.assert_called_once_with(state="visible", timeout=15_000)
        prompt_el.focus.assert_called_once()
        prompt_el.fill.assert_called_once_with("Summarize")
        mock_submit.assert_called_once_with(
            existing_page,
            prompt_el,
            timeout_seconds=30.0,
            baseline_turn_count=1,
        )
        mock_wait.assert_called_once_with(
            ctx_existing,
            existing_page,
            30.0,
            baseline_turn_count=1,
        )
        mock_delete.assert_called_once_with(existing_page)

        # 3. keep_thread=True skips _delete_current_thread
        req_keep = GeminiWebPromptRequest(
            prompt_text="Keep me",
            user_data_dir=profile_dir,
            keep_thread=True,
        )
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._is_logged_in",
                return_value=True,
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._list_response_turns",
                return_value=[],
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._submit_prompt"
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._wait_for_stable_response",
                return_value="Kept output",
            ),
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._delete_current_thread"
            ) as mock_delete_skip,
        ):
            assert _run_browser_turn(ctx_existing, req_keep) == "Kept output"
        mock_delete_skip.assert_not_called()
