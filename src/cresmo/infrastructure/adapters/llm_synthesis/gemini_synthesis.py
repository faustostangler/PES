"""Production LLM adapter integrating Google Gemini API with injected Hexagonal TelemetryPort.

Adheres to EVAL-001 rubrics and ADR-070 unified telemetry standards, capturing
generation spans, trace IDs, latency, token counts, thinking telemetry, and structured I/O
through TelemetryPort. Acts as an Anti-Corruption Layer (ACL) shielding the domain core
from vendor-specific types and transient HTTP 429/503 network anomalies.

Conforms to:
    - ADR-001: Modular Monolith Domain Integrity
    - ADR-003: PES Production Architecture & Telemetry
    - ADR-065: Hierarchical Stage-Scoped Telemetry Nomenclature
    - ADR-070: Unified Hexagonal Telemetry Port & Typed Span Handle
    - EVAL-001: LLM Synthesis Evaluation Rubrics
"""

from __future__ import annotations

from typing import Any, Final

import structlog
from google.genai import types

from cresmo.application.ports import (
    LlmSynthesisPort,
    NoOpTelemetryPort,
    SpanKind,
    TelemetryPort,
    resolve_llm_generation_span_name,
)
from cresmo.domain.value_objects import ChatPrompt, MessageRole
from cresmo.infrastructure.adapters.llm_providers.gemini_common import (
    build_thinking_config,
    execute_with_model_failover,
    generate_content_with_retry,
    is_transient_genai_error,
    resolve_effective_thinking_level,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool
from cresmo.infrastructure.adapters.telemetry.genai import build_genai_attributes
from cresmo.infrastructure.config import (
    DEFAULT_GEMINI_FALLBACK_MODEL,
    DEFAULT_GEMINI_MAX_OUTPUT_TOKENS,
    DEFAULT_GEMINI_THINKING_LEVEL,
    DEFAULT_GEMINI_TIMEOUT_SECONDS,
    DEFAULT_SYNTHESIS_GEMINI_MODEL,
)

__all__ = ["GeminiLlmSynthesisAdapter"]

logger = structlog.get_logger(__name__)

_GEMINI_MODEL_PREFIX: Final[str] = "gemini:"
_MOCK_CREDENTIAL_KEY: Final[str] = "mock-key"
_API_KEY_LIST_SEPARATOR: Final[str] = ","
_GEMINI_ADAPTER_LABEL: Final[str] = "GeminiLlmSynthesisAdapter"
_GENAI_ROLE_MODEL: Final[str] = "model"
_GENAI_ROLE_USER: Final[str] = "user"
_GENAI_SYSTEM_GOOGLE: Final[str] = "google"

_is_transient_genai_error = is_transient_genai_error


class GeminiLlmSynthesisAdapter(LlmSynthesisPort):
    """Production LLM synthesis adapter with Google Gemini API and injected TelemetryPort.

    Implements LlmSynthesisPort as an Anti-Corruption Layer (ACL), wrapping
    Google GenAI client calls with bounded retries, model failover, thinking_level
    control, and detailed token usage tracking recorded through TelemetryPort.

    Attributes:
        model_name: Primary Gemini model variant.
        fallback_model_name: Optional secondary model variant used if primary fails.
        max_output_tokens: Bounded token ceiling for model generation.
        thinking_level: Reasoning effort level applied to Gemini/Gemma generations.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model_name: str = DEFAULT_SYNTHESIS_GEMINI_MODEL,
        fallback_model_name: str | None = DEFAULT_GEMINI_FALLBACK_MODEL,
        max_output_tokens: int = DEFAULT_GEMINI_MAX_OUTPUT_TOKENS,
        thinking_level: str | None = DEFAULT_GEMINI_THINKING_LEVEL,
        genai_client: Any | None = None,
        telemetry_port: TelemetryPort | None = None,
        credential_pool: GeminiApiCredentialPool | None = None,
        api_keys: list[str] | None = None,
        timeout_seconds: float = DEFAULT_GEMINI_TIMEOUT_SECONDS,
    ) -> None:
        """Initialize GeminiLlmSynthesisAdapter with model configuration and injected TelemetryPort.

        Args:
            api_key: Optional Gemini API key string. If None, SDK looks for GEMINI_API_KEY env.
            model_name: Default Gemini model variant for pipeline stages.
            fallback_model_name: Secondary model variant if primary hits demand spikes or fails.
            max_output_tokens: Maximum token output limit (thinking + response) per generation.
            thinking_level: Reasoning effort level ('minimal', 'low', 'medium', 'high', 'xhigh').
            genai_client: Optional injected GenAI client for testing.
            telemetry_port: Optional injected Hexagonal TelemetryPort (defaults to NoOpTelemetryPort).
            credential_pool: Optional injected GeminiApiCredentialPool for quota rotation.
            api_keys: Optional list of raw API keys to initialize credential pool.
            timeout_seconds: Socket and request timeout in seconds for GenAI HTTP calls.
        """
        # ACL boundary hygiene: strip optional provider routing prefix ("gemini:")
        self.model_name = model_name.removeprefix(_GEMINI_MODEL_PREFIX)
        self.fallback_model_name = (
            fallback_model_name.removeprefix(_GEMINI_MODEL_PREFIX)
            if fallback_model_name is not None
            else None
        )
        self.max_output_tokens = max_output_tokens
        self.thinking_level = thinking_level
        self.timeout_seconds = timeout_seconds
        self._telemetry: TelemetryPort = telemetry_port or NoOpTelemetryPort()

        if credential_pool is not None:
            self._pool = credential_pool
        elif api_keys is not None and len(api_keys) > 0:
            self._pool = GeminiApiCredentialPool(keys=api_keys, timeout=timeout_seconds)
        elif genai_client is not None:
            self._pool = GeminiApiCredentialPool(
                keys=[_MOCK_CREDENTIAL_KEY],
                client_factory=lambda _: genai_client,
                timeout=timeout_seconds,
            )
        else:
            raw = api_key or ""
            parts = [p.strip() for p in raw.split(_API_KEY_LIST_SEPARATOR) if p.strip()]
            if not parts:
                raise ValueError(
                    "Gemini API key must be provided explicitly via api_key, api_keys, credential_pool, or genai_client."
                )
            self._pool = GeminiApiCredentialPool(keys=parts, timeout=timeout_seconds)

    def synthesize(
        self,
        prompt: ChatPrompt,
        temperature: float | None = None,
        *,
        trace_id: str | None = None,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> str:
        """Execute text synthesis contract with primary/fallback failover and TelemetryPort.

        Args:
            prompt: Domain ChatPrompt containing sequential messages and optional system instruction.
            temperature: Deprecated for Gemini 3.5+/4 (ignored; kept for port LSP parity).
            trace_id: Optional trace ID (e.g. ContentId).
            session_id: Pipeline session identifier.
            user_id: Operator or channel identifier.

        Returns:
            Generated response text.
        """
        _ = temperature
        return execute_with_model_failover(
            primary_model=self.model_name,
            fallback_model=self.fallback_model_name,
            adapter_label=_GEMINI_ADAPTER_LABEL,
            operation=lambda target_model, is_fallback: self._run_model_generation(
                model=target_model,
                prompt=prompt,
                trace_id=trace_id,
                session_id=session_id,
                user_id=user_id,
                fallback=is_fallback,
            ),
        )

    def _build_generation_config(
        self,
        model: str,
        system_prompt: str | None,
    ) -> types.GenerateContentConfig:
        """Construct GenerateContentConfig without deprecated sampling parameters."""
        return types.GenerateContentConfig(
            max_output_tokens=self.max_output_tokens,
            system_instruction=system_prompt,
            thinking_config=build_thinking_config(model=model, thinking_level=self.thinking_level),
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )

    def _run_model_generation(
        self,
        *,
        model: str,
        prompt: ChatPrompt,
        trace_id: str | None,
        session_id: str | None,
        user_id: str | None,
        fallback: bool = False,
    ) -> str:
        """Build GenAI request, invoke credential pool with failover, and record generation span."""
        span_name = resolve_llm_generation_span_name(fallback=fallback)
        requested_thinking_level = self.thinking_level
        contents = [
            types.Content(
                role=_GENAI_ROLE_MODEL if msg.role == MessageRole.ASSISTANT else _GENAI_ROLE_USER,
                parts=[types.Part.from_text(text=msg.content)],
            )
            for msg in prompt.messages
        ]
        config = self._build_generation_config(
            model=model,
            system_prompt=prompt.system_prompt,
        )

        with self._telemetry.start_span(span_name, kind=SpanKind.GENERATION) as span:
            span.set_input(prompt.to_dict_list())
            response = self._pool.execute_with_failover(
                lambda client: generate_content_with_retry(
                    client=client,
                    model=model,
                    contents=contents,
                    config=config,
                )
            )
            response_text = response.text or ""

            usage_meta = getattr(response, "usage_metadata", None)
            total_prompt_words = sum(len(m.content.split()) for m in prompt.messages)
            prompt_tokens = getattr(usage_meta, "prompt_token_count", 0) or total_prompt_words
            candidate_tokens = getattr(usage_meta, "candidates_token_count", 0) or len(
                response_text.split()
            )
            raw_thoughts_tokens = getattr(usage_meta, "thoughts_token_count", None)
            thinking_tokens = raw_thoughts_tokens if isinstance(raw_thoughts_tokens, int) else None
            effective_thinking_level = resolve_effective_thinking_level(
                model=model,
                thinking_level=requested_thinking_level,
            )

            span.set_attributes(
                build_genai_attributes(
                    system=_GENAI_SYSTEM_GOOGLE,
                    model=model,
                    prompt_tokens=prompt_tokens,
                    candidate_tokens=candidate_tokens,
                    session_id=session_id,
                    user_id=user_id,
                    trace_id=trace_id,
                    max_tokens=self.max_output_tokens,
                    thinking_level=effective_thinking_level,
                    thinking_tokens=thinking_tokens,
                )
            )
            span.set_output(response_text)
            return response_text
