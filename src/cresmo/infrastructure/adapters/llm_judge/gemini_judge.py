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
    GeminiAdapterConfig,
    GeminiCredentials,
    build_thinking_config,
    execute_with_model_failover,
    generate_content_with_retry,
    resolve_gemini_credential_pool,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool
from cresmo.infrastructure.adapters.prompts.json_provider import JsonPromptProvider
from cresmo.infrastructure.config import (
    DEFAULT_JUDGE_GEMINI_MODEL,
    DEFAULT_JUDGE_PASS_THRESHOLD,
)

logger = structlog.get_logger(__name__)

_GEMINI_PROVIDER_NAME: Final[str] = "gemini"
_GENAI_ROLE_MODEL: Final[str] = "model"
_GENAI_ROLE_USER: Final[str] = "user"
_GEMINI_JUDGE_ADAPTER_LABEL: Final[str] = "GeminiLlmJudgeAdapter"
_JSON_RESPONSE_MIME_TYPE: Final[str] = "application/json"
_EMPTY_JSON_OBJECT_STR: Final[str] = "{}"


class GeminiLlmJudgeAdapter(LlmJudgePort):
    """Quality judge adapter utilizing Google Gemini API with structured outputs."""

    def __init__(
        self,
        *,
        config: GeminiAdapterConfig | None = None,
        credentials: GeminiCredentials | None = None,
        pass_threshold: float = DEFAULT_JUDGE_PASS_THRESHOLD,
        prompt_provider: PromptProviderPort | None = None,
    ) -> None:
        """Initialize the Gemini judge adapter via symmetric config and credentials DTOs."""
        resolved_config = config or GeminiAdapterConfig(model=DEFAULT_JUDGE_GEMINI_MODEL)
        self._model = resolved_config.model
        self._fallback_model = resolved_config.fallback_model
        self._pass_threshold = pass_threshold
        self._thinking_level = resolved_config.thinking_level
        self._max_output_tokens = resolved_config.max_output_tokens
        self._timeout_seconds = resolved_config.timeout_seconds
        self._prompt_provider = prompt_provider or JsonPromptProvider()
        self._pool: GeminiApiCredentialPool | None = resolve_gemini_credential_pool(
            credentials,
            timeout_seconds=resolved_config.timeout_seconds,
            required=False,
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
