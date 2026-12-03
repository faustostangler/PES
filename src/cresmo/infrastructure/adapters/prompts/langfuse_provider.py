"""Langfuse Prompt Provider Adapter.

Conforms to ADR-014, ADR-017, and ADR-085:
    - When Langfuse is reachable, retrieves versioned prompts from symmetric virtual folders
      (<prompt_set>/<base_slug>) with zero speculative 404 probes.
    - Guaranteed Availability: When Langfuse is offline, unreachable, or fails, falls back
      immediately to the injected JsonPromptProvider with zero pipeline downtime.
    - Tracks active prompt_name and prompt_version on ChatPrompt for generation observation linking.
"""

from __future__ import annotations

from http import HTTPStatus
from typing import Any, Final

import structlog

from cresmo.application.ports import PromptProviderPort
from cresmo.domain.value_objects import (
    DEFAULT_PROMPT_SET_ID,
    ChatMessage,
    ChatPrompt,
    MessageRole,
    PromptKey,
    PromptSetId,
)
from cresmo.infrastructure.adapters.prompts.context_normalizer import (
    DEFAULT_LANGUAGE,
    normalize_prompt_context,
)
from cresmo.infrastructure.config.catalog import DEFAULT_LANGFUSE_PROMPT_LABEL

logger = structlog.get_logger(__name__)

_PROMPT_TYPE_CHAT: Final[str] = "chat"
_LANGFUSE_NAME_PREFIX: Final[str] = "cresmo-"
_SYSTEM_TURN_SEPARATOR: Final[str] = "\n\n"
_KEY_ROLE: Final[str] = "role"
_KEY_CONTENT: Final[str] = "content"
_ROLE_SYSTEM: Final[str] = "system"
_ROLE_USER_ALIASES: Final[tuple[str, ...]] = ("user", "human")
_ROLE_ASSISTANT_ALIASES: Final[tuple[str, ...]] = ("assistant", "model", "ai")


def _get_api_error_type() -> type[Exception]:
    """Resolve Langfuse ApiError lazily per ADR-026/ADR-053."""
    try:
        from langfuse.api.core import ApiError

        return ApiError
    except ImportError:
        return Exception


def _handle_api_error(exc: Any, prompt_name: str, label: str) -> None:
    """Log structured warning for Langfuse API errors."""
    status_code = getattr(exc, "status_code", None)
    if status_code == HTTPStatus.NOT_FOUND:
        logger.warning(
            "[LangfusePromptProvider] Prompt '%s' not found in Langfuse (404). "
            "Create it in Langfuse Cloud or use label='%s'. Using local fallback.",
            prompt_name,
            label,
        )
    else:
        logger.warning(
            "[LangfusePromptProvider] Langfuse API error fetching '%s' (HTTP %s: %s). "
            "Using local fallback.",
            prompt_name,
            status_code,
            getattr(exc, "body", None),
        )


def _extract_prompt_messages(
    compiled_messages: Any,
    *,
    prompt_name: str | None = None,
    prompt_version: int | None = None,
) -> ChatPrompt:
    """Extract ChatPrompt from compiled Langfuse chat messages preserving multi-turn turns."""
    if not isinstance(compiled_messages, list):
        raise TypeError(
            f"Expected compiled_messages to be a list, got {type(compiled_messages).__name__}"
        )

    system_prompt: str | None = None
    messages: list[ChatMessage] = []

    for msg in compiled_messages:
        if isinstance(msg, dict):
            raw_role = str(msg.get(_KEY_ROLE, "")).lower().strip()
            raw_content = msg.get(_KEY_CONTENT)
        elif hasattr(msg, _KEY_ROLE) and hasattr(msg, _KEY_CONTENT):
            raw_role = str(getattr(msg, _KEY_ROLE, "")).lower().strip()
            raw_content = getattr(msg, _KEY_CONTENT, None)
        else:
            continue

        if raw_content is None:
            continue

        content = str(raw_content)

        if raw_role == _ROLE_SYSTEM:
            if system_prompt:
                system_prompt = f"{system_prompt}{_SYSTEM_TURN_SEPARATOR}{content}"
            else:
                system_prompt = content
        elif raw_role in _ROLE_USER_ALIASES:
            messages.append(ChatMessage(role=MessageRole.USER, content=content))
        elif raw_role in _ROLE_ASSISTANT_ALIASES:
            messages.append(ChatMessage(role=MessageRole.ASSISTANT, content=content))
        else:
            messages.append(ChatMessage(role=MessageRole.USER, content=content))

    if not messages and not system_prompt:
        raise ValueError(
            "Langfuse chat prompt must contain at least one valid message or system prompt."
        )

    return ChatPrompt(
        messages=tuple(messages),
        system_prompt=system_prompt,
        prompt_name=prompt_name,
        prompt_version=prompt_version,
    )


