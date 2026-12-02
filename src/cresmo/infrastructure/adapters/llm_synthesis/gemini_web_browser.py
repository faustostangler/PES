"""Stateless Playwright browser driver for Gemini Web turns (ADR-082, ADR-083)."""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import structlog

from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.domain.value_objects import ChatPrompt
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile import (
    GEMINI_WEB_LOGIN_COMMAND,
    cleanup_stale_profile_locks,
    detect_host_platform,
    inspect_gemini_web_profile,
)
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_selectors import (
    CLEANUP_ACTION_TIMEOUT_MS,
    CLIPBOARD_PERMISSIONS,
    CLIPBOARD_POLL_ATTEMPTS,
    CLIPBOARD_POLL_INTERVAL_MS,
    CONFIRM_DELETE_SELECTORS,
    CONVERSATION_ACTION_SELECTORS,
    COPY_BUTTON_SELECTORS,
    COPY_CHECK_TIMEOUT_MS,
    DEFAULT_USER_AGENT,
    DELETE_RPC_TIMEOUT_MS,
    DELETE_SELECTORS,
    DIALOG_SELECTORS,
    GOOGLE_ACCOUNTS_HOST,
    GOTO_TIMEOUT_MS,
    JS_CLEAR_CLIPBOARD,
    JS_DOM_CLICK,
    JS_GET_TAG_NAME,
    JS_READ_CLIPBOARD,
    MAX_SEND_RETRY_TIMEOUT_MS,
    MENU_SELECTORS,
    MIN_GEMINI_WEB_TIMEOUT_SECONDS,
    MIN_SEND_RETRY_TIMEOUT_MS,
    MS_PER_SECOND,
    PAGE_COPY_BUTTON_SELECTOR,
    PLAYWRIGHT_SLOW_MO_MS,
    POLL_INTERVAL_MS,
    POST_GOTO_SETTLE_MS,
    PROMPT_SELECTORS,
    PROMPT_VISIBLE_TIMEOUT_MS,
    RESPONSE_CONTENT_SELECTORS,
    SCROLL_TIMEOUT_MS,
    SEND_RETRY_BACKOFF_FACTOR,
    SEND_SELECTORS,
    SIDEBAR_ACTION_SELECTORS,
    SIDEBAR_REOPEN_TIMEOUT_MS,
    SIGN_IN_SELECTORS,
    STABILITY_POLL_ITERATIONS_MIN,
    STABILITY_TARGET_COUNT,
    STOP_CHECK_TIMEOUT_MS,
    STOP_GENERATION_SELECTORS,
    TURN_CONTAINER_SELECTOR,
    USER_AGENTS,
    build_sidebar_row_selector,
    extract_ephemeral_thread_path,
    is_delete_rpc_response,
)
from cresmo.infrastructure.config.llm_providers import (
    DEFAULT_GEMINI_WEB_BROWSER_CHANNEL,
    DEFAULT_GEMINI_WEB_TIMEOUT_SECONDS,
    DEFAULT_GEMINI_WEB_URL,
    DEFAULT_GEMINI_WEB_USER_DATA_DIR,
)

__all__ = [
    "MIN_GEMINI_WEB_TIMEOUT_SECONDS",
    "GeminiWebPromptRequest",
    "GeminiWebTransportCallable",
    "build_sidebar_row_selector",
    "click_copy_button",
    "delete_current_thread",
    "execute_web_turn",
    "extract_ephemeral_thread_path",
    "extract_raw_response",
    "find_copy_button",
    "format_chat_prompt_for_web",
    "is_delete_rpc_response",
    "is_generating",
    "is_logged_in",
    "launch_persistent_context",
    "list_response_turns",
    "prepare_clipboard_sentinel",
    "read_turn_prose_text",
    "resolve_thread_actions_button",
    "run_browser_turn",
    "submit_prompt",
    "wait_for_stable_response",
]

logger = structlog.get_logger(__name__)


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


def execute_web_turn(request: GeminiWebPromptRequest) -> str:
    """Execute one isolated Playwright turn after <5ms profile pre-gate (ADR-082)."""
    status = inspect_gemini_web_profile(request.user_data_dir)
    reason = status.diagnostic_reason()
    if reason is not None:
        raise LLMInfrastructureError(reason)

    try:
        from playwright.sync_api import sync_playwright  # ADR-082 lazy optional Playwright
    except ImportError as exc:
        raise LLMInfrastructureError(
            "GeminiWebLlmSynthesisAdapter requires the optional 'playwright' dependency. "
            "Install it with: uv sync --extra web"
        ) from exc

    cleanup_stale_profile_locks(request.user_data_dir)

    with sync_playwright() as playwright:
        context = launch_persistent_context(playwright, request)
        try:
            return run_browser_turn(context, request)
        finally:
            # Guarantee deterministic context close & SQLite cookie flush even on errors.
            context.close()


