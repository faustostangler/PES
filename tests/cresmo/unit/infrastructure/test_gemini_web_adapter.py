"""Hermetic unit tests for stateless GeminiWebLlmSynthesisAdapter (ADR-082 / ADR-083)."""

from __future__ import annotations

import threading
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

import cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis as gemini_web_mod
from cresmo.application.ports import SpanKind, resolve_llm_generation_span_name
from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.domain.value_objects import ChatMessage, ChatPrompt, MessageRole
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (
    GeminiWebAdapterConfig,
    GeminiWebLlmSynthesisAdapter,
    GeminiWebPromptRequest,
    format_chat_prompt_for_web,
)
from tests.doubles.telemetry_fake import InMemoryTelemetryPort


class TestZeroShimContractAndPromptFormatting:
    """Verify complete removal of stateful session API and VO invariants (AC-01)."""

    def test_stateful_session_symbols_and_methods_removed(self) -> None:
        assert not hasattr(gemini_web_mod, "GeminiWebSessionProtocol")
        assert not hasattr(gemini_web_mod, "_PlaywrightGeminiWebSession")

        adapter = GeminiWebLlmSynthesisAdapter()
        assert adapter.config.headless is False
        assert adapter.config.keep_thread is False
        assert not hasattr(adapter, "close")
        assert not hasattr(adapter, "__enter__")
        assert not hasattr(adapter, "__exit__")
        assert not hasattr(adapter, "_get_or_create_session")
        assert not hasattr(adapter, "_session")

        with pytest.raises(TypeError):
            GeminiWebLlmSynthesisAdapter(session=MagicMock())  # type: ignore[call-arg]
        with pytest.raises(TypeError):
            GeminiWebLlmSynthesisAdapter(session_factory=MagicMock())  # type: ignore[call-arg]

    def test_gemini_web_prompt_request_invariants(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError) as exc_prompt:
            GeminiWebPromptRequest(prompt_text="   ", user_data_dir=tmp_path)
        assert str(exc_prompt.value) == "GeminiWebPromptRequest.prompt_text must be non-empty."

        with pytest.raises(ValueError) as exc_url:
            GeminiWebPromptRequest(prompt_text="hello", url="  ", user_data_dir=tmp_path)
        assert str(exc_url.value) == "GeminiWebPromptRequest.url must be non-empty."

        with pytest.raises(ValueError, match="timeout_seconds"):
            GeminiWebPromptRequest(prompt_text="hello", timeout_seconds=0.5, user_data_dir=tmp_path)

        boundary_req = GeminiWebPromptRequest(
            prompt_text="hello", timeout_seconds=1.0, user_data_dir=tmp_path
        )
        assert boundary_req.timeout_seconds == 1.0

    def test_format_chat_prompt_for_web_single_and_multi_turn(self) -> None:
        single = ChatPrompt.single_turn(user_prompt="Clean this text.")
        assert format_chat_prompt_for_web(single) == "Clean this text."

        multi = ChatPrompt(
            system_prompt="System rules.",
            messages=(
                ChatMessage(role=MessageRole.USER, content="Example input"),
                ChatMessage(role=MessageRole.ASSISTANT, content="Example output"),
                ChatMessage(role=MessageRole.USER, content="Real input"),
            ),
        )
        formatted = format_chat_prompt_for_web(multi)
        assert formatted == (
            "System rules.\n\nUSER: Example input\n\nASSISTANT: Example output\n\nUSER: Real input"
        )