def _resolve_prompt_version(prompt_obj: Any) -> int | None:
    """Extract validated integer prompt version from a Langfuse prompt handle."""
    raw_version = getattr(prompt_obj, "version", None)
    if isinstance(raw_version, int) and not isinstance(raw_version, bool) and raw_version >= 1:
        return raw_version
    return None


class LangfusePromptProvider(PromptProviderPort):
    """Hexagonal Adapter providing prompts via Langfuse with guaranteed local fallback."""

    def __init__(
        self,
        langfuse_client: Any | None,
        fallback_provider: PromptProviderPort,
        label: str = DEFAULT_LANGFUSE_PROMPT_LABEL,
    ) -> None:
        """Initialize Langfuse prompt provider.

        Args:
            langfuse_client: Optional active Langfuse client instance.
            fallback_provider: Injected local PromptProviderPort fallback.
            label: Active prompt version label in Langfuse (e.g. 'production', 'staging').
        """
        self._client = langfuse_client
        self._fallback = fallback_provider
        self._label = label

    def resolve_prompt_set(self, prompt_set: PromptSetId) -> PromptSetId:
        """Delegate prompt_set availability check to local manifest-backed fallback."""
        return self._fallback.resolve_prompt_set(prompt_set)

    def _resolve_chat_prompt(
        self,
        prompt_name: str,
        **kwargs: Any,
    ) -> ChatPrompt:
        """Attempt to fetch and compile Chat-Native prompt from Langfuse Cloud."""
        if self._client is None:
            raise RuntimeError("Langfuse client is not initialized")

        try:
            prompt = self._client.get_prompt(
                prompt_name,
                label=self._label,
                type=_PROMPT_TYPE_CHAT,
            )

            if hasattr(prompt, "compile"):
                compiled_messages = prompt.compile(**kwargs)
                return _extract_prompt_messages(
                    compiled_messages,
                    prompt_name=prompt_name,
                    prompt_version=_resolve_prompt_version(prompt),
                )

            raise ValueError(f"Prompt '{prompt_name}' does not implement compile()")
        except Exception as exc:
            api_err_type = _get_api_error_type()
            if isinstance(exc, api_err_type):
                _handle_api_error(exc, prompt_name, self._label)
                raise
            if not isinstance(exc, ValueError):
                logger.warning(
                    "[LangfusePromptProvider] Transient error fetching prompt '%s' (%s: %s).",
                    prompt_name,
                    type(exc).__name__,
                    exc,
                )
            raise

    def _resolve_remote_prompt_name(self, key: PromptKey, prompt_set: PromptSetId) -> str:
        """Resolve exact virtual-folder prompt name from local PromptCatalog (Zero 404)."""
        catalog = getattr(self._fallback, "catalog", None)
        if catalog is not None and key in catalog:
            return str(catalog.resolve(key, prompt_set).langfuse_name)
        return f"{DEFAULT_PROMPT_SET_ID.value}/{_LANGFUSE_NAME_PREFIX}{key.value.replace('_', '-')}"

    def get_prompt(
        self,
        key: PromptKey,
        *,
        prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID,
        **context: Any,
    ) -> ChatPrompt:
        """Dispatch prompt formatting via Langfuse Cloud with strict lazy fallback."""
        if self._client is None:
            return self._fallback.get_prompt(key, prompt_set=prompt_set, **context)

        prompt_name = self._resolve_remote_prompt_name(key, prompt_set)

        try:
            default_language = str(getattr(self._fallback, "default_language", DEFAULT_LANGUAGE))
            normalized_context = normalize_prompt_context(
                key,
                context,
                default_language=default_language,
            )
            return self._resolve_chat_prompt(
                prompt_name=prompt_name,
                **normalized_context,
            )
        except Exception as exc:  # noqa: BLE001 — Resilient fallback to local provider on remote/compilation failure
            logger.warning(
                "[LangfusePromptProvider] Remote fetch failed for prompt key '%s' (%s: %s). "
                "Triggering lazy fallback.",
                key.value,
                type(exc).__name__,
                exc,
            )
            return self._fallback.get_prompt(key, prompt_set=prompt_set, **context)