def launch_persistent_context(playwright: Any, request: GeminiWebPromptRequest) -> Any:
    """Launch persistent Chromium context with optional browser_channel and fallback."""
    resolved_dir = request.user_data_dir.expanduser().resolve()
    user_agent = USER_AGENTS.get(detect_host_platform(), DEFAULT_USER_AGENT)
    launch_kwargs: dict[str, Any] = {
        "user_data_dir": str(resolved_dir),
        "headless": request.headless,
        "slow_mo": PLAYWRIGHT_SLOW_MO_MS,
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
            "gemini_web_channel_fallback",
            channel=request.browser_channel,
            error=str(exc),
        )
        return playwright.chromium.launch_persistent_context(**launch_kwargs)


def run_browser_turn(context: Any, request: GeminiWebPromptRequest) -> str:
    """Navigate, verify auth, submit prompt, stabilize response, and optionally clean thread."""
    page = context.pages[0] if context.pages else context.new_page()
    page.goto(request.url, timeout=GOTO_TIMEOUT_MS)
    page.wait_for_timeout(POST_GOTO_SETTLE_MS)

    if not is_logged_in(page):
        raise LLMInfrastructureError(
            "Google Account session expired or not detected in Gemini Web profile "
            f"'{request.user_data_dir}'. Run '{GEMINI_WEB_LOGIN_COMMAND}' to authenticate."
        )

    prompt_element = page.locator(PROMPT_SELECTORS).first
    prompt_element.wait_for(state="visible", timeout=PROMPT_VISIBLE_TIMEOUT_MS)
    prompt_element.focus()
    prompt_element.fill(request.prompt_text)

    baseline_turn_count = len(list_response_turns(page))
    submit_prompt(
        page,
        prompt_element,
        timeout_seconds=request.timeout_seconds,
        baseline_turn_count=baseline_turn_count,
    )
    captured = wait_for_stable_response(
        context,
        page,
        request.timeout_seconds,
        baseline_turn_count=baseline_turn_count,
    )
    if not request.keep_thread:
        delete_current_thread(page)
    return captured


def submit_prompt(
    page: Any,
    prompt_element: Any,
    *,
    timeout_seconds: float,
    baseline_turn_count: int = 0,
) -> None:
    """Submit prompt via send button or Enter key with bounded deadline until new turn renders."""
    deadline = time.monotonic() + timeout_seconds
    current_timeout = MIN_SEND_RETRY_TIMEOUT_MS
    while True:
        tag_name = str(prompt_element.evaluate(JS_GET_TAG_NAME))
        prompt_value = (
            str(prompt_element.input_value()).strip()
            if tag_name in {"input", "textarea"}
            else str(prompt_element.inner_text()).strip()
        )
        non_empty_turns = [
            turn for turn in list_response_turns(page) if read_turn_prose_text(turn)
        ]
        if not prompt_value or len(non_empty_turns) > baseline_turn_count:
            return

        send_button = None
        for selector in SEND_SELECTORS:
            button = page.locator(selector).first
            if button.is_visible() and button.is_enabled():
                send_button = button
                break

        if send_button is not None:
            send_button.click()
        else:
            prompt_element.focus()
            page.keyboard.press("Enter")

        remaining_ms = int((deadline - time.monotonic()) * MS_PER_SECOND)
        if remaining_ms <= 0:
            raise LLMInfrastructureError(
                f"Gemini Web did not render a response container within {timeout_seconds:.0f}s."
            )

        wait_timeout = min(current_timeout, remaining_ms)
        try:
            page.locator(TURN_CONTAINER_SELECTOR).nth(baseline_turn_count).wait_for(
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
                current_timeout * SEND_RETRY_BACKOFF_FACTOR,
                MAX_SEND_RETRY_TIMEOUT_MS,
            )


