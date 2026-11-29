"""Resilient N-provider ordered failover adapter for LlmJudgePort (ADR-029, ADR-079)."""

from __future__ import annotations

from collections.abc import Sequence

import structlog

from cresmo.application.ports.llm_judge_port import LlmJudgePort
from cresmo.domain.value_objects.quality import EvaluationContext, JudgeEvaluation

logger = structlog.get_logger(__name__)

__all__ = ["FallbackLlmJudgeAdapter"]


class FallbackLlmJudgeAdapter(LlmJudgePort):
    """Resilient composite judge adapter failing over across an ordered provider chain."""

    def __init__(self, providers: Sequence[LlmJudgePort]) -> None:
        """Initialize with a non-empty ordered sequence of LlmJudgePort providers."""
        resolved = tuple(providers)
        if not resolved:
            raise ValueError("At least one LlmJudgePort provider is required.")
        self._providers: tuple[LlmJudgePort, ...] = resolved

    @property
    def providers(self) -> tuple[LlmJudgePort, ...]:
        """Return ordered judge provider adapters configured for failover."""
        return self._providers

    def evaluate(self, context: EvaluationContext) -> JudgeEvaluation:
        """Evaluate across ordered judge providers until one succeeds."""
        for index, provider in enumerate(self._providers[:-1]):
            try:
                return provider.evaluate(context)
            except Exception as exc:  # noqa: BLE001 - Resilience circuit failover must intercept provider anomalies
                logger.warning(
                    "Quality judge %s failed (%s: %s) for stage '%s'. Failing over to %s.",
                    type(provider).__name__,
                    type(exc).__name__,
                    exc,
                    context.stage_name,
                    type(self._providers[index + 1]).__name__,
                )
        return self._providers[-1].evaluate(context)
