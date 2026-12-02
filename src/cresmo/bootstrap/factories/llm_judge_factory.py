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

from cresmo.application.ports.llm_judge_port import LlmJudgePort
from cresmo.bootstrap.factories.llm_wiring import LlmWiringContext
from cresmo.infrastructure.adapters.llm_judge.fallback_judge import FallbackLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_judge.metrics_decorator import MetricsLlmJudgeDecorator
from cresmo.infrastructure.adapters.llm_judge.preflight_decorator import (
    MechanicalPreflightLlmJudgeDecorator,
)
from cresmo.infrastructure.adapters.llm_judge.telemetry_decorator import TelemetryLlmJudgeDecorator
from cresmo.infrastructure.adapters.llm_providers.gemini_common import (
    GeminiAdapterConfig,
    GeminiCredentials,
)
from cresmo.infrastructure.config import (
    PROVIDER_GEMINI_API,
    PROVIDER_OLLAMA,
    PROVIDER_TYPESAFE,
    CresmoSettings,
    LlmJudgeProviderName,
    extract_non_empty_secrets,
    resolve_shared_settings,
)


def _build_provider_adapter(
    provider: LlmJudgeProviderName,
    settings: CresmoSettings,
    *,
    enable_fallback: bool,
    wiring: LlmWiringContext | None = None,
) -> LlmJudgePort:
    """Instantiate one concrete LlmJudgePort adapter wrapped with optional metrics."""
    resolved_wiring = wiring or LlmWiringContext()
    judge_settings = settings.llm_judge
    providers_settings = settings.llm_providers

    adapter: LlmJudgePort
    if provider == PROVIDER_GEMINI_API:
        from cresmo.infrastructure.adapters.llm_judge.gemini_judge import (  # ADR-055 lazy SDK
            GeminiLlmJudgeAdapter,
        )

        gemini_provider = providers_settings.gemini_api
        adapter = GeminiLlmJudgeAdapter(
            config=GeminiAdapterConfig(
                model=judge_settings.gemini_api.model,
                fallback_model=gemini_provider.fallback_model if enable_fallback else None,
                max_output_tokens=gemini_provider.max_output_tokens,
                thinking_level=judge_settings.gemini_api.thinking_level,
                timeout_seconds=gemini_provider.timeout_seconds,
            ),
            credentials=GeminiCredentials(
                api_keys=extract_non_empty_secrets(gemini_provider.api_keys),
                credential_pool=resolved_wiring.credential_pool,
            ),
            pass_threshold=judge_settings.pass_threshold,
            prompt_provider=resolved_wiring.prompt_provider,
        )
    elif provider == PROVIDER_OLLAMA:
        from cresmo.infrastructure.adapters.llm_judge.ollama_judge import (  # ADR-055 lazy adapter
            OllamaLlmJudgeAdapter,
        )

        ollama_provider = providers_settings.ollama
        adapter = OllamaLlmJudgeAdapter(
            base_url=ollama_provider.base_url,
            model=judge_settings.ollama.model,
            timeout_seconds=ollama_provider.timeout_seconds,
            pass_threshold=judge_settings.pass_threshold,
            prompt_provider=resolved_wiring.prompt_provider,
            keep_alive=ollama_provider.keep_alive,
            warmup_timeout_seconds=ollama_provider.warmup_timeout_seconds,
        )
    elif provider == PROVIDER_TYPESAFE:
        from cresmo.infrastructure.adapters.llm_judge.typesafe_judge import (  # ADR-055 lazy SDK
            TypeSafeLlmJudgeAdapter,
        )

        typesafe_provider = providers_settings.typesafe
        adapter = TypeSafeLlmJudgeAdapter(
            api_key=typesafe_provider.api_key.get_secret_value(),
            model=judge_settings.typesafe.model,
            base_url=typesafe_provider.base_url,
            pass_threshold=judge_settings.pass_threshold,
        )
    else:
        raise ValueError(f"Unsupported judge provider: '{provider}'.")

    if resolved_wiring.metrics_port is not None:
        return MetricsLlmJudgeDecorator(
            inner=adapter,
            metrics_port=resolved_wiring.metrics_port,
            provider=provider,
        )
    return adapter


def build_llm_judge_adapter(
    settings: CresmoSettings | None = None,
    *,
    providers: Sequence[LlmJudgeProviderName] | None = None,
    enable_fallback: bool = True,
    wiring: LlmWiringContext | None = None,
) -> LlmJudgePort:
    """Build a decorated LlmJudgePort instance from an ordered judge provider chain."""
    resolved = resolve_shared_settings(settings)
    resolved_wiring = wiring or LlmWiringContext()
    chain = tuple(providers) if providers is not None else resolved.llm_judge.providers
    if not chain:
        raise ValueError("At least one judge provider is required.")

    effective_chain = chain if enable_fallback else (chain[0],)
    built = [
        _build_provider_adapter(
            provider,
            resolved,
            enable_fallback=enable_fallback,
            wiring=resolved_wiring,
        )
        for provider in effective_chain
    ]

    inner_judge: LlmJudgePort = built[0] if len(built) == 1 else FallbackLlmJudgeAdapter(built)
    inner_judge = MechanicalPreflightLlmJudgeDecorator(inner_judge=inner_judge)
    return TelemetryLlmJudgeDecorator(
        inner_judge=inner_judge,
        telemetry_port=resolved_wiring.telemetry_port,
    )


__all__ = ["build_llm_judge_adapter"]