def wait_for_stable_response(
    context: Any,
    page: Any,
    timeout_seconds: float,
    *,
    baseline_turn_count: int = 0,
) -> str:
    """Poll new Gemini Web response turn until streaming stops and prose stabilizes."""
    max_polls = max(STABILITY_POLL_ITERATIONS_MIN, int(timeout_seconds))
    last_text = ""
    stable_count = 0
    for _ in range(max_polls):
        turns = list_response_turns(page)
        if len(turns) > baseline_turn_count:
            current_text = read_turn_prose_text(turns[-1])
            if current_text:
                if is_generating(page):
                    stable_count = 0
                    last_text = current_text
                elif current_text == last_text:
                    stable_count += 1
                    if stable_count >= STABILITY_TARGET_COUNT:
                        break
                else:
                    stable_count = 0
                    last_text = current_text
        page.wait_for_timeout(POLL_INTERVAL_MS)

    if not last_text:
        raise LLMInfrastructureError("Failed to capture response from Gemini Web.")

    turns = list_response_turns(page)
    if len(turns) > baseline_turn_count and read_turn_prose_text(turns[-1]):
        return extract_raw_response(context, page, turns[-1])
    return last_text


def extract_raw_response(context: Any, page: Any, turn_element: Any) -> str:
    """Extract raw unrendered Markdown via response copy button, falling back to prose text."""
    try:
        context.grant_permissions(list(CLIPBOARD_PERMISSIONS))
        copy_button = find_copy_button(page, turn_element)
        if copy_button is not None:
            cleared, prior_clipboard = prepare_clipboard_sentinel(page)
            click_copy_button(copy_button)
            for _ in range(CLIPBOARD_POLL_ATTEMPTS):
                page.wait_for_timeout(CLIPBOARD_POLL_INTERVAL_MS)
                clipboard_text = str(page.evaluate(JS_READ_CLIPBOARD)).strip()
                if clipboard_text and (cleared or clipboard_text != prior_clipboard):
                    return clipboard_text
    except Exception as exc:  # noqa: BLE001 - Clipboard failures degrade cleanly to rendered prose
        logger.debug("gemini_web_clipboard_extract_failed", error=str(exc))

    return read_turn_prose_text(turn_element)


def delete_current_thread(page: Any) -> None:
    """Best-effort cleanup of ephemeral Gemini Web chat thread after response capture."""
    thread_path = extract_ephemeral_thread_path(str(page.url))
    if thread_path is None:
        return

    try:
        action_button = resolve_thread_actions_button(page, thread_path)
        if action_button is not None and action_button.is_visible(timeout=COPY_CHECK_TIMEOUT_MS):
            action_button.click(timeout=CLEANUP_ACTION_TIMEOUT_MS)
            delete_option = page.locator(DELETE_SELECTORS).first
            delete_option.wait_for(state="visible", timeout=CLEANUP_ACTION_TIMEOUT_MS)
            delete_option.click(timeout=CLEANUP_ACTION_TIMEOUT_MS)
            confirm_button = page.locator(DIALOG_SELECTORS).locator(CONFIRM_DELETE_SELECTORS).last
            confirm_button.wait_for(state="visible", timeout=CLEANUP_ACTION_TIMEOUT_MS)
            with page.expect_response(is_delete_rpc_response, timeout=DELETE_RPC_TIMEOUT_MS):
                confirm_button.click(timeout=CLEANUP_ACTION_TIMEOUT_MS)
            confirm_button.wait_for(state="hidden", timeout=CLEANUP_ACTION_TIMEOUT_MS)
    except Exception as exc:  # noqa: BLE001 - Thread cleanup failure must not fail synthesis
        logger.warning("gemini_web_thread_delete_failed", error=str(exc))


def resolve_thread_actions_button(page: Any, thread_path: str) -> Any | None:
    """Resolve conversation-scoped actions button without touching pinned notebook rows."""
    conversation_action = page.locator(CONVERSATION_ACTION_SELECTORS).first
    if conversation_action.is_visible(timeout=COPY_CHECK_TIMEOUT_MS):
        return conversation_action

    thread_row = page.locator(build_sidebar_row_selector(thread_path)).first
    if not thread_row.is_visible(timeout=COPY_CHECK_TIMEOUT_MS):
        menu_button = page.locator(MENU_SELECTORS).first
        if menu_button.is_visible(timeout=COPY_CHECK_TIMEOUT_MS):
            menu_button.click(timeout=CLEANUP_ACTION_TIMEOUT_MS)
        if not thread_row.is_visible(timeout=SIDEBAR_REOPEN_TIMEOUT_MS):
            return None

    thread_row.hover(timeout=CLEANUP_ACTION_TIMEOUT_MS)
    action_button = thread_row.locator(SIDEBAR_ACTION_SELECTORS).first
    action_button.wait_for(state="visible", timeout=CLEANUP_ACTION_TIMEOUT_MS)
    return action_button


