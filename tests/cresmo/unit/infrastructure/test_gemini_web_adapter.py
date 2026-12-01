"""Hermetic unit tests for stateless GeminiWebLlmSynthesisAdapter (ADR-082 / SPEC-082)."""

from __future__ import annotations

import builtins
import contextlib
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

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
    _delete_current_thread,
    _execute_web_turn,
    _extract_raw_response,
    _is_logged_in,
    _launch_persistent_context,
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
        mock_warn_exec.assert_called_once()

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
        mock_warn_infra.assert_called_once()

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
        ctx = _launch_persistent_context(mock_pw, req)
        assert ctx is mock_pw.chromium.launch_persistent_context.return_value
        mock_pw.chromium.launch_persistent_context.assert_called_once()
        kwargs = mock_pw.chromium.launch_persistent_context.call_args.kwargs
        assert "channel" not in kwargs
        assert kwargs["headless"] is True
        assert kwargs["user_data_dir"] == str((tmp_path / "profile").resolve())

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

    def test_submit_prompt_button_click_enter_backoff_early_break_and_timeout(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # 1. Textarea with visible enabled send button
        send_btn = MagicMock()
        send_btn.is_visible.return_value = True
        send_btn.is_enabled.return_value = True

        resp_loc = MagicMock()
        resp_loc.first.is_visible.return_value = False

        btn_page = MagicMock()
        send_btn_loc = MagicMock()
        send_btn_loc.first = send_btn
        btn_page.locator.side_effect = lambda selector: (
            resp_loc if "message-content" in selector else send_btn_loc
        )

        prompt_el = MagicMock()
        prompt_el.evaluate.return_value = "textarea"
        prompt_el.input_value.return_value = "  My prompt  "

        _submit_prompt(btn_page, prompt_el, timeout_seconds=10.0)
        prompt_el.evaluate.assert_called_once_with("el => el.tagName.toLowerCase()")
        prompt_el.input_value.assert_called_once()
        send_btn.click.assert_called_once()
        resp_loc.first.wait_for.assert_called_once_with(state="visible", timeout=1000)

        # 1b. Disabled first send button skips to enabled second selector
        disabled_btn = MagicMock()
        disabled_btn.first.is_visible.return_value = True
        disabled_btn.first.is_enabled.return_value = False
        enabled_btn = MagicMock()
        enabled_btn.first.is_visible.return_value = True
        enabled_btn.first.is_enabled.return_value = True
        skip_resp = MagicMock()
        skip_resp.first.is_visible.return_value = False
        skip_page = MagicMock()
        skip_page.locator.side_effect = [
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
        retry_resp.first.is_visible.return_value = False
        retry_resp.first.wait_for.side_effect = [TimeoutError("slow"), None]

        enter_page = MagicMock()
        enter_page.locator.side_effect = lambda sel: (
            retry_resp if "message-content" in sel else hidden_btn
        )
        div_el = MagicMock()
        div_el.evaluate.return_value = "div"
        div_el.inner_text.return_value = "Hello Gemini"

        _submit_prompt(enter_page, div_el, timeout_seconds=10.0)
        div_el.inner_text.assert_called()
        assert div_el.focus.call_count == 2
        assert enter_page.keyboard.press.call_count == 2
        enter_page.keyboard.press.assert_called_with("Enter")
        assert [c.kwargs["timeout"] for c in retry_resp.first.wait_for.call_args_list] == [
            1000,
            2000,
        ]

        # 3. Empty prompt or already visible response breaks without clicking/pressing Enter
        empty_page = MagicMock()
        empty_page.locator.return_value.first.is_visible.return_value = False
        empty_el = MagicMock()
        empty_el.evaluate.return_value = "div"
        empty_el.inner_text.return_value = "   "
        _submit_prompt(empty_page, empty_el, timeout_seconds=10.0)
        empty_page.keyboard.press.assert_not_called()

        visible_resp = MagicMock()
        visible_resp.first.is_visible.return_value = True
        visible_resp.first.click.side_effect = AssertionError("must not click when visible")
        already_page = MagicMock()
        already_page.locator.return_value = visible_resp
        non_empty_el = MagicMock()
        non_empty_el.evaluate.return_value = "div"
        non_empty_el.inner_text.return_value = "Still here"
        _submit_prompt(already_page, non_empty_el, timeout_seconds=10.0)
        already_page.keyboard.press.assert_not_called()

        # 4. Bounded timeout raises LLMInfrastructureError when deadline expires
        timeout_resp = MagicMock()
        timeout_resp.first.is_visible.return_value = False
        timeout_resp.first.wait_for.side_effect = TimeoutError("still hidden")
        timeout_page = MagicMock()
        timeout_page.locator.side_effect = lambda sel: (
            timeout_resp if "message-content" in sel else hidden_btn
        )
        ticks = iter([100.0, 100.1, 102.5])
        monkeypatch.setattr(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.time.monotonic",
            lambda: next(ticks, 105.0),
        )
        with pytest.raises(LLMInfrastructureError, match="timed out"):
            _submit_prompt(timeout_page, div_el, timeout_seconds=2.0)

        # 5. Zero remaining ms before wait_for raises deadline error directly
        ticks_zero = iter([100.0, 105.0])
        monkeypatch.setattr(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.time.monotonic",
            lambda: next(ticks_zero, 105.0),
        )
        with pytest.raises(LLMInfrastructureError, match="did not render a response container"):
            _submit_prompt(timeout_page, div_el, timeout_seconds=2.0)

    def test_extract_raw_response_code_clipboard_and_plain_fallback(self) -> None:
        context = MagicMock()
        page = MagicMock()

        # 1. Code block longer than 10 chars wins immediately
        code_el = MagicMock()
        code_el.first.is_visible.return_value = True
        code_el.first.inner_text.return_value = "  def answer(): return 42  "
        resp_code = MagicMock()
        resp_code.locator.return_value = code_el
        assert _extract_raw_response(context, page, resp_code) == "def answer(): return 42"
        resp_code.locator.assert_called_once_with("code-block, pre, code")
        code_el.first.is_visible.assert_called_once_with(timeout=500)

        # 2. Short code block (== 10 chars) falls through to clipboard copy button
        short_code = MagicMock()
        short_code.first.is_visible.return_value = True
        short_code.first.inner_text.return_value = "1234567890"
        copy_btn = MagicMock()
        copy_btn.first.is_visible.return_value = True
        page.evaluate.return_value = "  Copied markdown output  "

        resp_clip = MagicMock()
        resp_clip.locator.side_effect = lambda sel: short_code if "code-block" in sel else copy_btn
        assert _extract_raw_response(context, page, resp_clip) == "Copied markdown output"
        context.grant_permissions.assert_called_with(["clipboard-read", "clipboard-write"])
        copy_btn.first.is_visible.assert_called_once_with(timeout=500)
        copy_btn.first.click.assert_called_once()
        page.wait_for_timeout.assert_called_with(500)
        page.evaluate.assert_called_with("navigator.clipboard.readText()")

        # 2b. Short clipboard (<= 10 chars) or hidden copy button falls back to inner_text
        short_clip_page = MagicMock()
        short_clip_page.evaluate.return_value = "1234567890"
        resp_short_clip = MagicMock()
        resp_short_clip.locator.side_effect = lambda sel: (
            short_code if "code-block" in sel else copy_btn
        )
        resp_short_clip.inner_text.return_value = "  Fallback inner text  "
        assert (
            _extract_raw_response(context, short_clip_page, resp_short_clip)
            == "Fallback inner text"
        )

        no_copy_btn = MagicMock()
        no_copy_btn.first.is_visible.return_value = False
        invisible_code = MagicMock()
        invisible_code.first.is_visible.return_value = False
        resp_no_copy = MagicMock()
        resp_no_copy.locator.side_effect = lambda sel: (
            invisible_code if "code-block" in sel else no_copy_btn
        )
        resp_no_copy.inner_text.return_value = "Plain no copy"
        assert _extract_raw_response(context, page, resp_no_copy) == "Plain no copy"

        # 3. Exceptions in code + clipboard fall back to response inner_text
        context_err = MagicMock()
        context_err.grant_permissions.side_effect = RuntimeError("clipboard blocked")
        err_code = MagicMock()
        err_code.first.is_visible.side_effect = RuntimeError("no code")
        resp_plain = MagicMock()
        resp_plain.locator.return_value = err_code
        resp_plain.inner_text.return_value = "  Plain response text  "
        assert _extract_raw_response(context_err, page, resp_plain) == "Plain response text"

    def test_wait_for_stable_response_stabilization_fallback_and_empty_error(self) -> None:
        context = MagicMock()

        # 1. Never receives text -> raises LLMInfrastructureError (clamped to 1 poll)
        empty_page = MagicMock()
        empty_page.locator.return_value.all.return_value = []
        with pytest.raises(LLMInfrastructureError) as exc_capture:
            _wait_for_stable_response(context, empty_page, timeout_seconds=0.5)
        assert str(exc_capture.value) == "Failed to capture response from Gemini Web."
        empty_page.wait_for_timeout.assert_called_once_with(1000)

        # 2. Text stabilizes across 3 consecutive ticks -> breaks early and extracts
        node = MagicMock()
        node.inner_text.side_effect = [
            "Draft",
            "Draft",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
            "Final stable answer",
        ]
        poll_page = MagicMock()
        poll_page.locator.return_value.all.return_value = [node]

        with patch(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis._extract_raw_response",
            return_value="Final stable answer",
        ) as mock_extract:
            result = _wait_for_stable_response(context, poll_page, timeout_seconds=10.0)
        assert result == "Final stable answer"
        mock_extract.assert_called_once_with(context, poll_page, node)
        assert poll_page.wait_for_timeout.call_count == 4
        assert all(
            isinstance(c.args[0], str) and "message-content" in c.args[0]
            for c in poll_page.locator.call_args_list
        )

        # 3. Disappearing final response node falls back to last_text
        disappearing = MagicMock()
        disappearing.inner_text.side_effect = ["Captured once", "Captured once", ""]
        vanish_page = MagicMock()
        vanish_page.locator.return_value.all.return_value = [disappearing]
        assert (
            _wait_for_stable_response(context, vanish_page, timeout_seconds=1.0) == "Captured once"
        )

    def test_delete_current_thread_happy_path_and_warning_on_error(self) -> None:
        menu_btn = MagicMock()
        menu_btn.is_visible.return_value = True
        action_btn = MagicMock()
        action_btn.is_visible.return_value = True
        delete_opt = MagicMock()
        confirm_btn = MagicMock()

        dialog_loc = MagicMock()
        dialog_loc.locator.return_value.first = confirm_btn

        page = MagicMock()

        def _locator(sel: str) -> Any:
            if "Menu" in sel:
                loc = MagicMock()
                loc.first = menu_btn
                return loc
            if "actions" in sel:
                loc = MagicMock()
                loc.first = action_btn
                return loc
            if "Delete" in sel:
                loc = MagicMock()
                loc.first = delete_opt
                return loc
            return dialog_loc

        page.locator.side_effect = _locator
        _delete_current_thread(page)

        menu_btn.click.assert_called_once()
        action_btn.wait_for.assert_called_once_with(state="visible", timeout=3000)
        action_btn.click.assert_called_once()
        delete_opt.wait_for.assert_called_once_with(state="visible", timeout=3000)
        delete_opt.click.assert_called_once()
        confirm_btn.wait_for.assert_any_call(state="visible", timeout=3000)
        confirm_btn.click.assert_called_once()
        confirm_btn.wait_for.assert_any_call(state="hidden", timeout=5000)
        dialog_loc.locator.assert_called_once()
        assert isinstance(dialog_loc.locator.call_args.args[0], str)
        assert "Delete" in dialog_loc.locator.call_args.args[0]

        # Hidden menu / action skips clicking
        hidden_menu = MagicMock()
        hidden_menu.is_visible.return_value = False
        hidden_action = MagicMock()
        hidden_action.is_visible.return_value = False
        hidden_page = MagicMock()
        hidden_page.locator.side_effect = [
            MagicMock(first=hidden_menu),
            MagicMock(first=hidden_action),
        ]
        _delete_current_thread(hidden_page)
        hidden_menu.click.assert_not_called()
        hidden_action.click.assert_not_called()

        # Failure during cleanup logs warning and never propagates
        err_page = MagicMock()
        boom = RuntimeError("DOM changed")
        err_page.locator.side_effect = boom
        with patch.object(gemini_web_mod.logger, "warning") as mock_warn:
            _delete_current_thread(err_page)
        mock_warn.assert_called_once_with("Failed to delete Gemini Web thread: %s", boom)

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
        existing_page.locator.assert_called_once()
        assert isinstance(existing_page.locator.call_args.args[0], str)
        assert "textarea#prompt-textarea" in existing_page.locator.call_args.args[0]
        prompt_el.wait_for.assert_called_once_with(state="visible", timeout=15_000)
        prompt_el.focus.assert_called_once()
        prompt_el.fill.assert_called_once_with("Summarize")
        mock_submit.assert_called_once_with(existing_page, prompt_el, timeout_seconds=30.0)
        mock_wait.assert_called_once_with(ctx_existing, existing_page, 30.0)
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
