"""Stateless Playwright-backed Gemini Web adapter implementing LlmSynthesisPort (ADR-082, ADR-083)."""

from __future__ import annotations

import contextlib
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final
from urllib.parse import urlparse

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
    GEMINI_WEB_LOGIN_COMMAND,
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
_STABILITY_POLL_ITERATIONS_MIN: Final[int] = 1
_STABILITY_TARGET_COUNT: Final[int] = 3
_POLL_INTERVAL_MS: Final[int] = 1000
_GOTO_TIMEOUT_MS: Final[int] = 60_000
_PROMPT_VISIBLE_TIMEOUT_MS: Final[int] = 15_000
_MIN_SEND_RETRY_TIMEOUT_MS: Final[int] = 1_000
_MAX_SEND_RETRY_TIMEOUT_MS: Final[int] = 30_000
_CLIPBOARD_POLL_INTERVAL_MS: Final[int] = 200
_CLIPBOARD_POLL_ATTEMPTS: Final[int] = 10
_SCROLL_TIMEOUT_MS: Final[int] = 2_000
_CLEANUP_ACTION_TIMEOUT_MS: Final[int] = 3_000
_STOP_CHECK_TIMEOUT_MS: Final[int] = 200
_COPY_CHECK_TIMEOUT_MS: Final[int] = 500
_SIDEBAR_REOPEN_TIMEOUT_MS: Final[int] = 1_500
_DELETE_RPC_TIMEOUT_MS: Final[int] = 5_000
_DELETE_RPC_URL_FRAGMENT: Final[str] = "batchexecute"
_HTTP_OK_STATUS: Final[int] = 200
_MIN_APP_THREAD_PARTS: Final[int] = 2
_MIN_GEM_THREAD_PARTS: Final[int] = 3
_MS_PER_SECOND: Final[int] = 1_000
_SEND_RETRY_BACKOFF_FACTOR: Final[int] = 2
_POST_GOTO_SETTLE_MS: Final[int] = 2_000
_PLAYWRIGHT_SLOW_MO_MS: Final[int] = 100
_GOOGLE_ACCOUNTS_HOST: Final[str] = "accounts.google.com"
_JS_GET_TAG_NAME: Final[str] = "el => el.tagName.toLowerCase()"
_JS_CLEAR_CLIPBOARD: Final[str] = "() => navigator.clipboard.writeText('')"
_JS_READ_CLIPBOARD: Final[str] = "navigator.clipboard.readText()"
_JS_DOM_CLICK: Final[str] = "el => el.click()"
_CLIPBOARD_PERMISSIONS: Final[tuple[str, ...]] = ("clipboard-read", "clipboard-write")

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
_TURN_CONTAINER_SELECTOR: Final[str] = "model-response"
_RESPONSE_CONTENT_SELECTORS: Final[str] = (
    "message-content, .message-content, div[class*='message-content']"
)
_STOP_GENERATION_SELECTORS: Final[tuple[str, ...]] = (
    "button[aria-label*='Stop']",
    "button[aria-label*='Parar']",
    "button.stop-button",
)
_COPY_BUTTON_SELECTORS: Final[tuple[str, ...]] = (
    "message-actions copy-button button",
    "response-container copy-button button",
    "copy-button gem-icon-button button",
    "copy-button button[aria-label*='Copy']",
    "copy-button button[aria-label*='Copiar']",
    "copy-button button:has(mat-icon[fonticon='copy'])",
    "copy-button button:has(mat-icon[data-mat-icon-name='copy'])",
    "copy-button",
    "message-actions button[aria-label*='Copy']",
    "message-actions button[aria-label*='Copiar']",
    "message-actions button:has(mat-icon[fonticon='content_copy'])",
    "button[data-test-id='copy-button']",
)
_PAGE_COPY_BUTTON_SELECTOR: Final[str] = (
    "model-response message-actions copy-button button, message-actions copy-button button"
)
_SIGN_IN_SELECTORS: Final[tuple[str, ...]] = (
    "a[href*='ServiceLogin']",
    "a:has-text('Sign in')",
    "a:has-text('Fazer login')",
    "button:has-text('Sign in')",
    "button:has-text('Fazer login')",
)
_MENU_SELECTORS: Final[str] = (
    "[data-test-id='side-nav-menu-button'], "
    "button[aria-label*='Main menu' i], "
    "button[aria-label*='Menu principal' i], "
    "button[aria-label*='Menu'], "
    "button[aria-label*='Expand']"
)
_CONVERSATION_ACTION_SELECTORS: Final[str] = (
    "top-bar-actions conversation-actions-icon button, "
    "conversation-actions-icon button, "
    "[data-test-id='conversation-actions-button'], "
    "top-bar-actions button[aria-label*='conversation actions' i], "
    "top-bar-actions button[aria-label*='ações da conversa' i], "
    "top-bar-actions button[aria-label*='opções da conversa' i], "
    "conversation-actions button[aria-label*='actions' i], "
    "conversation-actions button[aria-label*='opções' i], "
    "conversation-actions button[aria-label*='options' i]"
)
_SIDEBAR_ACTION_SELECTORS: Final[str] = (
    "[data-test-id='actions-menu-button'] button, "
    "[data-test-id='actions-menu-button'], "
    "button[aria-label*='more options' i]:not([aria-label*='notebook' i]), "
    "button[aria-label*='mais opções' i]:not([aria-label*='notebook' i]), "
    "button[aria-label*='actions' i]:not([aria-label*='notebook' i]), "
    "button[aria-label*='opções' i]:not([aria-label*='notebook' i]), "
    "button[aria-label*='options' i]:not([aria-label*='notebook' i])"
)
_DELETE_SELECTORS: Final[str] = (
    "[data-test-id='delete-button']:visible, "
    "[role='menuitem']:has(mat-icon[fonticon='delete']):visible, "
    "[role='menuitem']:has-text('Delete'):visible, "
    "[role='menuitem']:has-text('Excluir'):visible, "
    "gem-popover button:has-text('Delete'):visible, "
    "gem-popover button:has-text('Excluir'):visible"
)
_CONFIRM_DELETE_SELECTORS: Final[str] = (
    "[data-test-id='confirm-button']:visible, "
    "button:has-text('Delete'):visible, "
    "button:has-text('Excluir'):visible"
)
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
            f"{message.role.value.upper()}: {message.content.strip()}"
            for message in prompt.messages
            if message.content.strip()
        ]
        if turns:
            parts.append("\n\n".join(turns))

    return "\n\n".join(parts)


