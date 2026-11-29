"""Optional Playwright-backed Gemini Web adapter implementing LlmSynthesisPort (ADR-079)."""

from __future__ import annotations

import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final, Protocol, Self

import structlog

from cresmo.application.ports import (
    LlmSynthesisPort,
    NoOpTelemetryPort,
    SpanKind,
    TelemetryPort,
    resolve_llm_generation_span_name,
)
from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.domain.value_objects import ChatPrompt
from cresmo.infrastructure.adapters.telemetry.genai import build_genai_attributes

__all__ = [
    "GeminiWebLlmSynthesisAdapter",
    "GeminiWebSessionProtocol",
    "format_chat_prompt_for_web",
]

logger = structlog.get_logger(__name__)

DEFAULT_GEMINI_WEB_URL: Final[str] = "https://gemini.google.com/"
DEFAULT_GEMINI_WEB_USER_DATA_DIR: Final[Path] = Path("~/.cache/cresmo/gemini_web_profile")
DEFAULT_GEMINI_WEB_TIMEOUT_SECONDS: Final[float] = 120.0
DEFAULT_GEMINI_WEB_BROWSER_CHANNEL: Final[str] = "chrome"

_GEMINI_WEB_SYSTEM_NAME: Final[str] = "gemini_web"
_GEMINI_WEB_MODEL_LABEL: Final[str] = "gemini-web"
_MIN_EXTRACTED_CODE_LEN: Final[int] = 10
_STABILITY_POLL_ITERATIONS_MIN: Final[int] = 1
_STABILITY_TARGET_COUNT: Final[int] = 3
_POLL_INTERVAL_MS: Final[int] = 1000
_GOTO_TIMEOUT_MS: Final[int] = 60_000
_PROMPT_VISIBLE_TIMEOUT_MS: Final[int] = 15_000
_MIN_SEND_RETRY_TIMEOUT_MS: Final[int] = 1_000
_MAX_SEND_RETRY_TIMEOUT_MS: Final[int] = 30_000

_USER_AGENT: Final[str] = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
_PROMPT_SELECTORS: Final[str] = (
    "div[contenteditable='true'], textarea#prompt-textarea, [role='combobox']"
)
_SEND_SELECTORS: Final[tuple[str, ...]] = (
    "button[aria-label*='Send']",
    "button[aria-label*='Enviar']",
    "button.send-button",
    "button[type='submit']",
    "div.send-button-container button",
)
_RESPONSE_SELECTORS: Final[str] = (
    "message-content, .message-content, .model-response, div[class*='message-content']"
)
_COPY_BUTTON_SELECTORS: Final[tuple[str, ...]] = (
    "button[aria-label*='Copy']",
    "button[aria-label*='Copiar']",
    "button[data-test-id='copy-button']",
    "mat-icon[fonticon='content_copy']",
    "button:has(mat-icon[fonticon='content_copy'])",
)
_MENU_SELECTORS: Final[str] = "button[aria-label*='Menu'], button[aria-label*='Expand']"
_ACTION_SELECTORS: Final[str] = (
    "button[aria-label*='actions'], button[aria-label*='opções'], button[aria-label*='Options']"
)
_DELETE_SELECTORS: Final[str] = (
    "span:has-text('Delete'), span:has-text('Excluir'), "
    "[role='menuitem']:has-text('Delete'), [role='menuitem']:has-text('Excluir'), "
    "[class*='delete']"
)
_CONFIRM_DELETE_SELECTORS: Final[str] = "button:has-text('Delete'), button:has-text('Excluir')"
_DIALOG_SELECTORS: Final[str] = "[role='dialog'], mat-dialog-container, [class*='dialog']"


class GeminiWebSessionProtocol(Protocol):
    """Minimal browser session contract for Gemini Web prompt execution."""

    def send_prompt(self, prompt_text: str, *, keep_thread: bool = False) -> str:
        """Submit prompt_text to Gemini Web and return extracted response text."""

    def close(self) -> None:
        """Release browser and Playwright resources."""


