"""Factory for LLM Judge and Decision-Model Evaluator Adapters.

Conforms to:
    - ADR-029: Unified LlmJudgePort, Decision-Model Evaluators, and Resilient Multi-Provider Adapters
    - ADR-070: Unified Hexagonal Telemetry Port & Typed Span Handle
    - ADR-074: Hierarchical Immutable Settings & Pure Domain Policies
    - ADR-079: Unified Two-Role LLM Architecture & Configurable Provider Chains
    - ADR-080: Symmetric LlmSynthesis <-> LlmJudge & LlmProvidersSettings Decoupling
    - SPEC-012: LLM Judge Evaluators, Multi-Provider Adapters, and Langfuse Telemetry
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Final

from cresmo.application.ports import MetricsPort, PromptProviderPort, TelemetryPort
from cresmo.application.ports.llm_judge_port import LlmJudgePort
from cresmo.infrastructure.adapters.llm_judge.fallback_judge import FallbackLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_judge.metrics_decorator import MetricsLlmJudgeDecorator
from cresmo.infrastructure.adapters.llm_judge.preflight_decorator import (
    MechanicalPreflightLlmJudgeDecorator,
)
from cresmo.infrastructure.adapters.llm_judge.telemetry_decorator import TelemetryLlmJudgeDecorator
from cresmo.infrastructure.config import (
    CresmoSettings,
    LlmJudgeProviderName,
    resolve_shared_settings,
)

if TYPE_CHECKING:
    from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool

PROVIDER_GEMINI_API: Final[str] = "gemini_api"
PROVIDER_OLLAMA: Final[str] = "ollama"
PROVIDER_TYPESAFE: Final[str] = "typesafe"


def _build_single_llm_judge_provider(
    provider: LlmJudgeProviderName,
    settings: CresmoSettings,
    *,
    prompt_provider: PromptProviderPort | None,
    enable_fallback: bool,
    credential_pool: GeminiApiCredentialPool | None,
    metrics_port: MetricsPort | None,
) -> LlmJudgePort:
    """Instantiate one concrete LlmJudgePort adapter wrapped with optional metrics."""
    judge_cfg = settings.llm_judge
    providers_cfg = settings.llm_providers

    adapter: LlmJudgePort
    if provider == PROVIDER_GEMINI_API:
        from cresmo.infrastructure.adapters.llm_judge.gemini_judge import GeminiLlmJudgeAdapter

        gemini_prov = providers_cfg.gemini_api
        adapter = GeminiLlmJudgeAdapter(
            api_keys=[k.get_secret_value() for k in gemini_prov.api_keys],
            model=judge_cfg.gemini_api.model,
            fallback_model=gemini_prov.fallback_model if enable_fallback else None,
            pass_threshold=judge_cfg.pass_threshold,
            thinking_level=judge_cfg.gemini_api.thinking_level,
            max_output_tokens=gemini_prov.max_output_tokens,
            prompt_provider=prompt_provider,
            credential_pool=credential_pool,
            timeout_seconds=gemini_prov.timeout_seconds,
        )
    elif provider == PROVIDER_OLLAMA:
        from cresmo.infrastructure.adapters.llm_judge.ollama_judge import OllamaLlmJudgeAdapter

        ollama_prov = providers_cfg.ollama
        adapter = OllamaLlmJudgeAdapter(
            base_url=ollama_prov.base_url,
            model=judge_cfg.ollama.model,
            timeout_seconds=ollama_prov.timeout_seconds,
            pass_threshold=judge_cfg.pass_threshold,
            prompt_provider=prompt_provider,
            keep_alive=ollama_prov.keep_alive,
            warmup_timeout_seconds=ollama_prov.warmup_timeout_seconds,
        )
    elif provider == PROVIDER_TYPESAFE:
        from cresmo.infrastructure.adapters.llm_judge.typesafe_judge import TypeSafeLlmJudgeAdapter

        ts_prov = providers_cfg.typesafe
        adapter = TypeSafeLlmJudgeAdapter(
            api_key=ts_prov.api_key.get_secret_value(),
            model=judge_cfg.typesafe.model,
            base_url=ts_prov.base_url,
            pass_threshold=judge_cfg.pass_threshold,
        )
    else:
        raise ValueError(f"Unsupported judge provider: '{provider}'.")

    if metrics_port is not None:
        return MetricsLlmJudgeDecorator(
            inner_judge=adapter,
            metrics_port=metrics_port,
            provider=provider,
        )
    return adapter


def build_llm_judge_adapter(
    settings: CresmoSettings | None = None,
    *,
    providers: Sequence[LlmJudgeProviderName] | None = None,
    telemetry_port: TelemetryPort | None = None,
    prompt_provider: PromptProviderPort | None = None,
    metrics_port: MetricsPort | None = None,
    enable_fallback: bool = True,
    credential_pool: GeminiApiCredentialPool | None = None,
) -> LlmJudgePort:
    """Build a decorated LlmJudgePort instance from an ordered judge provider chain."""
    resolved = resolve_shared_settings(settings)
    chain = tuple(providers) if providers is not None else resolved.llm_judge.providers
    if not chain:
        raise ValueError("At least one judge provider is required.")

    effective_chain = chain if enable_fallback else (chain[0],)
    built = [
        _build_single_llm_judge_provider(
            provider,
            resolved,
            prompt_provider=prompt_provider,
            enable_fallback=enable_fallback,
            credential_pool=credential_pool,
            metrics_port=metrics_port,
        )
        for provider in effective_chain
    ]

    inner_judge: LlmJudgePort = built[0] if len(built) == 1 else FallbackLlmJudgeAdapter(built)
    inner_judge = MechanicalPreflightLlmJudgeDecorator(inner_judge=inner_judge)
    return TelemetryLlmJudgeDecorator(
        inner_judge=inner_judge,
        telemetry_port=telemetry_port,
    )


__all__ = ["build_llm_judge_adapter"]
