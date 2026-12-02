"""Factory for LLM Synthesis and Critique Synthesizer Adapters.

Conforms to:
    - ADR-031: Provider-Agnostic Directed Critique Synthesizer
    - ADR-070: Unified Hexagonal Telemetry Port & Typed Span Handle
    - ADR-074: Hierarchical Immutable Settings & Pure Domain Policies
    - ADR-079: Unified Two-Role LLM Architecture & Configurable Provider Chains
    - ADR-080: Symmetric LlmSynthesis <-> LlmJudge & LlmProvidersSettings Decoupling
"""

from __future__ import annotations

from collections.abc import Sequence

from cresmo.application.ports import (
    LlmCritiqueSynthesisPort,
    LlmSynthesisPort,
    PromptProviderPort,
)
from cresmo.bootstrap.factories.llm_wiring import LlmWiringContext
from cresmo.infrastructure.adapters.llm_providers.gemini_common import (
    GeminiAdapterConfig,
    GeminiCredentials,
)
from cresmo.infrastructure.adapters.llm_synthesis.critique_adapter import (
    DEFAULT_CRITIQUE_TEMPERATURE,
    LlmCritiqueAdapter,
)
from cresmo.infrastructure.adapters.llm_synthesis.fallback_synthesis import (
    FallbackLlmSynthesisAdapter,
)
from cresmo.infrastructure.adapters.llm_synthesis.metrics_decorator import (
    MetricsLlmSynthesisDecorator,
)
from cresmo.infrastructure.config import (
    PROVIDER_GEMINI_API,
    PROVIDER_GEMINI_WEB,
    PROVIDER_OLLAMA,
    CresmoSettings,
    LlmSynthesisProviderName,
    extract_non_empty_secrets,
    resolve_shared_settings,
)


def _build_provider_adapter(
    provider: LlmSynthesisProviderName,
    settings: CresmoSettings,
    *,
    model_override: str | None = None,
    wiring: LlmWiringContext | None = None,
) -> LlmSynthesisPort:
    """Instantiate one concrete synthesis provider wrapped in optional OTLP metrics."""
    resolved_wiring = wiring or LlmWiringContext()
    synthesis_settings = settings.llm_synthesis
    providers_settings = settings.llm_providers

    adapter: LlmSynthesisPort
    if provider == PROVIDER_GEMINI_API:
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_synthesis import (  # ADR-055 lazy SDK
            GeminiLlmSynthesisAdapter,
        )

        gemini_provider = providers_settings.gemini_api
        gemini_role = synthesis_settings.gemini_api
        adapter = GeminiLlmSynthesisAdapter(
            config=GeminiAdapterConfig(
                model=model_override or gemini_role.model,
                fallback_model=gemini_provider.fallback_model,
                max_output_tokens=gemini_provider.max_output_tokens,
                thinking_level=gemini_role.thinking_level,
                timeout_seconds=gemini_provider.timeout_seconds,
            ),
            credentials=GeminiCredentials(
                api_keys=extract_non_empty_secrets(gemini_provider.api_keys),
                credential_pool=resolved_wiring.credential_pool,
            ),
            telemetry_port=resolved_wiring.telemetry_port,
        )
    elif provider == PROVIDER_OLLAMA:
        from cresmo.infrastructure.adapters.llm_synthesis.ollama_synthesis import (  # ADR-055 lazy adapter
            OllamaLlmSynthesisAdapter,
        )

        ollama_provider = providers_settings.ollama
        ollama_role = synthesis_settings.ollama
        adapter = OllamaLlmSynthesisAdapter(
            base_url=ollama_provider.base_url,
            model=model_override or ollama_role.model,
            timeout_seconds=ollama_provider.timeout_seconds,
            default_temperature=ollama_role.indexing_temperature,
            num_predict=ollama_role.num_predict,
            telemetry_port=resolved_wiring.telemetry_port,
            keep_alive=ollama_provider.keep_alive,
            warmup_timeout_seconds=ollama_provider.warmup_timeout_seconds,
        )
    elif provider == PROVIDER_GEMINI_WEB:
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (  # ADR-082 lazy Playwright
            GeminiWebAdapterConfig,
            GeminiWebLlmSynthesisAdapter,
        )

        gemini_web_settings = providers_settings.gemini_web
        web_transport = (
            resolved_wiring.gemini_web_session.execute_turn
            if resolved_wiring.gemini_web_session is not None
            else None
        )
        adapter = GeminiWebLlmSynthesisAdapter(
            config=GeminiWebAdapterConfig(
                url=gemini_web_settings.url,
                user_data_dir=gemini_web_settings.user_data_dir,
                headless=gemini_web_settings.headless,
                timeout_seconds=gemini_web_settings.timeout_seconds,
                keep_thread=gemini_web_settings.keep_thread,
                browser_channel=gemini_web_settings.browser_channel,
            ),
            telemetry_port=resolved_wiring.telemetry_port,
            transport=web_transport,
        )
    else:
        raise ValueError(f"Unsupported synthesis provider: '{provider}'.")

    if resolved_wiring.metrics_port is not None:
        return MetricsLlmSynthesisDecorator(
            inner=adapter,
            metrics_port=resolved_wiring.metrics_port,
            provider=provider,
        )
    return adapter


def build_llm_synthesis_adapter(
    settings: CresmoSettings | None = None,
    *,
    providers: Sequence[LlmSynthesisProviderName] | None = None,
    model_override: str | None = None,
    wiring: LlmWiringContext | None = None,
) -> LlmSynthesisPort:
    """Build a unified LlmSynthesisPort from an ordered synthesis provider chain."""
    resolved = resolve_shared_settings(settings)
    chain = tuple(providers) if providers is not None else resolved.llm_synthesis.providers
    if not chain:
        raise ValueError("At least one synthesis provider is required.")

    built = [
        _build_provider_adapter(
            provider,
            resolved,
            model_override=model_override,
            wiring=wiring,
        )
        for provider in chain
    ]
    if len(built) == 1:
        return built[0]
    return FallbackLlmSynthesisAdapter(built)


def build_critique_adapter(
    llm_synthesis_port: LlmSynthesisPort | None,
    *,
    prompt_provider: PromptProviderPort | None = None,
    temperature: float = DEFAULT_CRITIQUE_TEMPERATURE,
) -> LlmCritiqueSynthesisPort:
    """Instantiate provider-agnostic LlmCritiqueSynthesisPort backed by LlmSynthesisPort."""
    return LlmCritiqueAdapter(
        llm_synthesis_port=llm_synthesis_port,
        temperature=temperature,
        prompt_provider=prompt_provider,
    )


__all__ = [
    "build_critique_adapter",
    "build_llm_synthesis_adapter",
]