def format_chat_prompt_for_web(prompt: ChatPrompt) -> str:
    """Flatten ChatPrompt system instructions and turns into a single web prompt payload."""
    parts: list[str] = []
    if prompt.system_prompt and prompt.system_prompt.strip():
        parts.append(prompt.system_prompt.strip())

    if len(prompt.messages) == 1:
        parts.append(prompt.messages[0].content.strip())
    else:
        turns = [
            f"{msg.role.value.upper()}: {msg.content.strip()}"
            for msg in prompt.messages
            if msg.content.strip()
        ]
        if turns:
            parts.append("\n\n".join(turns))

    return "\n\n".join(parts)


class _PlaywrightGeminiWebSession:
    """Lazy Playwright Chromium session automating gemini.google.com."""

    def __init__(
        self,
        *,
        url: str,
        user_data_dir: Path,
        headless: bool,
        timeout_seconds: float,
        browser_channel: str | None,
    ) -> None:
        self._url = url
        self._user_data_dir = user_data_dir.expanduser()
        self._headless = headless
        self._timeout_seconds = timeout_seconds
        self._browser_channel = browser_channel
        self._playwright: Any = None
        self._context: Any = None
        self._page: Any = None
        self._initialize()

    def _initialize(self) -> None:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as exc:
            raise LLMInfrastructureError(
                "GeminiWebLlmSynthesisAdapter requires the optional 'playwright' dependency. "
                "Install it with: uv sync --extra web"
            ) from exc

        self._playwright = sync_playwright().start()
        args = ["--disable-blink-features=AutomationControlled"]
        launch_kwargs: dict[str, Any] = {
            "user_data_dir": str(self._user_data_dir.resolve()),
            "headless": self._headless,
            "slow_mo": 100,
            "user_agent": _USER_AGENT,
            "args": args,
            "ignore_default_args": ["--enable-automation"],
        }

        try:
            if self._browser_channel:
                self._context = self._playwright.chromium.launch_persistent_context(
                    channel=self._browser_channel,
                    **launch_kwargs,
                )
            else:
                self._context = self._playwright.chromium.launch_persistent_context(**launch_kwargs)
        except Exception as exc:
            if not self._browser_channel:
                self.close()
                raise LLMInfrastructureError(
                    f"Failed to launch Playwright Chromium context: {exc}"
                ) from exc
            logger.warning(
                "Playwright channel '%s' failed (%s). Falling back to bundled Chromium.",
                self._browser_channel,
                exc,
            )
            self._context = self._playwright.chromium.launch_persistent_context(**launch_kwargs)

        self._page = self._context.pages[0] if self._context.pages else self._context.new_page()
        self._page.goto(self._url, timeout=_GOTO_TIMEOUT_MS)
        self._page.wait_for_timeout(2000)

        if not self._is_logged_in():
            self.close()
            raise LLMInfrastructureError(
                "Google Account session not detected in Gemini Web profile "
                f"'{self._user_data_dir}'. Sign in interactively in that browser profile first."
            )

    def _is_logged_in(self) -> bool:
        if self._page is None:
            return False
        if "accounts.google.com" in str(self._page.url):
            return False
        sign_in_selectors = (
            "a[href*='ServiceLogin']",
            "a:has-text('Sign in')",
            "a:has-text('Fazer login')",
            "button:has-text('Sign in')",
            "button:has-text('Fazer login')",
        )
        for selector in sign_in_selectors:
            try:
                if self._page.locator(selector).first.is_visible(timeout=500):
                    return False
            except Exception:  # noqa: BLE001
                continue
        return True

    def send_prompt(self, prompt_text: str, *, keep_thread: bool = False) -> str:
        """Navigate to Gemini Web URL, submit prompt, wait for stability, and return text."""
        if self._page is None:
            raise LLMInfrastructureError("Gemini Web browser session is closed.")

        self._page.goto(self._url, timeout=_GOTO_TIMEOUT_MS)
        prompt_element = self._page.locator(_PROMPT_SELECTORS).first
        prompt_element.wait_for(state="visible", timeout=_PROMPT_VISIBLE_TIMEOUT_MS)
        prompt_element.focus()
        prompt_element.fill(prompt_text)

        self._submit_prompt(prompt_element)
        captured = self._wait_for_stable_response()
        if not keep_thread:
            self._delete_current_thread()
        return captured

    def _submit_prompt(self, prompt_element: Any) -> None:
        success = False
        current_timeout = _MIN_SEND_RETRY_TIMEOUT_MS
        while not success:
            tag_name = str(prompt_element.evaluate("el => el.tagName.toLowerCase()"))
            val = (
                str(prompt_element.input_value()).strip()
                if tag_name in {"input", "textarea"}
                else str(prompt_element.inner_text()).strip()
            )
            if not val or self._page.locator(_RESPONSE_SELECTORS).first.is_visible():
                break

            send_button = None
            for selector in _SEND_SELECTORS:
                btn = self._page.locator(selector).first
                if btn.is_visible() and btn.is_enabled():
                    send_button = btn
                    break

            if send_button is not None:
                send_button.click()
            else:
                prompt_element.focus()
                self._page.keyboard.press("Enter")

            try:
                self._page.locator(_RESPONSE_SELECTORS).first.wait_for(
                    state="visible", timeout=current_timeout
                )
                success = True
            except Exception:  # noqa: BLE001
                current_timeout = min(current_timeout * 2, _MAX_SEND_RETRY_TIMEOUT_MS)

    def _wait_for_stable_response(self) -> str:
        max_polls = max(_STABILITY_POLL_ITERATIONS_MIN, int(self._timeout_seconds))
        last_text = ""
        stable_count = 0
        for _ in range(max_polls):
            responses = [
                r for r in self._page.locator(_RESPONSE_SELECTORS).all() if r.inner_text().strip()
            ]
            if responses:
                current_text = str(responses[-1].inner_text()).strip()
                if current_text == last_text:
                    stable_count += 1
                    if stable_count >= _STABILITY_TARGET_COUNT:
                        break
                else:
                    stable_count = 0
                    last_text = current_text
            self._page.wait_for_timeout(_POLL_INTERVAL_MS)

        if not last_text:
            raise LLMInfrastructureError("Failed to capture response from Gemini Web.")

        responses = [
            r for r in self._page.locator(_RESPONSE_SELECTORS).all() if r.inner_text().strip()
        ]
        if responses:
            return self._extract_raw_response(responses[-1])
        return last_text

    def _extract_raw_response(self, response_element: Any) -> str:
        try:
            code_elem = response_element.locator("code-block, pre, code").first
            if code_elem.is_visible(timeout=500):
                code_text = str(code_elem.inner_text()).strip()
                if len(code_text) > _MIN_EXTRACTED_CODE_LEN:
                    return code_text
        except Exception:  # noqa: BLE001
            pass

        try:
            self._context.grant_permissions(["clipboard-read", "clipboard-write"])
            copy_btn = None
            for selector in _COPY_BUTTON_SELECTORS:
                btn = response_element.locator(selector).first
                if btn.is_visible(timeout=500):
                    copy_btn = btn
                    break
            if copy_btn is not None:
                copy_btn.click()
                self._page.wait_for_timeout(500)
                clipboard_text = str(self._page.evaluate("navigator.clipboard.readText()")).strip()
                if len(clipboard_text) > _MIN_EXTRACTED_CODE_LEN:
                    return clipboard_text
        except Exception:  # noqa: BLE001
            pass

        return str(response_element.inner_text()).strip()

    def _delete_current_thread(self) -> None:
        if self._page is None:
            return
        try:
            menu_btn = self._page.locator(_MENU_SELECTORS).first
            if menu_btn.is_visible():
                menu_btn.click()
            action_btn = self._page.locator(_ACTION_SELECTORS).first
            action_btn.wait_for(state="visible", timeout=3000)
            if action_btn.is_visible():
                action_btn.click()
                delete_opt = self._page.locator(_DELETE_SELECTORS).first
                delete_opt.wait_for(state="visible", timeout=3000)
                delete_opt.click()
                confirm_btn = (
                    self._page.locator(_DIALOG_SELECTORS).locator(_CONFIRM_DELETE_SELECTORS).first
                )
                confirm_btn.wait_for(state="visible", timeout=3000)
                confirm_btn.click()
                confirm_btn.wait_for(state="hidden", timeout=5000)
        except Exception as exc:  # noqa: BLE001 - Thread cleanup failure must not fail synthesis
            logger.warning("Failed to delete Gemini Web thread: %s", exc)

    def close(self) -> None:
        """Close browser context and Playwright runtime safely."""
        if self._context is not None:
            try:
                self._context.close()
            finally:
                self._context = None
                self._page = None
        if self._playwright is not None:
            try:
                self._playwright.stop()
            finally:
                self._playwright = None


