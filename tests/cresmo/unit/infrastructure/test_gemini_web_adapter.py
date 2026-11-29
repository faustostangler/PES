"""Hermetic unit tests for GeminiWebLlmSynthesisAdapter (ADR-079)."""

from __future__ import annotations

import builtins
from typing import Any

import pytest

from cresmo.application.ports import SpanKind
from cresmo.domain.exceptions import LLMInfrastructureError
from cresmo.domain.value_objects import ChatMessage, ChatPrompt, MessageRole
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (
    GeminiWebLlmSynthesisAdapter,
    GeminiWebSessionProtocol,
    format_chat_prompt_for_web,
)
from tests.doubles.telemetry_fake import InMemoryTelemetryPort


class _StubWebSession:
    """In-memory stub conforming to GeminiWebSessionProtocol."""

    def __init__(
        self, response: str = "  Web synthesis output  ", error: Exception | None = None
    ) -> None:
        self.response = response
        self.error = error
        self.prompts: list[tuple[str, bool]] = []
        self.closed = False

    def send_prompt(self, prompt_text: str, *, keep_thread: bool = False) -> str:
        self.prompts.append((prompt_text, keep_thread))
        if self.error is not None:
            raise self.error
        return self.response

    def close(self) -> None:
        self.closed = True


def test_format_chat_prompt_for_web_single_and_multi_turn() -> None:
    """Format ChatPrompt with optional system instruction and multi-turn messages."""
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
    assert "System rules." in formatted
    assert "USER: Example input" in formatted
    assert "ASSISTANT: Example output" in formatted
    assert "USER: Real input" in formatted


def test_gemini_web_adapter_executes_session_and_records_telemetry() -> None:
    """Invoke injected session with keep_thread and record TelemetryPort generation span."""
    session = _StubWebSession(response="  Clean web markdown  ")
    telemetry = InMemoryTelemetryPort()
    adapter = GeminiWebLlmSynthesisAdapter(
        session=session,
        keep_thread=True,
        telemetry_port=telemetry,
    )

    prompt = ChatPrompt.single_turn(user_prompt="Hello web", system_prompt="Be concise.")
    output = adapter.synthesize(
        prompt,
        temperature=0.7,
        trace_id="trace-web-1",
        session_id="sess-web-1",
        user_id="user-web-1",
    )

    assert output == "Clean web markdown"
    assert len(session.prompts) == 1
    sent_text, sent_keep_thread = session.prompts[0]
    assert "Be concise." in sent_text
    assert "Hello web" in sent_text
    assert sent_keep_thread is True

    assert len(telemetry.spans) == 1
    span = telemetry.spans[0]
    assert span.kind is SpanKind.GENERATION
    assert span.attributes["gen_ai.system"] == "gemini_web"
    assert span.attributes["gen_ai.request.model"] == "gemini-web"
    assert span.attributes["langfuse.session.id"] == "sess-web-1"
    assert span.attributes["langfuse.user.id"] == "user-web-1"
    assert span.attributes["cresmo.trace_id"] == "trace-web-1"
    assert span.outputs == ["Clean web markdown"]


def test_gemini_web_adapter_lazy_session_factory_reuse_and_close() -> None:
    """Lazily construct session on first synthesize, reuse it, and close safely."""
    created: list[_StubWebSession] = []

    def _factory() -> GeminiWebSessionProtocol:
        stub = _StubWebSession(response="ok")
        created.append(stub)
        return stub

    adapter = GeminiWebLlmSynthesisAdapter(session_factory=_factory)
    assert created == []
    adapter.warmup()
    assert created == []

    prompt = ChatPrompt.single_turn(user_prompt="First")
    assert adapter.synthesize(prompt) == "ok"
    assert adapter.synthesize(prompt) == "ok"
    assert len(created) == 1
    assert len(created[0].prompts) == 2

    adapter.close()
    assert created[0].closed is True
    adapter.close()  # Idempotent when already closed


def test_gemini_web_adapter_context_manager_closes_session() -> None:
    """Support context manager lifecycle for deterministic browser cleanup."""
    session = _StubWebSession(response="ok")
    with GeminiWebLlmSynthesisAdapter(session=session) as adapter:
        assert adapter.synthesize(ChatPrompt.single_turn(user_prompt="Ping")) == "ok"
        assert session.closed is False
    assert session.closed is True


def test_gemini_web_adapter_wraps_session_error_as_llm_infrastructure_error() -> None:
    """Translate arbitrary session exceptions into chained LLMInfrastructureError."""
    root_cause = TimeoutError("Gemini Web response timed out")
    session = _StubWebSession(error=root_cause)
    adapter = GeminiWebLlmSynthesisAdapter(session=session)

    with pytest.raises(LLMInfrastructureError, match="Gemini Web") as exc_info:
        adapter.synthesize(ChatPrompt.single_turn(user_prompt="Hello"))
    assert exc_info.value.__cause__ is root_cause


def test_gemini_web_adapter_missing_playwright_raises_actionable_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Raise LLMInfrastructureError with 'uv sync --extra web' hint when playwright is absent."""
    real_import = builtins.__import__

    def _blocked_playwright_import(
        name: str,
        globals: Any = None,
        locals: Any = None,
        fromlist: Any = (),
        level: int = 0,
    ) -> Any:
        if name == "playwright" or name.startswith("playwright."):
            raise ImportError("No module named 'playwright'")
        return real_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", _blocked_playwright_import)
    adapter = GeminiWebLlmSynthesisAdapter()

    with pytest.raises(LLMInfrastructureError, match=r"uv sync --extra web"):
        adapter.synthesize(ChatPrompt.single_turn(user_prompt="Hello"))