class TestStatelessAdapterOrchestration:
    """Verify adapter delegation, thread-safe serialization, error wrapping, and telemetry (AC-08)."""

    def test_adapter_executes_transport_and_records_telemetry(self, tmp_path: Path) -> None:
        captured_requests: list[GeminiWebPromptRequest] = []

        def _transport(req: GeminiWebPromptRequest) -> str:
            captured_requests.append(req)
            return "  Clean web markdown  "

        telemetry = InMemoryTelemetryPort()
        adapter = GeminiWebLlmSynthesisAdapter(
            config=GeminiWebAdapterConfig(
                url="https://gemini.google.com/gem/abc",
                user_data_dir=tmp_path,
                headless=True,
                timeout_seconds=45.0,
                keep_thread=True,
                browser_channel="msedge",
            ),
            telemetry_port=telemetry,
            transport=_transport,
        )

        prompt = ChatPrompt.single_turn(user_prompt="Hello web", system_prompt="Be concise.")
        with patch(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis.resolve_llm_generation_span_name",
            wraps=resolve_llm_generation_span_name,
        ) as mock_span_name:
            output = adapter.synthesize(
                prompt,
                temperature=0.7,
                trace_id="trace-web-1",
                session_id="sess-web-1",
                user_id="user-web-1",
            )
        mock_span_name.assert_called_once_with(fallback=False)

        assert output == "Clean web markdown"
        assert len(captured_requests) == 1
        req = captured_requests[0]
        assert "Be concise." in req.prompt_text
        assert "Hello web" in req.prompt_text
        assert req.url == "https://gemini.google.com/gem/abc"
        assert req.user_data_dir == tmp_path
        assert req.headless is True
        assert req.timeout_seconds == 45.0
        assert req.keep_thread is True
        assert req.browser_channel == "msedge"

        assert len(telemetry.spans) == 1
        span = telemetry.spans[0]
        assert span.name == resolve_llm_generation_span_name(fallback=False)
        assert span.kind is SpanKind.GENERATION
        assert span.inputs == [prompt.to_dict_list()]
        assert span.attributes["gen_ai.system"] == "gemini_web"
        assert span.attributes["gen_ai.request.model"] == "gemini-web"
        assert span.attributes["gen_ai.usage.input_tokens"] == 2
        assert span.attributes["gen_ai.usage.output_tokens"] == 3
        assert span.attributes["langfuse.session.id"] == "sess-web-1"
        assert span.attributes["langfuse.user.id"] == "user-web-1"
        assert span.attributes["cresmo.trace_id"] == "trace-web-1"
        assert span.outputs == ["Clean web markdown"]

    def test_adapter_wraps_non_infra_exception_and_passes_through_infra_error(
        self, tmp_path: Path
    ) -> None:
        root_cause = TimeoutError("Gemini Web response timed out")
        failing_adapter = GeminiWebLlmSynthesisAdapter(
            config=GeminiWebAdapterConfig(user_data_dir=tmp_path),
            transport=lambda _req: (_ for _ in ()).throw(root_cause),
        )
        with pytest.raises(LLMInfrastructureError, match="Gemini Web") as exc_info:
            failing_adapter.synthesize(ChatPrompt.single_turn(user_prompt="Hello"))
        assert exc_info.value.__cause__ is root_cause

        infra_err = LLMInfrastructureError("Profile locked")
        passthrough_adapter = GeminiWebLlmSynthesisAdapter(
            config=GeminiWebAdapterConfig(user_data_dir=tmp_path),
            transport=lambda _req: (_ for _ in ()).throw(infra_err),
        )
        with pytest.raises(LLMInfrastructureError, match="Profile locked") as exc_info_2:
            passthrough_adapter.synthesize(ChatPrompt.single_turn(user_prompt="Hello"))
        assert exc_info_2.value is infra_err

    def test_adapter_serializes_concurrent_synthesize_calls(self, tmp_path: Path) -> None:
        active = 0
        max_active = 0
        counter_lock = threading.Lock()

        def _slow_transport(_req: GeminiWebPromptRequest) -> str:
            nonlocal active, max_active
            with counter_lock:
                active += 1
                max_active = max(max_active, active)
            time.sleep(0.05)
            with counter_lock:
                active -= 1
            return "ok"

        adapter = GeminiWebLlmSynthesisAdapter(
            config=GeminiWebAdapterConfig(user_data_dir=tmp_path),
            transport=_slow_transport,
        )
        prompt = ChatPrompt.single_turn(user_prompt="Concurrent test")

        errors: list[BaseException] = []

        def _worker() -> None:
            try:
                assert adapter.synthesize(prompt) == "ok"
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        t1 = threading.Thread(target=_worker)
        t2 = threading.Thread(target=_worker)
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        assert errors == []
        assert max_active == 1