def _extract_ephemeral_thread_path(url: str) -> str | None:
    """Return canonical conversation path (/app/<id> or /gem/<id>/<thread_id>) or None."""
    parts = [segment for segment in urlparse(url.strip()).path.split("/") if segment]
    if len(parts) >= _MIN_APP_THREAD_PARTS and parts[0] == "app":
        return f"/app/{parts[1]}"
    if len(parts) >= _MIN_GEM_THREAD_PARTS and parts[0] == "gem":
        return f"/gem/{parts[1]}/{parts[2]}"
    return None


def _list_response_turns(page: Any) -> list[Any]:
    """Return ordered assistant turn containers (`model-response` with prose fallback)."""
    turns = list(page.locator(_TURN_CONTAINER_SELECTOR).all())
    if turns:
        return turns
    return list(page.locator(_RESPONSE_CONTENT_SELECTORS).all())


def _read_turn_prose_text(turn_element: Any) -> str:
    """Read rendered prose from `message-content` inside a turn, excluding `model-thoughts`."""
    try:
        prose_nodes = list(turn_element.locator(_RESPONSE_CONTENT_SELECTORS).all())
        if prose_nodes:
            prose_text = str(prose_nodes[-1].inner_text()).strip()
            if prose_text:
                return prose_text
    except Exception as exc:  # noqa: BLE001 - Detached/fallback turn elements read inner_text directly
        logger.debug("Nested message-content read failed, falling back to turn inner_text: %s", exc)
    return str(turn_element.inner_text()).strip()


