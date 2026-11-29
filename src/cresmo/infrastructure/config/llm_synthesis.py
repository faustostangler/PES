"""Synthesis-role LLM model, provider chain, and sampling settings for Cresmo.

Conforms to:
    - ADR-064: Gemini Free-Tier Catalog & Thinking Level Governance
    - ADR-074: Hierarchical Immutable Settings & Pure Domain Policies
    - ADR-079: Unified Two-Role LLM Architecture & Configurable Provider Chains
    - ADR-080: Symmetric LlmSynthesis <-> LlmJudge & LlmProvidersSettings Decoupling
"""

from __future__ import annotations

from typing import Annotated, Any, Final, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic_settings import NoDecode

from cresmo.infrastructure.config.catalog import (
    DEFAULT_GEMINI_THINKING_LEVEL,
    DEFAULT_SYNTHESIS_GEMINI_MODEL,
    DEFAULT_SYNTHESIS_OLLAMA_MODEL,
    GEMINI_FREE_TIER_MODELS,
    GeminiThinkingLevel,
    normalize_str_choice,
    parse_provider_chain,
)

LlmSynthesisProviderName = Literal["gemini_api", "ollama", "gemini_web"]

DEFAULT_OLLAMA_NUM_PREDICT: Final[int] = 0
DEFAULT_OLLAMA_INDEXING_TEMPERATURE: Final[float] = 0.2
MAX_OLLAMA_TEMPERATURE: Final[float] = 2.0
DEFAULT_LLM_SYNTHESIS_PROVIDERS: Final[tuple[LlmSynthesisProviderName, ...]] = (
    "gemini_web",
    "gemini_api",
    "ollama",
)


class LlmSynthesisGeminiApiSettings(BaseModel):
    """Immutable Gemini API model selection and thinking configuration for synthesis."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    model: str = Field(
        default=DEFAULT_SYNTHESIS_GEMINI_MODEL,
        description=(
            "Default Gemini model variant for pipeline synthesis stages. "
            f"Free-tier catalog (GEMINI_FREE_TIER_MODELS): {', '.join(GEMINI_FREE_TIER_MODELS)}."
        ),
    )
    thinking_level: GeminiThinkingLevel = Field(
        default=DEFAULT_GEMINI_THINKING_LEVEL,
        description="Reasoning effort level ('minimal', 'low', 'medium', 'high', 'xhigh').",
    )

    @field_validator("thinking_level", mode="before")
    @classmethod
    def _normalize_thinking_level(cls, value: Any) -> Any:
        return normalize_str_choice(value)


class LlmSynthesisOllamaSettings(BaseModel):
    """Immutable local Ollama model and sampling settings for synthesis and indexing."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    model: str = Field(
        default=DEFAULT_SYNTHESIS_OLLAMA_MODEL,
        description="Local Ollama model variant for synthesis and conceptual indexing.",
    )
    num_predict: int = Field(
        default=DEFAULT_OLLAMA_NUM_PREDICT,
        ge=0,
        description="Maximum tokens predicted by local Ollama model (0 means unconstrained).",
    )
    indexing_temperature: float = Field(
        default=DEFAULT_OLLAMA_INDEXING_TEMPERATURE,
        ge=0.0,
        le=MAX_OLLAMA_TEMPERATURE,
        description="Sampling temperature for conceptual indexing.",
    )


class LlmSynthesisSettings(BaseModel):
    """Composed synthesis-role LLM configuration (provider chain and per-vendor models)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    providers: Annotated[tuple[LlmSynthesisProviderName, ...], NoDecode] = Field(
        default=DEFAULT_LLM_SYNTHESIS_PROVIDERS,
        description="Ordered synthesis provider chain ('gemini_api', 'ollama', 'gemini_web').",
    )
    gemini_api: LlmSynthesisGeminiApiSettings = Field(default_factory=LlmSynthesisGeminiApiSettings)
    ollama: LlmSynthesisOllamaSettings = Field(default_factory=LlmSynthesisOllamaSettings)

    @field_validator("providers", mode="before")
    @classmethod
    def _parse_providers(cls, value: Any) -> Any:
        return parse_provider_chain(value)


__all__ = [
    "LlmSynthesisGeminiApiSettings",
    "LlmSynthesisOllamaSettings",
    "LlmSynthesisProviderName",
    "LlmSynthesisSettings",
]
