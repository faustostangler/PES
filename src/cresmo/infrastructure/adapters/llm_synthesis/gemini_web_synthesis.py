"""Stateless Playwright-backed Gemini Web adapter implementing LlmSynthesisPort (ADR-082, ADR-083)."""

from __future__ import annotations

import threading
from dataclasses import dataclass
from pathlib import Path

from cresmo.application.ports import (
    LlmSynthesisPort,
    NoOpTelemetryPort,
    SpanKind,
    TelemetryPort,
    resolve_llm_generation_span_name,
)
from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.domain.value_objects import ChatPrompt
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_browser import (
    MIN_GEMINI_WEB_TIMEOUT_SECONDS,
    GeminiWebPromptRequest,
    GeminiWebTransportCallable,
    execute_web_turn,
    format_chat_prompt_for_web,
)
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_selectors import (
    GEMINI_WEB_MODEL_LABEL,
    GEMINI_WEB_SYSTEM_NAME,
)
from cresmo.infrastructure.adapters.telemetry.genai import build_genai_attributes
from cresmo.infrastructure.config.llm_providers import (
    DEFAULT_GEMINI_WEB_BROWSER_CHANNEL,
    DEFAULT_GEMINI_WEB_TIMEOUT_SECONDS,
    DEFAULT_GEMINI_WEB_URL,
    DEFAULT_GEMINI_WEB_USER_DATA_DIR,
)

__all__ = [
    "MIN_GEMINI_WEB_TIMEOUT_SECONDS",
    "GeminiWebAdapterConfig",
    "GeminiWebLlmSynthesisAdapter",
    "GeminiWebPromptRequest",
    "GeminiWebTransportCallable",
    "format_chat_prompt_for_web",
]


@dataclass(frozen=True, slots=True)
class GeminiWebAdapterConfig:
    """Immutable configuration parameter object for GeminiWebLlmSynthesisAdapter."""

    url: str = DEFAULT_GEMINI_WEB_URL
    user_data_dir: Path = DEFAULT_GEMINI_WEB_USER_DATA_DIR
    headless: bool = False
    timeout_seconds: float = DEFAULT_GEMINI_WEB_TIMEOUT_SECONDS
    keep_thread: bool = False
    browser_channel: str | None = DEFAULT_GEMINI_WEB_BROWSER_CHANNEL


class GeminiWebLlmSynthesisAdapter(LlmSynthesisPort):
    """Stateless LlmSynthesisPort adapter running scoped Gemini Web browser turns."""

    def __init__(
        self,
        *,
        config: GeminiWebAdapterConfig | None = None,
        telemetry_port: TelemetryPort | None = None,
        transport: GeminiWebTransportCallable | None = None,
    ) -> None:
        self.config = config or GeminiWebAdapterConfig()
        self._telemetry: TelemetryPort = telemetry_port or NoOpTelemetryPort()
        self._transport: GeminiWebTransportCallable = transport or execute_web_turn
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
            url=self.config.url,
            user_data_dir=self.config.user_data_dir,
            headless=self.config.headless,
            timeout_seconds=self.config.timeout_seconds,
            keep_thread=self.config.keep_thread,
            browser_channel=self.config.browser_channel,
        )

        with self._telemetry.start_span(span_name, kind=SpanKind.GENERATION) as span:
            span.set_input(prompt.to_dict_list())
            try:
                with self._lock:
                    raw_output = self._transport(request)
            except LLMInfrastructureError:
                raise
            except Exception as exc:
                raise LLMInfrastructureError(f"Gemini Web execution failed: {exc}") from exc

            generated_text = raw_output.strip()
            prompt_words = sum(len(message.content.split()) for message in prompt.messages)
            candidate_words = len(generated_text.split())
            span.set_attributes(
                build_genai_attributes(
                    system=GEMINI_WEB_SYSTEM_NAME,
                    model=GEMINI_WEB_MODEL_LABEL,
                    prompt_tokens=prompt_words,
                    candidate_tokens=candidate_words,
                    session_id=session_id,
                    user_id=user_id,
                    trace_id=trace_id,
                    prompt_name=prompt.prompt_name,
                    prompt_version=prompt.prompt_version,
                )
            )
            span.set_output(generated_text)
            return generated_text