def _is_generating(page: Any) -> bool:
    """Return True when Gemini Web displays an active Stop streaming button."""
    for selector in _STOP_GENERATION_SELECTORS:
        try:
            if page.locator(selector).first.is_visible(timeout=_STOP_CHECK_TIMEOUT_MS):
                return True
        except Exception:  # noqa: BLE001 - Stop button vanishes dynamically when generation ends
            continue
    return False


def _is_logged_in(page: Any) -> bool:
    """Verify active Google Account session on loaded Gemini Web page."""
    if _GOOGLE_ACCOUNTS_HOST in str(page.url):
        return False
    for selector in _SIGN_IN_SELECTORS:
        try:
            if page.locator(selector).first.is_visible(timeout=_COPY_CHECK_TIMEOUT_MS):
                return False
        except Exception:  # noqa: BLE001 - Playwright locator timeouts vary by page load state
            continue
    return True


def _submit_prompt(
    page: Any,
    prompt_element: Any,
    *,
    timeout_seconds: float,
    baseline_turn_count: int = 0,
) -> None:
    """Submit prompt via send button or Enter key with bounded deadline until new turn renders."""
    deadline = time.monotonic() + timeout_seconds
    current_timeout = _MIN_SEND_RETRY_TIMEOUT_MS
    while True:
        tag_name = str(prompt_element.evaluate(_JS_GET_TAG_NAME))
        prompt_value = (
            str(prompt_element.input_value()).strip()
            if tag_name in {"input", "textarea"}
            else str(prompt_element.inner_text()).strip()
        )
        non_empty_turns = [
            turn for turn in _list_response_turns(page) if _read_turn_prose_text(turn)
        ]
        if not prompt_value or len(non_empty_turns) > baseline_turn_count:
            return

        send_button = None
        for selector in _SEND_SELECTORS:
            button = page.locator(selector).first
            if button.is_visible() and button.is_enabled():
                send_button = button
                break

        if send_button is not None:
            send_button.click()
        else:
            prompt_element.focus()
            page.keyboard.press("Enter")

        remaining_ms = int((deadline - time.monotonic()) * _MS_PER_SECOND)
        if remaining_ms <= 0:
            raise LLMInfrastructureError(
                f"Gemini Web did not render a response container within {timeout_seconds:.0f}s."
            )

        wait_timeout = min(current_timeout, remaining_ms)
        try:
            page.locator(_TURN_CONTAINER_SELECTOR).nth(baseline_turn_count).wait_for(
                state="visible",
                timeout=wait_timeout,
            )
            return
        except Exception as exc:
            # Exponential backoff while UI renders response node within bounded deadline.
            if time.monotonic() >= deadline:
                raise LLMInfrastructureError(
                    f"Gemini Web prompt submission timed out after {timeout_seconds:.0f}s."
                ) from exc
            current_timeout = min(
                current_timeout * _SEND_RETRY_BACKOFF_FACTOR,
                _MAX_SEND_RETRY_TIMEOUT_MS,
            )


def _find_copy_button(page: Any, turn_element: Any) -> Any | None:
    """Locate response-level copy button inside turn container or fallback page action bar."""
    for selector in _COPY_BUTTON_SELECTORS:
        button = turn_element.locator(selector).first
        if button.is_visible(timeout=_COPY_CHECK_TIMEOUT_MS):
            return button

    candidate = page.locator(_PAGE_COPY_BUTTON_SELECTOR).last
    if candidate.is_visible(timeout=_COPY_CHECK_TIMEOUT_MS):
        return candidate
    return None


def _prepare_clipboard_sentinel(page: Any) -> tuple[bool, str]:
    """Clear clipboard pre-click to prevent stale reads; return (cleared, prior_text)."""
    try:
        page.evaluate(_JS_CLEAR_CLIPBOARD)
        return True, ""
    except Exception as exc:  # noqa: BLE001 - Restricted clipboard writes fall back to sentinel diff
        logger.debug("Clipboard clear blocked, falling back to prior sentinel diff: %s", exc)
        try:
            prior_text = str(page.evaluate(_JS_READ_CLIPBOARD)).strip()
        except Exception as read_exc:  # noqa: BLE001
            logger.debug("Prior clipboard read also failed: %s", read_exc)
            prior_text = ""
        return False, prior_text


