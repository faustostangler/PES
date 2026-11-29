"""Hermetic unit tests for FallbackLlmSynthesisAdapter and FallbackLlmJudgeAdapter (ADR-079)."""

from __future__ import annotations

from unittest.mock import MagicMock, call, patch

import pytest

from cresmo.application.ports import LlmJudgePort, LlmSynthesisPort
from cresmo.domain.value_objects import (
    ChatPrompt,
    CriterionScore,
    EvaluationContext,
    JudgeCriterion,
    JudgeEvaluation,
)
from cresmo.infrastructure.adapters.llm_judge.fallback_judge import FallbackLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_synthesis.fallback_synthesis import (
    FallbackLlmSynthesisAdapter,
)


class _PrimaryStub(LlmSynthesisPort):
    def warmup(self) -> None:
        return None

    def synthesize(
        self,
        prompt: ChatPrompt,
        temperature: float | None = None,
        *,
        trace_id: str | None = None,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> str:
        raise RuntimeError("primary down")


class _SecondaryStub(LlmSynthesisPort):
    def warmup(self) -> None:
        return None

    def synthesize(
        self,
        prompt: ChatPrompt,
        temperature: float | None = None,
        *,
        trace_id: str | None = None,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> str:
        raise ConnectionError("secondary down")


class _TertiaryStub(LlmSynthesisPort):
    def warmup(self) -> None:
        return None

    def synthesize(
        self,
        prompt: ChatPrompt,
        temperature: float | None = None,
        *,
        trace_id: str | None = None,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> str:
        return "tertiary stub ok"


class _PrimaryJudgeStub(LlmJudgePort):
    def evaluate(self, context: EvaluationContext) -> JudgeEvaluation:
        raise RuntimeError("gemini 429")


class _SecondaryJudgeStub(LlmJudgePort):
    def evaluate(self, context: EvaluationContext) -> JudgeEvaluation:
        raise ConnectionError("typesafe offline")


class _TertiaryJudgeStub(LlmJudgePort):
    def evaluate(self, context: EvaluationContext) -> JudgeEvaluation:
        return _sample_evaluation("ollama")


def _sample_evaluation(provider: str = "gemini") -> JudgeEvaluation:
    return JudgeEvaluation(
        target_stage="fluid_prose",
        passed=True,
        overall_score=0.95,
        criteria_scores=(
            CriterionScore(
                criterion=JudgeCriterion.ORALITY_REMOVAL,
                score=0.95,
                passed=True,
                reasoning="Clean prose",
            ),
        ),
        provider=provider,
        latency_ms=10.0,
    )


def _sample_context() -> EvaluationContext:
    return EvaluationContext(
        stage_name="fluid_prose",
        raw_text="uh raw text",
        candidate_text="Clean text.",
        required_criteria=(JudgeCriterion.ORALITY_REMOVAL,),
    )


class TestFallbackLlmSynthesisAdapter:
    """Tests for ordered N-provider failover in FallbackLlmSynthesisAdapter."""

    def test_rejects_empty_providers(self) -> None:
        """Fail fast when initialized with an empty provider sequence."""
        with pytest.raises(ValueError) as exc_info:
            FallbackLlmSynthesisAdapter([])
        assert str(exc_info.value) == "At least one LlmSynthesisPort provider is required."

    def test_single_provider_executes_directly(self) -> None:
        """Single-provider chain invokes providers[0] directly without extra calls."""
        solo = MagicMock(spec=LlmSynthesisPort)
        solo.synthesize.return_value = "solo ok"
        adapter = FallbackLlmSynthesisAdapter([solo])
        prompt = ChatPrompt.single_turn(user_prompt="Solo")
        assert (
            adapter.synthesize(
                prompt,
                temperature=0.2,
                trace_id="t0",
                session_id="s0",
                user_id="u0",
            )
            == "solo ok"
        )
        solo.synthesize.assert_called_once_with(
            prompt=prompt,
            temperature=0.2,
            trace_id="t0",
            session_id="s0",
            user_id="u0",
        )

    def test_returns_primary_without_invoking_fallbacks(self) -> None:
        """Primary success short-circuits the fallback chain."""
        primary = MagicMock(spec=LlmSynthesisPort)
        primary.synthesize.return_value = "primary response"
        secondary = MagicMock(spec=LlmSynthesisPort)

        adapter = FallbackLlmSynthesisAdapter([primary, secondary])
        prompt = ChatPrompt.single_turn(user_prompt="Hello")
        result = adapter.synthesize(
            prompt,
            temperature=0.3,
            trace_id="trace-1",
            session_id="sess-1",
            user_id="user-1",
        )

        assert result == "primary response"
        assert adapter.providers == (primary, secondary)
        primary.synthesize.assert_called_once_with(
            prompt=prompt,
            temperature=0.3,
            trace_id="trace-1",
            session_id="sess-1",
            user_id="user-1",
        )
        secondary.synthesize.assert_not_called()

    def test_fails_over_across_three_providers_and_forwards_args(self) -> None:
        """Fail over primary -> secondary -> tertiary and forward all arguments faithfully."""
        primary = MagicMock(spec=LlmSynthesisPort)
        primary.synthesize.side_effect = RuntimeError("primary down")
        secondary = MagicMock(spec=LlmSynthesisPort)
        secondary.synthesize.side_effect = ConnectionError("secondary down")
        tertiary = MagicMock(spec=LlmSynthesisPort)
        tertiary.synthesize.return_value = "tertiary response"

        adapter = FallbackLlmSynthesisAdapter([primary, secondary, tertiary])
        prompt = ChatPrompt.single_turn(user_prompt="Synthesize")

        result = adapter.synthesize(
            prompt,
            temperature=0.1,
            trace_id="tr-9",
            session_id="sess-9",
            user_id="usr-9",
        )

        assert result == "tertiary response"
        for provider in (primary, secondary, tertiary):
            provider.synthesize.assert_called_once_with(
                prompt=prompt,
                temperature=0.1,
                trace_id="tr-9",
                session_id="sess-9",
                user_id="usr-9",
            )

    def test_fails_over_logs_distinct_provider_names(self) -> None:
        """Log exact failure template, provider types, exception details, and next provider."""
        p1 = _PrimaryStub()
        p2 = _SecondaryStub()
        p3 = _TertiaryStub()
        adapter = FallbackLlmSynthesisAdapter([p1, p2, p3])
        with patch(
            "cresmo.infrastructure.adapters.llm_synthesis.fallback_synthesis.logger"
        ) as mock_logger:
            result = adapter.synthesize(ChatPrompt.single_turn(user_prompt="Hi"))

        assert result == "tertiary stub ok"
        assert mock_logger.warning.call_count == 2
        first_call, second_call = mock_logger.warning.call_args_list
        assert first_call[0][0] == "Synthesis provider %s failed (%s: %s). Failing over to %s."
        assert first_call[0][1] == "_PrimaryStub"
        assert first_call[0][2] == "RuntimeError"
        assert isinstance(first_call[0][3], RuntimeError)
        assert first_call[0][4] == "_SecondaryStub"
        assert second_call[0][0] == "Synthesis provider %s failed (%s: %s). Failing over to %s."
        assert second_call[0][1] == "_SecondaryStub"
        assert second_call[0][2] == "ConnectionError"
        assert isinstance(second_call[0][3], ConnectionError)
        assert second_call[0][4] == "_TertiaryStub"

    def test_reraises_last_exception_when_all_providers_fail(self) -> None:
        """Re-raise the final provider exception when every provider in chain fails."""
        primary = MagicMock(spec=LlmSynthesisPort)
        primary.synthesize.side_effect = TimeoutError("p1 timeout")
        secondary = MagicMock(spec=LlmSynthesisPort)
        secondary.synthesize.side_effect = RuntimeError("p2 crashed")

        adapter = FallbackLlmSynthesisAdapter([primary, secondary])
        prompt = ChatPrompt.single_turn(user_prompt="Hello")

        with pytest.raises(RuntimeError, match="p2 crashed"):
            adapter.synthesize(prompt)

    def test_warmup_warms_only_primary_provider(self) -> None:
        """Warmup delegates strictly to providers[0] to avoid loading unused fallback weights."""
        primary = MagicMock(spec=LlmSynthesisPort)
        secondary = MagicMock(spec=LlmSynthesisPort)

        adapter = FallbackLlmSynthesisAdapter([primary, secondary])
        adapter.warmup()

        primary.warmup.assert_called_once_with()
        secondary.warmup.assert_not_called()


class TestFallbackLlmJudgeAdapter:
    """Tests for ordered N-provider failover in FallbackLlmJudgeAdapter."""

    def test_rejects_empty_providers(self) -> None:
        """Fail fast when initialized with an empty judge provider sequence."""
        with pytest.raises(ValueError) as exc_info:
            FallbackLlmJudgeAdapter([])
        assert str(exc_info.value) == "At least one LlmJudgePort provider is required."

    def test_single_judge_executes_directly(self) -> None:
        """Single-provider judge chain invokes providers[0] directly."""
        expected = _sample_evaluation("ollama")
        solo = MagicMock(spec=LlmJudgePort)
        solo.evaluate.return_value = expected
        adapter = FallbackLlmJudgeAdapter([solo])
        ctx = _sample_context()
        assert adapter.evaluate(ctx) == expected
        solo.evaluate.assert_called_once_with(ctx)

    def test_returns_primary_evaluation_when_primary_succeeds(self) -> None:
        """Primary judge success short-circuits remaining fallback judges."""
        expected = _sample_evaluation("gemini")
        primary = MagicMock(spec=LlmJudgePort)
        primary.evaluate.return_value = expected
        secondary = MagicMock(spec=LlmJudgePort)

        adapter = FallbackLlmJudgeAdapter([primary, secondary])
        ctx = _sample_context()
        result = adapter.evaluate(ctx)

        assert result == expected
        assert adapter.providers == (primary, secondary)
        primary.evaluate.assert_called_once_with(ctx)
        secondary.evaluate.assert_not_called()

    def test_fails_over_across_three_judge_providers(self) -> None:
        """Fail over across gemini -> typesafe -> ollama judge chain."""
        expected = _sample_evaluation("ollama")
        p1 = MagicMock(spec=LlmJudgePort)
        p1.evaluate.side_effect = RuntimeError("gemini 429")
        p2 = MagicMock(spec=LlmJudgePort)
        p2.evaluate.side_effect = ConnectionError("typesafe offline")
        p3 = MagicMock(spec=LlmJudgePort)
        p3.evaluate.return_value = expected

        adapter = FallbackLlmJudgeAdapter([p1, p2, p3])
        ctx = _sample_context()
        result = adapter.evaluate(ctx)

        assert result == expected
        p1.evaluate.assert_called_once_with(ctx)
        p2.evaluate.assert_called_once_with(ctx)
        p3.evaluate.assert_called_once_with(ctx)

    def test_fails_over_logs_distinct_judge_names(self) -> None:
        """Log exact failure template, judge provider types, error details, stage, and next provider."""
        adapter = FallbackLlmJudgeAdapter(
            [_PrimaryJudgeStub(), _SecondaryJudgeStub(), _TertiaryJudgeStub()]
        )
        with patch("cresmo.infrastructure.adapters.llm_judge.fallback_judge.logger") as mock_logger:
            result = adapter.evaluate(_sample_context())

        assert result.provider == "ollama"
        assert mock_logger.warning.call_count == 2
        first_call, second_call = mock_logger.warning.call_args_list
        assert first_call[0][0] == (
            "Quality judge %s failed (%s: %s) for stage '%s'. Failing over to %s."
        )
        assert first_call[0][1] == "_PrimaryJudgeStub"
        assert first_call[0][2] == "RuntimeError"
        assert isinstance(first_call[0][3], RuntimeError)
        assert first_call[0][4] == "fluid_prose"
        assert first_call[0][5] == "_SecondaryJudgeStub"
        assert second_call[0][0] == (
            "Quality judge %s failed (%s: %s) for stage '%s'. Failing over to %s."
        )
        assert second_call[0][1] == "_SecondaryJudgeStub"
        assert second_call[0][2] == "ConnectionError"
        assert isinstance(second_call[0][3], ConnectionError)
        assert second_call[0][4] == "fluid_prose"
        assert second_call[0][5] == "_TertiaryJudgeStub"
        _ = call  # keep call available if needed

    def test_reraises_last_exception_when_all_judges_fail(self) -> None:
        """Re-raise the final exception when all judge providers fail."""
        p1 = MagicMock(spec=LlmJudgePort)
        p1.evaluate.side_effect = TimeoutError("judge 1 timeout")
        p2 = MagicMock(spec=LlmJudgePort)
        p2.evaluate.side_effect = ValueError("judge 2 bad response")

        adapter = FallbackLlmJudgeAdapter([p1, p2])
        with pytest.raises(ValueError, match="judge 2 bad response"):
            adapter.evaluate(_sample_context())
