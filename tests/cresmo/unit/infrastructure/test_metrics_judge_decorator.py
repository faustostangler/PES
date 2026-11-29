"""Hermetic unit tests for MetricsLlmJudgeDecorator (ADR-079)."""

from __future__ import annotations

import time
from unittest.mock import MagicMock

import pytest

from cresmo.application.ports import LlmJudgePort, MetricName, MetricsPort
from cresmo.domain.value_objects import (
    CriterionScore,
    EvaluationContext,
    JudgeCriterion,
    JudgeEvaluation,
)
from cresmo.infrastructure.adapters.llm_judge.metrics_decorator import MetricsLlmJudgeDecorator


def _sample_context() -> EvaluationContext:
    return EvaluationContext(
        stage_name="fluid_prose",
        raw_text="raw input",
        candidate_text="clean output",
        required_criteria=(JudgeCriterion.ORALITY_REMOVAL,),
    )


def _sample_evaluation() -> JudgeEvaluation:
    return JudgeEvaluation(
        target_stage="fluid_prose",
        passed=True,
        overall_score=0.95,
        criteria_scores=(
            CriterionScore(
                criterion=JudgeCriterion.ORALITY_REMOVAL,
                score=0.95,
                passed=True,
                reasoning="No oralities.",
            ),
        ),
        provider="gemini",
        latency_ms=12.0,
    )


def test_metrics_llm_judge_decorator_observes_success_and_duration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Record MetricName.LLM_JUDGE_REQUEST_DURATION with status='success' and exact duration."""
    clock = iter([5.0, 5.42])
    monkeypatch.setattr(time, "perf_counter", lambda: next(clock))

    expected = _sample_evaluation()
    mock_metrics = MagicMock(spec=MetricsPort)
    inner = MagicMock(spec=LlmJudgePort)
    inner.evaluate.return_value = expected

    decorator = MetricsLlmJudgeDecorator(
        inner_judge=inner,
        metrics_port=mock_metrics,
        provider="gemini",
    )
    ctx = _sample_context()
    result = decorator.evaluate(ctx)

    assert result == expected
    inner.evaluate.assert_called_once_with(ctx)
    mock_metrics.observe_histogram.assert_called_once_with(
        MetricName.LLM_JUDGE_REQUEST_DURATION,
        pytest.approx(0.42),
        labels={"provider": "gemini", "status": "success"},
    )


def test_metrics_llm_judge_decorator_observes_error_and_reraises() -> None:
    """Record status='error' and re-raise exception from wrapped judge."""
    mock_metrics = MagicMock(spec=MetricsPort)
    inner = MagicMock(spec=LlmJudgePort)
    inner.evaluate.side_effect = RuntimeError("judge timeout")

    decorator = MetricsLlmJudgeDecorator(
        inner_judge=inner,
        metrics_port=mock_metrics,
        provider="ollama",
    )
    with pytest.raises(RuntimeError, match="judge timeout"):
        decorator.evaluate(_sample_context())

    mock_metrics.observe_histogram.assert_called_once()
    call_args = mock_metrics.observe_histogram.call_args
    assert call_args[0][0] == MetricName.LLM_JUDGE_REQUEST_DURATION
    assert call_args[1]["labels"] == {"provider": "ollama", "status": "error"}


def test_metrics_llm_judge_decorator_defaults_to_noop_metrics_port() -> None:
    """Execute safely with default NoOpMetricsPort and default provider label."""
    expected = _sample_evaluation()
    inner = MagicMock(spec=LlmJudgePort)
    inner.evaluate.return_value = expected

    decorator = MetricsLlmJudgeDecorator(inner_judge=inner)
    assert decorator.evaluate(_sample_context()) == expected