def _click_copy_button(copy_button: Any) -> None:
    """Scroll and click Angular copy button, falling back to DOM click if intercepted."""
    with contextlib.suppress(Exception):
        copy_button.scroll_into_view_if_needed(timeout=_SCROLL_TIMEOUT_MS)
    try:
        copy_button.click(timeout=_CLEANUP_ACTION_TIMEOUT_MS)
    except Exception as exc:  # noqa: BLE001 - Material tooltip/ripple can intercept pointer clicks
        logger.debug("Pointer click intercepted on copy button, falling back to DOM click: %s", exc)
        copy_button.evaluate(_JS_DOM_CLICK)


def _extract_raw_response(context: Any, page: Any, turn_element: Any) -> str:
    """Extract raw unrendered Markdown via response copy button, falling back to prose text."""
    try:
        context.grant_permissions(list(_CLIPBOARD_PERMISSIONS))
        copy_button = _find_copy_button(page, turn_element)
        if copy_button is not None:
            cleared, prior_clipboard = _prepare_clipboard_sentinel(page)
            _click_copy_button(copy_button)
            for _ in range(_CLIPBOARD_POLL_ATTEMPTS):
                page.wait_for_timeout(_CLIPBOARD_POLL_INTERVAL_MS)
                clipboard_text = str(page.evaluate(_JS_READ_CLIPBOARD)).strip()
                if clipboard_text and (cleared or clipboard_text != prior_clipboard):
                    return clipboard_text
    except Exception as exc:  # noqa: BLE001 - Clipboard failures degrade cleanly to rendered prose
        logger.debug("Gemini Web clipboard extraction failed, falling back to prose: %s", exc)

    return _read_turn_prose_text(turn_element)


def _wait_for_stable_response(
    context: Any,
    page: Any,
    timeout_seconds: float,
    *,
    baseline_turn_count: int = 0,
) -> str:
    """Poll new Gemini Web response turn until streaming stops and prose stabilizes."""
    max_polls = max(_STABILITY_POLL_ITERATIONS_MIN, int(timeout_seconds))
    last_text = ""
    stable_count = 0
    for _ in range(max_polls):
        turns = _list_response_turns(page)
        if len(turns) > baseline_turn_count:
            current_text = _read_turn_prose_text(turns[-1])
            if current_text:
                if _is_generating(page):
                    stable_count = 0
                    last_text = current_text
                elif current_text == last_text:
                    stable_count += 1
                    if stable_count >= _STABILITY_TARGET_COUNT:
                        break
                else:
                    stable_count = 0
                    last_text = current_text
        page.wait_for_timeout(_POLL_INTERVAL_MS)

    if not last_text:
        raise LLMInfrastructureError("Failed to capture response from Gemini Web.")

    turns = _list_response_turns(page)
    if len(turns) > baseline_turn_count and _read_turn_prose_text(turns[-1]):
        return _extract_raw_response(context, page, turns[-1])
    return last_text


def _build_sidebar_row_selector(thread_path: str) -> str:
    """Build visible sidebar row selector scoped to conversations-list for thread_path."""
    thread_id = thread_path.rsplit("/", 1)[-1]
    return (
        f"conversations-list gem-nav-list-item[data-conversation-id='c_{thread_id}']:visible, "
        f"conversations-list gem-nav-list-item:has(a[href='{thread_path}']):visible, "
        f"conversations-list [data-test-id='conversation']:has(a[href$='{thread_path}']):visible"
    )


def _is_delete_rpc_response(response: Any) -> bool:
    """Return True when Playwright response matches Gemini Web batchexecute 200 OK."""
    return _DELETE_RPC_URL_FRAGMENT in str(response.url) and int(response.status) == _HTTP_OK_STATUS