class GeminiWebLlmSynthesisAdapter(LlmSynthesisPort):
    """LlmSynthesisPort adapter delegating generation to a Gemini Web browser session."""

    def __init__(
        self,
        *,
        url: str = DEFAULT_GEMINI_WEB_URL,
        user_data_dir: Path = DEFAULT_GEMINI_WEB_USER_DATA_DIR,
        headless: bool = False,
        timeout_seconds: float = DEFAULT_GEMINI_WEB_TIMEOUT_SECONDS,
        keep_thread: bool = False,
        browser_channel: str | None = DEFAULT_GEMINI_WEB_BROWSER_CHANNEL,
        telemetry_port: TelemetryPort | None = None,
        session: GeminiWebSessionProtocol | None = None,
        session_factory: Callable[[], GeminiWebSessionProtocol] | None = None,
    ) -> None:
        self.url = url
        self.user_data_dir = user_data_dir
        self.headless = headless
        self.timeout_seconds = timeout_seconds
        self.keep_thread = keep_thread
        self.browser_channel = browser_channel
        self._telemetry: TelemetryPort = telemetry_port or NoOpTelemetryPort()
        self._session: GeminiWebSessionProtocol | None = session
        self._session_factory = session_factory
        self._lock = threading.Lock()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def _get_or_create_session(self) -> GeminiWebSessionProtocol:
        if self._session is None:
            if self._session_factory is not None:
                self._session = self._session_factory()
            else:
                self._session = _PlaywrightGeminiWebSession(
                    url=self.url,
                    user_data_dir=self.user_data_dir,
                    headless=self.headless,
                    timeout_seconds=self.timeout_seconds,
                    browser_channel=self.browser_channel,
                )
        return self._session

    def close(self) -> None:
        """Close and release any initialized Gemini Web browser session."""
        with self._lock:
            if self._session is not None:
                try:
                    self._session.close()
                finally:
                    self._session = None

    def synthesize(
        self,
        prompt: ChatPrompt,
        temperature: float | None = None,
        *,
        trace_id: str | None = None,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> str:
        """Submit formatted ChatPrompt to Gemini Web and emit TelemetryPort generation span."""
        _ = temperature
        span_name = resolve_llm_generation_span_name(fallback=False)
        formatted_prompt = format_chat_prompt_for_web(prompt)

        with self._telemetry.start_span(span_name, kind=SpanKind.GENERATION) as span:
            span.set_input(prompt.to_dict_list())
            try:
                with self._lock:
                    session = self._get_or_create_session()
                    raw_output = session.send_prompt(formatted_prompt, keep_thread=self.keep_thread)
            except LLMInfrastructureError:
                raise
            except Exception as exc:
                raise LLMInfrastructureError(f"Gemini Web execution failed: {exc}") from exc

            generated_text = raw_output.strip()
            prompt_words = sum(len(m.content.split()) for m in prompt.messages)
            candidate_words = len(generated_text.split())
            span.set_attributes(
                build_genai_attributes(
                    system=_GEMINI_WEB_SYSTEM_NAME,
                    model=_GEMINI_WEB_MODEL_LABEL,
                    prompt_tokens=prompt_words,
                    candidate_tokens=candidate_words,
                    session_id=session_id,
                    user_id=user_id,
                    trace_id=trace_id,
                )
            )
            span.set_output(generated_text)
            return generated_text
