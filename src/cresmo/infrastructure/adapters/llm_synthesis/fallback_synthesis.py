"""Resilient ordered failover adapter for LlmSynthesisPort (ADR-079)."""

from __future__ import annotations

from collections.abc import Sequence

import structlog

from cresmo.application.ports import LlmSynthesisPort
from cresmo.domain.value_objects import ChatPrompt

logger = structlog.get_logger(__name__)

__all__ = ["FallbackLlmSynthesisAdapter"]


class FallbackLlmSynthesisAdapter(LlmSynthesisPort):
    """Composite synthesis adapter failing over across an ordered provider chain."""

    def __init__(self, providers: Sequence[LlmSynthesisPort]) -> None:
        """Initialize with a non-empty ordered sequence of LlmSynthesisPort providers."""
        resolved = tuple(providers)
        if not resolved:
            raise ValueError("At least one LlmSynthesisPort provider is required.")
        self._providers: tuple[LlmSynthesisPort, ...] = resolved

    @property
    def providers(self) -> tuple[LlmSynthesisPort, ...]:
        """Return ordered provider adapters configured for failover."""
        return self._providers

    def warmup(self) -> None:
        """Warm up only the primary provider to avoid eagerly loading unused fallbacks."""
        self._providers[0].warmup()

    def synthesize(
        self,
        prompt: ChatPrompt,
        temperature: float | None = None,
        *,
        trace_id: str | None = None,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> str:
        """Execute synthesis across ordered providers until one succeeds."""
        for index, provider in enumerate(self._providers[:-1]):
            try:
                return provider.synthesize(
                    prompt=prompt,
                    temperature=temperature,
                    trace_id=trace_id,
                    session_id=session_id,
                    user_id=user_id,
                )
            except Exception as exc:  # noqa: BLE001 - Resilient chain failover must intercept provider errors
                logger.warning(
                    "Synthesis provider %s failed (%s: %s). Failing over to %s.",
                    type(provider).__name__,
                    type(exc).__name__,
                    exc,
                    type(self._providers[index + 1]).__name__,
                )
        return self._providers[-1].synthesize(
            prompt=prompt,
            temperature=temperature,
            trace_id=trace_id,
            session_id=session_id,
            user_id=user_id,
        )