def _resolve_thread_actions_button(page: Any, thread_path: str) -> Any | None:
    """Resolve conversation-scoped actions button without touching pinned notebook rows."""
    conversation_action = page.locator(_CONVERSATION_ACTION_SELECTORS).first
    if conversation_action.is_visible(timeout=_COPY_CHECK_TIMEOUT_MS):
        return conversation_action

    thread_row = page.locator(_build_sidebar_row_selector(thread_path)).first
    if not thread_row.is_visible(timeout=_COPY_CHECK_TIMEOUT_MS):
        menu_button = page.locator(_MENU_SELECTORS).first
        if menu_button.is_visible(timeout=_COPY_CHECK_TIMEOUT_MS):
            menu_button.click(timeout=_CLEANUP_ACTION_TIMEOUT_MS)
        if not thread_row.is_visible(timeout=_SIDEBAR_REOPEN_TIMEOUT_MS):
            return None

    thread_row.hover(timeout=_CLEANUP_ACTION_TIMEOUT_MS)
    action_button = thread_row.locator(_SIDEBAR_ACTION_SELECTORS).first
    action_button.wait_for(state="visible", timeout=_CLEANUP_ACTION_TIMEOUT_MS)
    return action_button


def _delete_current_thread(page: Any) -> None:
    """Best-effort cleanup of ephemeral Gemini Web chat thread after response capture."""
    thread_path = _extract_ephemeral_thread_path(str(page.url))
    if thread_path is None:
        return

    try:
        action_button = _resolve_thread_actions_button(page, thread_path)
        if action_button is not None and action_button.is_visible(timeout=_COPY_CHECK_TIMEOUT_MS):
            action_button.click(timeout=_CLEANUP_ACTION_TIMEOUT_MS)
            delete_option = page.locator(_DELETE_SELECTORS).first
            delete_option.wait_for(state="visible", timeout=_CLEANUP_ACTION_TIMEOUT_MS)
            delete_option.click(timeout=_CLEANUP_ACTION_TIMEOUT_MS)
            confirm_button = page.locator(_DIALOG_SELECTORS).locator(_CONFIRM_DELETE_SELECTORS).last
            confirm_button.wait_for(state="visible", timeout=_CLEANUP_ACTION_TIMEOUT_MS)
            with page.expect_response(_is_delete_rpc_response, timeout=_DELETE_RPC_TIMEOUT_MS):
                confirm_button.click(timeout=_CLEANUP_ACTION_TIMEOUT_MS)
            confirm_button.wait_for(state="hidden", timeout=_CLEANUP_ACTION_TIMEOUT_MS)
    except Exception as exc:  # noqa: BLE001 - Thread cleanup failure must not fail synthesis
        logger.warning("Failed to delete Gemini Web thread: %s", exc)


def _run_browser_turn(context: Any, request: GeminiWebPromptRequest) -> str:
    """Navigate, verify auth, submit prompt, stabilize response, and optionally clean thread."""
    page = context.pages[0] if context.pages else context.new_page()
    page.goto(request.url, timeout=_GOTO_TIMEOUT_MS)
    page.wait_for_timeout(_POST_GOTO_SETTLE_MS)

    if not _is_logged_in(page):
        raise LLMInfrastructureError(
            "Google Account session expired or not detected in Gemini Web profile "
            f"'{request.user_data_dir}'. Run '{GEMINI_WEB_LOGIN_COMMAND}' to authenticate."
        )

    prompt_element = page.locator(_PROMPT_SELECTORS).first
    prompt_element.wait_for(state="visible", timeout=_PROMPT_VISIBLE_TIMEOUT_MS)
    prompt_element.focus()
    prompt_element.fill(request.prompt_text)

    baseline_turn_count = len(_list_response_turns(page))
    _submit_prompt(
        page,
        prompt_element,
        timeout_seconds=request.timeout_seconds,
        baseline_turn_count=baseline_turn_count,
    )
    captured = _wait_for_stable_response(
        context,
        page,
        request.timeout_seconds,
        baseline_turn_count=baseline_turn_count,
    )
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
        "slow_mo": _PLAYWRIGHT_SLOW_MO_MS,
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
            prompt_words = sum(len(message.content.split()) for message in prompt.messages)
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
