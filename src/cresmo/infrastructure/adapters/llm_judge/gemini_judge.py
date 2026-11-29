"""Gemini LLM-as-a-Judge Adapter for Quality Evaluation.

Conforms to:
    - ADR-029: Unified LlmJudgePort, Decision-Model Evaluators, and Resilient Multi-Provider Adapters
    - SPEC-012: LLM Judge Evaluators, Multi-Provider Adapters, and Langfuse Telemetry
"""

from __future__ import annotations

from typing import Any, Final

import structlog
from google.genai import types

from cresmo.application.ports import PromptProviderPort
from cresmo.application.ports.llm_judge_port import LlmJudgePort
from cresmo.domain.value_objects import (
    ChatPrompt,
    EvaluationContext,
    JudgeEvaluation,
    MessageRole,
)
from cresmo.infrastructure.adapters.llm_judge.criterion_parser import JudgeResponseOutputSchema
from cresmo.infrastructure.adapters.llm_judge.prompt_judge_runner import evaluate_prompt_judge
from cresmo.infrastructure.adapters.llm_providers.gemini_common import (
    build_thinking_config,
    execute_with_model_failover,
    generate_content_with_retry,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool
from cresmo.infrastructure.adapters.prompts.json_provider import JsonPromptProvider
from cresmo.infrastructure.config import (
    DEFAULT_GEMINI_FALLBACK_MODEL,
    DEFAULT_GEMINI_MAX_OUTPUT_TOKENS,
    DEFAULT_GEMINI_THINKING_LEVEL,
    DEFAULT_GEMINI_TIMEOUT_SECONDS,
    DEFAULT_JUDGE_GEMINI_MODEL,
    DEFAULT_JUDGE_PASS_THRESHOLD,
)

logger = structlog.get_logger(__name__)

_GEMINI_PROVIDER_NAME: Final[str] = "gemini"
_GEMINI_MODEL_PREFIX: Final[str] = "gemini:"
_MOCK_CREDENTIAL_KEY: Final[str] = "mock-key"
_API_KEY_LIST_SEPARATOR: Final[str] = ","
_GENAI_ROLE_MODEL: Final[str] = "model"
_GENAI_ROLE_USER: Final[str] = "user"
_GEMINI_JUDGE_ADAPTER_LABEL: Final[str] = "GeminiLlmJudgeAdapter"
_JSON_RESPONSE_MIME_TYPE: Final[str] = "application/json"
_EMPTY_JSON_OBJECT_STR: Final[str] = "{}"


class GeminiLlmJudgeAdapter(LlmJudgePort):
    """Quality judge adapter utilizing Google Gemini API with structured outputs."""

    def __init__(
        self,
        client: Any | None = None,
        api_key: str | None = None,
        model: str = DEFAULT_JUDGE_GEMINI_MODEL,
        fallback_model: str | None = DEFAULT_GEMINI_FALLBACK_MODEL,
        pass_threshold: float = DEFAULT_JUDGE_PASS_THRESHOLD,
        thinking_level: str | None = DEFAULT_GEMINI_THINKING_LEVEL,
        max_output_tokens: int = DEFAULT_GEMINI_MAX_OUTPUT_TOKENS,
        prompt_provider: PromptProviderPort | None = None,
        credential_pool: GeminiApiCredentialPool | None = None,
        api_keys: list[str] | None = None,
        timeout_seconds: float = DEFAULT_GEMINI_TIMEOUT_SECONDS,
    ) -> None:
        """Initialize the Gemini judge adapter.

        Args:
            client: Pre-configured Google GenAI client instance.
            api_key: Google Gemini API key string.
            model: Gemini model name for evaluation.
            fallback_model: Secondary Gemini model name used if primary fails after retries.
            pass_threshold: Minimum score threshold for passing criteria and overall evaluation.
            thinking_level: Reasoning effort level ('minimal', 'low', 'medium', 'high', 'xhigh').
            max_output_tokens: Bounded token ceiling (thinking + JSON output).
            prompt_provider: Optional PromptProviderPort for externalized prompt templates.
            credential_pool: Optional injected GeminiApiCredentialPool for quota rotation.
            api_keys: Optional list of raw API keys to initialize credential pool.
            timeout_seconds: Socket and request timeout in seconds for GenAI HTTP calls.
        """
        # ACL boundary hygiene: strip optional provider routing prefix ("gemini:")
        self._model = model.removeprefix(_GEMINI_MODEL_PREFIX)
        self._fallback_model = (
            fallback_model.removeprefix(_GEMINI_MODEL_PREFIX)
            if fallback_model is not None
            else None
        )
        self._pass_threshold = pass_threshold
        self._thinking_level = thinking_level
        self._max_output_tokens = max_output_tokens
        self._prompt_provider = prompt_provider or JsonPromptProvider()

        # Initialize credential pool if configured
        self._pool: GeminiApiCredentialPool | None = None
        if credential_pool is not None:
            self._pool = credential_pool
        elif api_keys is not None and len(api_keys) > 0:
            self._pool = GeminiApiCredentialPool(keys=api_keys, timeout=timeout_seconds)
        elif client is not None:
            self._pool = GeminiApiCredentialPool(
                keys=[_MOCK_CREDENTIAL_KEY],
                client_factory=lambda _: client,
                timeout=timeout_seconds,
            )
        elif api_key:
            parts = [p.strip() for p in api_key.split(_API_KEY_LIST_SEPARATOR) if p.strip()]
            self._pool = GeminiApiCredentialPool(
                keys=parts if parts else [api_key], timeout=timeout_seconds
            )

    @property
    def client(self) -> Any:
        """Return an active leased Google GenAI client from the credential pool."""
        if self._pool is not None:
            return self._pool.lease()[1]
        raise ValueError(
            "Gemini API key must be provided explicitly via api_key or client. "
            "Bypassing Pydantic Settings via direct os.getenv is prohibited (ADR-026 Rule 9)."
        )

    def _invoke_gemini(self, chat_prompt: ChatPrompt) -> str:
        contents = [
            types.Content(
                role=_GENAI_ROLE_MODEL if m.role == MessageRole.ASSISTANT else _GENAI_ROLE_USER,
                parts=[types.Part.from_text(text=m.content)],
            )
            for m in chat_prompt.messages
        ]
        return execute_with_model_failover(
            primary_model=self._model,
            fallback_model=self._fallback_model,
            adapter_label=_GEMINI_JUDGE_ADAPTER_LABEL,
            operation=lambda target_model, _is_fallback: self._invoke_model(
                model=target_model,
                system_instruction=chat_prompt.system_prompt,
                contents=contents,
            ),
        )

    def evaluate(self, context: EvaluationContext) -> JudgeEvaluation:
        """Evaluate candidate text against raw text across requested criteria."""
        return evaluate_prompt_judge(
            context=context,
            prompt_provider=self._prompt_provider,
            pass_threshold=self._pass_threshold,
            provider_name=_GEMINI_PROVIDER_NAME,
            invoke_llm=self._invoke_gemini,
        )

    @property
    def pass_threshold(self) -> float:
        """Return the minimum score threshold required to pass."""
        return self._pass_threshold

    @property
    def thinking_level(self) -> str | None:
        """Return the configured thinking effort level."""
        return self._thinking_level

    @property
    def max_output_tokens(self) -> int:
        """Return the configured max output tokens ceiling."""
        return self._max_output_tokens

    def _invoke_model(
        self,
        *,
        model: str,
        system_instruction: str | None,
        contents: list[types.Content],
    ) -> str:
        """Build model-specific config and invoke GenAI with credential pool failover."""
        config = types.GenerateContentConfig(
            max_output_tokens=self._max_output_tokens,
            system_instruction=system_instruction,
            response_mime_type=_JSON_RESPONSE_MIME_TYPE,
            response_schema=JudgeResponseOutputSchema,
            thinking_config=build_thinking_config(
                model=model,
                thinking_level=self._thinking_level,
            ),
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )

        def _do_generate(active_client: Any) -> Any:
            return generate_content_with_retry(
                client=active_client,
                model=model,
                contents=contents,
                config=config,
            )

        if self._pool is not None:
            response = self._pool.execute_with_failover(_do_generate)
        else:
            response = _do_generate(self.client)
        return str(response.text or _EMPTY_JSON_OBJECT_STR)

    @property
    def model(self) -> str:
        """Return the model identifier."""
        return self._model

    @property
    def fallback_model(self) -> str | None:
        """Return the secondary fallback model identifier, if configured."""
        return self._fallback_model


__all__ = [
    "GeminiLlmJudgeAdapter",
]
