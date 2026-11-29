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
from typing import TYPE_CHECKING, Final

from cresmo.application.ports import (
    LlmCritiqueSynthesisPort,
    LlmSynthesisPort,
    MetricsPort,
    PromptProviderPort,
    TelemetryPort,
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
    CresmoSettings,
    LlmSynthesisProviderName,
    resolve_shared_settings,
)

if TYPE_CHECKING:
    from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool

PROVIDER_GEMINI_API: Final[str] = "gemini_api"
PROVIDER_OLLAMA: Final[str] = "ollama"
PROVIDER_GEMINI_WEB: Final[str] = "gemini_web"


def _build_single_llm_synthesis_provider(
    provider: LlmSynthesisProviderName,
    settings: CresmoSettings,
    *,
    model_override: str | None = None,
    telemetry_port: TelemetryPort | None = None,
    credential_pool: GeminiApiCredentialPool | None = None,
    metrics_port: MetricsPort | None = None,
) -> LlmSynthesisPort:
    """Instantiate one concrete synthesis provider wrapped in optional OTLP metrics."""
    synth_cfg = settings.llm_synthesis
    providers_cfg = settings.llm_providers

    adapter: LlmSynthesisPort
    if provider == PROVIDER_GEMINI_API:
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_synthesis import (
            GeminiLlmSynthesisAdapter,
        )

        gemini_prov = providers_cfg.gemini_api
        gemini_role = synth_cfg.gemini_api
        adapter = GeminiLlmSynthesisAdapter(
            api_keys=[k.get_secret_value() for k in gemini_prov.api_keys],
            model_name=model_override or gemini_role.model,
            fallback_model_name=gemini_prov.fallback_model,
            max_output_tokens=gemini_prov.max_output_tokens,
            thinking_level=gemini_role.thinking_level,
            telemetry_port=telemetry_port,
            credential_pool=credential_pool,
            timeout_seconds=gemini_prov.timeout_seconds,
        )
    elif provider == PROVIDER_OLLAMA:
        from cresmo.infrastructure.adapters.llm_synthesis.ollama_synthesis import (
            OllamaLlmSynthesisAdapter,
        )

        ollama_prov = providers_cfg.ollama
        ollama_role = synth_cfg.ollama
        adapter = OllamaLlmSynthesisAdapter(
            base_url=ollama_prov.base_url,
            model=model_override or ollama_role.model,
            timeout_seconds=ollama_prov.timeout_seconds,
            default_temperature=ollama_role.indexing_temperature,
            num_predict=ollama_role.num_predict,
            telemetry_port=telemetry_port,
            keep_alive=ollama_prov.keep_alive,
            warmup_timeout_seconds=ollama_prov.warmup_timeout_seconds,
        )
    elif provider == PROVIDER_GEMINI_WEB:
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (
            GeminiWebLlmSynthesisAdapter,
        )

        web_cfg = providers_cfg.gemini_web
        adapter = GeminiWebLlmSynthesisAdapter(
            url=web_cfg.url,
            user_data_dir=web_cfg.user_data_dir,
            headless=web_cfg.headless,
            timeout_seconds=web_cfg.timeout_seconds,
            keep_thread=web_cfg.keep_thread,
            browser_channel=web_cfg.browser_channel,
            telemetry_port=telemetry_port,
        )
    else:
        raise ValueError(f"Unsupported synthesis provider: '{provider}'.")

    if metrics_port is not None:
        return MetricsLlmSynthesisDecorator(
            adapter,
            metrics_port=metrics_port,
            provider=provider,
        )
    return adapter


def build_llm_synthesis_adapter(
    settings: CresmoSettings | None = None,
    *,
    providers: Sequence[LlmSynthesisProviderName] | None = None,
    model_override: str | None = None,
    telemetry_port: TelemetryPort | None = None,
    credential_pool: GeminiApiCredentialPool | None = None,
    metrics_port: MetricsPort | None = None,
) -> LlmSynthesisPort:
    """Build a unified LlmSynthesisPort from an ordered synthesis provider chain."""
    resolved = resolve_shared_settings(settings)
    chain = tuple(providers) if providers is not None else resolved.llm_synthesis.providers
    if not chain:
        raise ValueError("At least one synthesis provider is required.")

    built = [
        _build_single_llm_synthesis_provider(
            provider,
            resolved,
            model_override=model_override,
            telemetry_port=telemetry_port,
            credential_pool=credential_pool,
            metrics_port=metrics_port,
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