def find_copy_button(page: Any, turn_element: Any) -> Any | None:
    """Locate response-level copy button inside turn container or fallback page action bar."""
    for selector in COPY_BUTTON_SELECTORS:
        button = turn_element.locator(selector).first
        if button.is_visible(timeout=COPY_CHECK_TIMEOUT_MS):
            return button

    candidate = page.locator(PAGE_COPY_BUTTON_SELECTOR).last
    if candidate.is_visible(timeout=COPY_CHECK_TIMEOUT_MS):
        return candidate
    return None


def prepare_clipboard_sentinel(page: Any) -> tuple[bool, str]:
    """Clear clipboard pre-click to prevent stale reads; return (cleared, prior_text)."""
    try:
        page.evaluate(JS_CLEAR_CLIPBOARD)
        return True, ""
    except Exception as exc:  # noqa: BLE001 - Restricted clipboard writes fall back to sentinel diff
        logger.debug("gemini_web_clipboard_clear_blocked", error=str(exc))
        try:
            prior_text = str(page.evaluate(JS_READ_CLIPBOARD)).strip()
        except Exception as read_exc:  # noqa: BLE001
            logger.debug("gemini_web_clipboard_prior_read_failed", error=str(read_exc))
            prior_text = ""
        return False, prior_text


def click_copy_button(copy_button: Any) -> None:
    """Scroll and click Angular copy button, falling back to DOM click if intercepted."""
    try:
        copy_button.scroll_into_view_if_needed(timeout=SCROLL_TIMEOUT_MS)
    except Exception as exc:  # noqa: BLE001 - Offscreen/detached scroll failure must not block click
        logger.debug("gemini_web_copy_scroll_failed", error=str(exc))
    try:
        copy_button.click(timeout=CLEANUP_ACTION_TIMEOUT_MS)
    except Exception as exc:  # noqa: BLE001 - Material tooltip/ripple can intercept pointer clicks
        logger.debug("gemini_web_copy_pointer_click_intercepted", error=str(exc))
        copy_button.evaluate(JS_DOM_CLICK)


def is_logged_in(page: Any) -> bool:
    """Verify active Google Account session on loaded Gemini Web page."""
    if GOOGLE_ACCOUNTS_HOST in str(page.url):
        return False
    for selector in SIGN_IN_SELECTORS:
        try:
            if page.locator(selector).first.is_visible(timeout=COPY_CHECK_TIMEOUT_MS):
                return False
        except Exception as exc:  # noqa: BLE001 - Playwright locator timeouts vary by page load state
            logger.debug("gemini_web_signin_probe_skipped", selector=selector, error=str(exc))
    return True


def is_generating(page: Any) -> bool:
    """Return True when Gemini Web displays an active Stop streaming button."""
    for selector in STOP_GENERATION_SELECTORS:
        try:
            if page.locator(selector).first.is_visible(timeout=STOP_CHECK_TIMEOUT_MS):
                return True
        except Exception as exc:  # noqa: BLE001 - Stop button vanishes dynamically when generation ends
            logger.debug("gemini_web_stop_probe_skipped", selector=selector, error=str(exc))
    return False


def list_response_turns(page: Any) -> list[Any]:
    """Return ordered assistant turn containers (`model-response` with prose fallback)."""
    turns = list(page.locator(TURN_CONTAINER_SELECTOR).all())
    if turns:
        return turns
    return list(page.locator(RESPONSE_CONTENT_SELECTORS).all())


def read_turn_prose_text(turn_element: Any) -> str:
    """Read rendered prose from `message-content` inside a turn, excluding `model-thoughts`."""
    try:
        prose_nodes = list(turn_element.locator(RESPONSE_CONTENT_SELECTORS).all())
        if prose_nodes:
            prose_text = str(prose_nodes[-1].inner_text()).strip()
            if prose_text:
                return prose_text
    except Exception as exc:  # noqa: BLE001 - Detached/fallback turn elements read inner_text directly
        logger.debug("gemini_web_nested_prose_fallback", error=str(exc))
    return str(turn_element.inner_text()).strip()
