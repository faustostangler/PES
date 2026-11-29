"""Hexagonal Metrics Decorator for LlmJudgePort latency instrumentation (ADR-079)."""

from __future__ import annotations

import time
from typing import Final

from cresmo.application.ports import (
    LlmJudgePort,
    MetricName,
    MetricsPort,
    NoOpMetricsPort,
)
from cresmo.domain.value_objects.quality import EvaluationContext, JudgeEvaluation

DEFAULT_JUDGE_PROVIDER_LABEL: Final[str] = "judge"
_STATUS_SUCCESS: Final[str] = "success"
_STATUS_ERROR: Final[str] = "error"
_LABEL_PROVIDER: Final[str] = "provider"
_LABEL_STATUS: Final[str] = "status"


class MetricsLlmJudgeDecorator(LlmJudgePort):
    """Decorator observing ``MetricName.LLM_JUDGE_REQUEST_DURATION`` around judge evaluations."""

    def __init__(
        self,
        inner_judge: LlmJudgePort,
        metrics_port: MetricsPort | None = None,
        provider: str = DEFAULT_JUDGE_PROVIDER_LABEL,
    ) -> None:
        self._inner_judge = inner_judge
        self._metrics_port: MetricsPort = metrics_port or NoOpMetricsPort()
        self._provider = provider

    def evaluate(self, context: EvaluationContext) -> JudgeEvaluation:
        """Delegate evaluation while recording judge request duration histogram."""
        start_time = time.perf_counter()
        status = _STATUS_SUCCESS
        try:
            return self._inner_judge.evaluate(context)
        except Exception:
            status = _STATUS_ERROR
            raise
        finally:
            self._metrics_port.observe_histogram(
                MetricName.LLM_JUDGE_REQUEST_DURATION,
                time.perf_counter() - start_time,
                labels={_LABEL_PROVIDER: self._provider, _LABEL_STATUS: status},
            )


__all__ = ["MetricsLlmJudgeDecorator"]
