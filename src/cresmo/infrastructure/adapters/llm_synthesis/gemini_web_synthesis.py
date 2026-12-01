"""Stateless Playwright-backed Gemini Web adapter implementing LlmSynthesisPort (ADR-082)."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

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
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile import (
    HostPlatform,
    cleanup_stale_profile_locks,
    detect_host_platform,
    inspect_gemini_web_profile,
)
from cresmo.infrastructure.adapters.telemetry.genai import build_genai_attributes
from cresmo.infrastructure.config.llm_providers import (
    DEFAULT_GEMINI_WEB_BROWSER_CHANNEL,
    DEFAULT_GEMINI_WEB_TIMEOUT_SECONDS,
    DEFAULT_GEMINI_WEB_URL,
    DEFAULT_GEMINI_WEB_USER_DATA_DIR,
)

__all__ = [
    "GeminiWebLlmSynthesisAdapter",
    "GeminiWebPromptRequest",
    "GeminiWebTransportCallable",
    "format_chat_prompt_for_web",
]

logger = structlog.get_logger(__name__)

MIN_GEMINI_WEB_TIMEOUT_SECONDS: Final[float] = 1.0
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

_USER_AGENTS: Final[dict[HostPlatform, str]] = {
    HostPlatform.LINUX: (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    HostPlatform.MACOS: (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    HostPlatform.WINDOWS: (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
}
_DEFAULT_USER_AGENT: Final[str] = _USER_AGENTS[HostPlatform.LINUX]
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
_SIGN_IN_SELECTORS: Final[tuple[str, ...]] = (
    "a[href*='ServiceLogin']",
    "a:has-text('Sign in')",
    "a:has-text('Fazer login')",
    "button:has-text('Sign in')",
    "button:has-text('Fazer login')",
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


@dataclass(frozen=True, slots=True)
class GeminiWebPromptRequest:
    """Immutable value object describing one stateless Gemini Web synthesis turn."""

    prompt_text: str
    url: str = DEFAULT_GEMINI_WEB_URL
    user_data_dir: Path = DEFAULT_GEMINI_WEB_USER_DATA_DIR
    headless: bool = False
    timeout_seconds: float = DEFAULT_GEMINI_WEB_TIMEOUT_SECONDS
    keep_thread: bool = False
    browser_channel: str | None = DEFAULT_GEMINI_WEB_BROWSER_CHANNEL

    def __post_init__(self) -> None:
        """Enforce construction-time invariants on prompt payload, target URL, and timeout."""
        if not self.prompt_text.strip():
            raise ValueError("GeminiWebPromptRequest.prompt_text must be non-empty.")
        if not self.url.strip():
            raise ValueError("GeminiWebPromptRequest.url must be non-empty.")
        if self.timeout_seconds < MIN_GEMINI_WEB_TIMEOUT_SECONDS:
            raise ValueError(
                f"GeminiWebPromptRequest.timeout_seconds must be >= {MIN_GEMINI_WEB_TIMEOUT_SECONDS}."
            )


type GeminiWebTransportCallable = Callable[[GeminiWebPromptRequest], str]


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


def _is_logged_in(page: Any) -> bool:
    """Verify active Google Account session on loaded Gemini Web page."""
    if "accounts.google.com" in str(page.url):
        return False
    for selector in _SIGN_IN_SELECTORS:
        try:
            if page.locator(selector).first.is_visible(timeout=500):
                return False
        except Exception:  # noqa: BLE001 - Playwright locator timeouts vary by page load state
            continue
    return True


def _submit_prompt(page: Any, prompt_element: Any, *, timeout_seconds: float) -> None:
    """Submit prompt via send button or Enter key with bounded deadline until response renders."""
    deadline = time.monotonic() + timeout_seconds
    current_timeout = _MIN_SEND_RETRY_TIMEOUT_MS
    while True:
        tag_name = str(prompt_element.evaluate("el => el.tagName.toLowerCase()"))
        val = (
            str(prompt_element.input_value()).strip()
            if tag_name in {"input", "textarea"}
            else str(prompt_element.inner_text()).strip()
        )
        if not val or page.locator(_RESPONSE_SELECTORS).first.is_visible():
            return

        send_button = None
        for selector in _SEND_SELECTORS:
            btn = page.locator(selector).first
            if btn.is_visible() and btn.is_enabled():
                send_button = btn
                break

        if send_button is not None:
            send_button.click()
        else:
            prompt_element.focus()
            page.keyboard.press("Enter")

        remaining_ms = int((deadline - time.monotonic()) * 1000)
        if remaining_ms <= 0:
            raise LLMInfrastructureError(
                f"Gemini Web did not render a response container within {timeout_seconds:.0f}s."
            )

        wait_timeout = min(current_timeout, remaining_ms)
        try:
            page.locator(_RESPONSE_SELECTORS).first.wait_for(state="visible", timeout=wait_timeout)
            return
        except Exception as exc:
            # Exponential backoff while UI renders response node within bounded deadline.
            if time.monotonic() >= deadline:
                raise LLMInfrastructureError(
                    f"Gemini Web prompt submission timed out after {timeout_seconds:.0f}s."
                ) from exc
            current_timeout = min(current_timeout * 2, _MAX_SEND_RETRY_TIMEOUT_MS)


def _extract_raw_response(context: Any, page: Any, response_element: Any) -> str:
    """Extract cleanest markdown/code payload from Gemini Web response container."""
    try:
        code_elem = response_element.locator("code-block, pre, code").first
        if code_elem.is_visible(timeout=500):
            code_text = str(code_elem.inner_text()).strip()
            if len(code_text) > _MIN_EXTRACTED_CODE_LEN:
                return code_text
    except Exception:  # noqa: BLE001
        pass

    try:
        context.grant_permissions(["clipboard-read", "clipboard-write"])
        copy_btn = None
        for selector in _COPY_BUTTON_SELECTORS:
            btn = response_element.locator(selector).first
            if btn.is_visible(timeout=500):
                copy_btn = btn
                break
        if copy_btn is not None:
            copy_btn.click()
            page.wait_for_timeout(500)
            clipboard_text = str(page.evaluate("navigator.clipboard.readText()")).strip()
            if len(clipboard_text) > _MIN_EXTRACTED_CODE_LEN:
                return clipboard_text
    except Exception:  # noqa: BLE001
        pass

    return str(response_element.inner_text()).strip()


def _wait_for_stable_response(context: Any, page: Any, timeout_seconds: float) -> str:
    """Poll Gemini Web response element until text stabilizes across consecutive ticks."""
    max_polls = max(_STABILITY_POLL_ITERATIONS_MIN, int(timeout_seconds))
    last_text = ""
    stable_count = 0
    for _ in range(max_polls):
        responses = [r for r in page.locator(_RESPONSE_SELECTORS).all() if r.inner_text().strip()]
        if responses:
            current_text = str(responses[-1].inner_text()).strip()
            if current_text == last_text:
                stable_count += 1
                if stable_count >= _STABILITY_TARGET_COUNT:
                    break
            else:
                stable_count = 0
                last_text = current_text
        page.wait_for_timeout(_POLL_INTERVAL_MS)

    if not last_text:
        raise LLMInfrastructureError("Failed to capture response from Gemini Web.")

    responses = [r for r in page.locator(_RESPONSE_SELECTORS).all() if r.inner_text().strip()]
    if responses:
        return _extract_raw_response(context, page, responses[-1])
    return last_text


def _delete_current_thread(page: Any) -> None:
    """Best-effort cleanup of ephemeral Gemini Web chat thread after response capture."""
    try:
        menu_btn = page.locator(_MENU_SELECTORS).first
        if menu_btn.is_visible():
            menu_btn.click()
        action_btn = page.locator(_ACTION_SELECTORS).first
        action_btn.wait_for(state="visible", timeout=3000)
        if action_btn.is_visible():
            action_btn.click()
            delete_opt = page.locator(_DELETE_SELECTORS).first
            delete_opt.wait_for(state="visible", timeout=3000)
            delete_opt.click()
            confirm_btn = page.locator(_DIALOG_SELECTORS).locator(_CONFIRM_DELETE_SELECTORS).first
            confirm_btn.wait_for(state="visible", timeout=3000)
            confirm_btn.click()
            confirm_btn.wait_for(state="hidden", timeout=5000)
    except Exception as exc:  # noqa: BLE001 - Thread cleanup failure must not fail synthesis
        logger.warning("Failed to delete Gemini Web thread: %s", exc)


def _run_browser_turn(context: Any, request: GeminiWebPromptRequest) -> str:
    """Navigate, verify auth, submit prompt, stabilize response, and optionally clean thread."""
    page = context.pages[0] if context.pages else context.new_page()
    page.goto(request.url, timeout=_GOTO_TIMEOUT_MS)
    page.wait_for_timeout(2000)

    if not _is_logged_in(page):
        raise LLMInfrastructureError(
            "Google Account session expired or not detected in Gemini Web profile "
            f"'{request.user_data_dir}'. Run 'cresmo login-web' to authenticate."
        )

    prompt_element = page.locator(_PROMPT_SELECTORS).first
    prompt_element.wait_for(state="visible", timeout=_PROMPT_VISIBLE_TIMEOUT_MS)
    prompt_element.focus()
    prompt_element.fill(request.prompt_text)

    _submit_prompt(page, prompt_element, timeout_seconds=request.timeout_seconds)
    captured = _wait_for_stable_response(context, page, request.timeout_seconds)
    if not request.keep_thread:
        _delete_current_thread(page)
    return captured


def _launch_persistent_context(playwright: Any, request: GeminiWebPromptRequest) -> Any:
    """Launch persistent Chromium context with optional browser_channel and fallback."""
    resolved_dir = request.user_data_dir.expanduser().resolve()
    user_agent = _USER_AGENTS.get(detect_host_platform(), _DEFAULT_USER_AGENT)
    launch_kwargs: dict[str, Any] = {
        "user_data_dir": str(resolved_dir),
        "headless": request.headless,
        "slow_mo": 100,
        "user_agent": user_agent,
        "args": ["--disable-blink-features=AutomationControlled"],
        "ignore_default_args": ["--enable-automation"],
    }
    if not request.browser_channel:
        return playwright.chromium.launch_persistent_context(**launch_kwargs)
    try:
        return playwright.chromium.launch_persistent_context(
            channel=request.browser_channel,
            **launch_kwargs,
        )
    except Exception as exc:  # noqa: BLE001 - Channel may be absent; fall back to bundled Chromium
        logger.warning(
            "Playwright channel '%s' failed (%s). Falling back to bundled Chromium.",
            request.browser_channel,
            exc,
        )
        return playwright.chromium.launch_persistent_context(**launch_kwargs)


def _execute_web_turn(request: GeminiWebPromptRequest) -> str:
    """Execute one isolated Playwright turn after <5ms profile pre-gate (ADR-082)."""
    status = inspect_gemini_web_profile(request.user_data_dir)
    reason = status.diagnostic_reason()
    if reason is not None:
        raise LLMInfrastructureError(reason)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise LLMInfrastructureError(
            "GeminiWebLlmSynthesisAdapter requires the optional 'playwright' dependency. "
            "Install it with: uv sync --extra web"
        ) from exc

    cleanup_stale_profile_locks(request.user_data_dir)

    with sync_playwright() as playwright:
        context = _launch_persistent_context(playwright, request)
        try:
            return _run_browser_turn(context, request)
        finally:
            # Guarantee deterministic context close & SQLite cookie flush even on errors.
            context.close()


class GeminiWebLlmSynthesisAdapter(LlmSynthesisPort):
    """Stateless LlmSynthesisPort adapter running scoped Gemini Web browser turns."""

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
        transport: GeminiWebTransportCallable | None = None,
    ) -> None:
        self.url = url
        self.user_data_dir = user_data_dir
        self.headless = headless
        self.timeout_seconds = timeout_seconds
        self.keep_thread = keep_thread
        self.browser_channel = browser_channel
        self._telemetry: TelemetryPort = telemetry_port or NoOpTelemetryPort()
        self._transport: GeminiWebTransportCallable = transport or _execute_web_turn
        self._lock = threading.Lock()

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
        request = GeminiWebPromptRequest(
            prompt_text=formatted_prompt,
            url=self.url,
            user_data_dir=self.user_data_dir,
            headless=self.headless,
            timeout_seconds=self.timeout_seconds,
            keep_thread=self.keep_thread,
            browser_channel=self.browser_channel,
        )

        with self._telemetry.start_span(span_name, kind=SpanKind.GENERATION) as span:
            span.set_input(prompt.to_dict_list())
            try:
                with self._lock:
                    raw_output = self._transport(request)
            except LLMInfrastructureError as exc:
                logger.warning("Gemini Web synthesis failed: %s", exc)
                raise
            except Exception as exc:
                logger.warning("Gemini Web execution failed: %s", exc)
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
