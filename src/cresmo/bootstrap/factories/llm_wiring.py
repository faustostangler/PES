"""Shared dependency wiring parameter object for LLM synthesis and judge factories."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from cresmo.application.ports import MetricsPort, PromptProviderPort, TelemetryPort

if TYPE_CHECKING:
    from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool


@dataclass(frozen=True, slots=True)
class LlmWiringContext:
    """Immutable cross-cutting dependency bundle for LLM adapter factories."""

    telemetry_port: TelemetryPort | None = None
    prompt_provider: PromptProviderPort | None = None
    metrics_port: MetricsPort | None = None
    credential_pool: GeminiApiCredentialPool | None = None


__all__ = ["LlmWiringContext"]
