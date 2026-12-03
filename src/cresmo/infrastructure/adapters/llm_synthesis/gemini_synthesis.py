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

from dataclasses import dataclass
from typing import Final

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
    GeminiAdapterConfig,
    GeminiCredentials,
    build_thinking_config,
    execute_with_model_failover,
    generate_content_with_retry,
    is_transient_genai_error,
    resolve_effective_thinking_level,
    resolve_gemini_credential_pool,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool
from cresmo.infrastructure.adapters.telemetry.genai import build_genai_attributes
from cresmo.infrastructure.config import DEFAULT_SYNTHESIS_GEMINI_MODEL

__all__ = ["GeminiLlmSynthesisAdapter"]

logger = structlog.get_logger(__name__)

_GEMINI_ADAPTER_LABEL: Final[str] = "GeminiLlmSynthesisAdapter"
_GENAI_ROLE_MODEL: Final[str] = "model"
_GENAI_ROLE_USER: Final[str] = "user"
_GENAI_SYSTEM_GOOGLE: Final[str] = "google"

_is_transient_genai_error = is_transient_genai_error


@dataclass(frozen=True, slots=True)
class _TraceContext:
    trace_id: str | None = None
    session_id: str | None = None
    user_id: str | None = None


class GeminiLlmSynthesisAdapter(LlmSynthesisPort):
    """Production LLM synthesis adapter with Google Gemini API and injected TelemetryPort.

    Implements LlmSynthesisPort as an Anti-Corruption Layer (ACL), wrapping
    Google GenAI client calls with bounded retries, model failover, thinking_level
    control, and detailed token usage tracking recorded through TelemetryPort.
    """

    def __init__(
        self,
        *,
        config: GeminiAdapterConfig | None = None,
        credentials: GeminiCredentials | None = None,
        telemetry_port: TelemetryPort | None = None,
    ) -> None:
        """Initialize GeminiLlmSynthesisAdapter with config DTO, credentials DTO, and TelemetryPort."""
        resolved_config = config or GeminiAdapterConfig(model=DEFAULT_SYNTHESIS_GEMINI_MODEL)
        self.model = resolved_config.model
        self.fallback_model = resolved_config.fallback_model
        self.max_output_tokens = resolved_config.max_output_tokens
        self.thinking_level = resolved_config.thinking_level
        self.timeout_seconds = resolved_config.timeout_seconds
        self._telemetry: TelemetryPort = telemetry_port or NoOpTelemetryPort()

        pool = resolve_gemini_credential_pool(
            credentials,
            timeout_seconds=resolved_config.timeout_seconds,
            required=True,
        )
        if pool is None:
            raise ValueError("Gemini API credential pool failed to initialize.")
        self._pool: GeminiApiCredentialPool = pool

    def synthesize(
        self,
        prompt: ChatPrompt,
        temperature: float | None = None,
        *,
        trace_id: str | None = None,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> str:
        """Execute text synthesis contract with primary/fallback failover and TelemetryPort."""
        _ = temperature
        trace = _TraceContext(trace_id=trace_id, session_id=session_id, user_id=user_id)
        return execute_with_model_failover(
            primary_model=self.model,
            fallback_model=self.fallback_model,
            adapter_label=_GEMINI_ADAPTER_LABEL,
            operation=lambda target_model, is_fallback: self._run_model_generation(
                model=target_model,
                prompt=prompt,
                trace=trace,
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
        trace: _TraceContext,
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
                    session_id=trace.session_id,
                    user_id=trace.user_id,
                    trace_id=trace.trace_id,
                    max_tokens=self.max_output_tokens,
                    thinking_level=effective_thinking_level,
                    thinking_tokens=thinking_tokens,
                    prompt_name=prompt.prompt_name,
                    prompt_version=prompt.prompt_version,
                )
            )
            span.set_output(response_text)
            return response_text
