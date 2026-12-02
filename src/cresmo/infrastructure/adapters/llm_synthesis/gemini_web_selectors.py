"""DOM selectors, timeouts, and user-agent constants for Gemini Web Playwright driver."""

from __future__ import annotations

from http import HTTPStatus
from typing import Any, Final
from urllib.parse import urlparse

from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile import HostPlatform

MIN_GEMINI_WEB_TIMEOUT_SECONDS: Final[float] = 1.0
GEMINI_WEB_SYSTEM_NAME: Final[str] = "gemini_web"
GEMINI_WEB_MODEL_LABEL: Final[str] = "gemini-web"

STABILITY_POLL_ITERATIONS_MIN: Final[int] = 1
STABILITY_TARGET_COUNT: Final[int] = 3
POLL_INTERVAL_MS: Final[int] = 1000
GOTO_TIMEOUT_MS: Final[int] = 60_000
PROMPT_VISIBLE_TIMEOUT_MS: Final[int] = 15_000
MIN_SEND_RETRY_TIMEOUT_MS: Final[int] = 1_000
MAX_SEND_RETRY_TIMEOUT_MS: Final[int] = 30_000
CLIPBOARD_POLL_INTERVAL_MS: Final[int] = 200
CLIPBOARD_POLL_ATTEMPTS: Final[int] = 10
SCROLL_TIMEOUT_MS: Final[int] = 2_000
CLEANUP_ACTION_TIMEOUT_MS: Final[int] = 3_000
STOP_CHECK_TIMEOUT_MS: Final[int] = 200
COPY_CHECK_TIMEOUT_MS: Final[int] = 500
SIDEBAR_REOPEN_TIMEOUT_MS: Final[int] = 1_500
DELETE_RPC_TIMEOUT_MS: Final[int] = 5_000
DELETE_RPC_URL_FRAGMENT: Final[str] = "batchexecute"
MIN_APP_THREAD_PARTS: Final[int] = 2
MIN_GEM_THREAD_PARTS: Final[int] = 3
MS_PER_SECOND: Final[int] = 1_000
SEND_RETRY_BACKOFF_FACTOR: Final[int] = 2
POST_GOTO_SETTLE_MS: Final[int] = 2_000
PLAYWRIGHT_SLOW_MO_MS: Final[int] = 100
GOOGLE_ACCOUNTS_HOST: Final[str] = "accounts.google.com"

JS_GET_TAG_NAME: Final[str] = "el => el.tagName.toLowerCase()"
JS_CLEAR_CLIPBOARD: Final[str] = "() => navigator.clipboard.writeText('')"
JS_READ_CLIPBOARD: Final[str] = "navigator.clipboard.readText()"
JS_DOM_CLICK: Final[str] = "el => el.click()"
CLIPBOARD_PERMISSIONS: Final[tuple[str, ...]] = ("clipboard-read", "clipboard-write")

USER_AGENTS: Final[dict[HostPlatform, str]] = {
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
DEFAULT_USER_AGENT: Final[str] = USER_AGENTS[HostPlatform.LINUX]

PROMPT_SELECTORS: Final[str] = (
    "div[contenteditable='true'], textarea#prompt-textarea, [role='combobox']"
)
SEND_SELECTORS: Final[tuple[str, ...]] = (
    "button[aria-label*='Send']",
    "button[aria-label*='Enviar']",
    "button.send-button",
    "button[type='submit']",
    "div.send-button-container button",
)
TURN_CONTAINER_SELECTOR: Final[str] = "model-response"
RESPONSE_CONTENT_SELECTORS: Final[str] = (
    "message-content, .message-content, div[class*='message-content']"
)
STOP_GENERATION_SELECTORS: Final[tuple[str, ...]] = (
    "button[aria-label*='Stop']",
    "button[aria-label*='Parar']",
    "button.stop-button",
)
COPY_BUTTON_SELECTORS: Final[tuple[str, ...]] = (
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
PAGE_COPY_BUTTON_SELECTOR: Final[str] = (
    "model-response message-actions copy-button button, message-actions copy-button button"
)
SIGN_IN_SELECTORS: Final[tuple[str, ...]] = (
    "a[href*='ServiceLogin']",
    "a:has-text('Sign in')",
    "a:has-text('Fazer login')",
    "button:has-text('Sign in')",
    "button:has-text('Fazer login')",
)
MENU_SELECTORS: Final[str] = (
    "[data-test-id='side-nav-menu-button'], "
    "button[aria-label*='Main menu' i], "
    "button[aria-label*='Menu principal' i], "
    "button[aria-label*='Menu'], "
    "button[aria-label*='Expand']"
)
CONVERSATION_ACTION_SELECTORS: Final[str] = (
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
SIDEBAR_ACTION_SELECTORS: Final[str] = (
    "[data-test-id='actions-menu-button'] button, "
    "[data-test-id='actions-menu-button'], "
    "button[aria-label*='more options' i]:not([aria-label*='notebook' i]), "
    "button[aria-label*='mais opções' i]:not([aria-label*='notebook' i]), "
    "button[aria-label*='actions' i]:not([aria-label*='notebook' i]), "
    "button[aria-label*='opções' i]:not([aria-label*='notebook' i]), "
    "button[aria-label*='options' i]:not([aria-label*='notebook' i])"
)
DELETE_SELECTORS: Final[str] = (
    "[data-test-id='delete-button']:visible, "
    "[role='menuitem']:has(mat-icon[fonticon='delete']):visible, "
    "[role='menuitem']:has-text('Delete'):visible, "
    "[role='menuitem']:has-text('Excluir'):visible, "
    "gem-popover button:has-text('Delete'):visible, "
    "gem-popover button:has-text('Excluir'):visible"
)
CONFIRM_DELETE_SELECTORS: Final[str] = (
    "[data-test-id='confirm-button']:visible, "
    "button:has-text('Delete'):visible, "
    "button:has-text('Excluir'):visible"
)
DIALOG_SELECTORS: Final[str] = "[role='dialog'], mat-dialog-container, [class*='dialog']"


def build_sidebar_row_selector(thread_path: str) -> str:
    """Build visible sidebar row selector scoped to conversations-list for thread_path."""
    thread_id = thread_path.rsplit("/", 1)[-1]
    return (
        f"conversations-list gem-nav-list-item[data-conversation-id='c_{thread_id}']:visible, "
        f"conversations-list gem-nav-list-item:has(a[href='{thread_path}']):visible, "
        f"conversations-list [data-test-id='conversation']:has(a[href$='{thread_path}']):visible"
    )


def is_delete_rpc_response(response: Any) -> bool:
    """Return True when Playwright response matches Gemini Web batchexecute 200 OK."""
    return DELETE_RPC_URL_FRAGMENT in str(response.url) and int(response.status) == HTTPStatus.OK


def extract_ephemeral_thread_path(url: str) -> str | None:
    """Return canonical conversation path (/app/<id> or /gem/<id>/<thread_id>) or None."""
    parts = [segment for segment in urlparse(url.strip()).path.split("/") if segment]
    if len(parts) >= MIN_APP_THREAD_PARTS and parts[0] == "app":
        return f"/app/{parts[1]}"
    if len(parts) >= MIN_GEM_THREAD_PARTS and parts[0] == "gem":
        return f"/gem/{parts[1]}/{parts[2]}"
    return None
