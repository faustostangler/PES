"""Judge-role LLM model, provider chain, policy, and benchmark settings for Cresmo.

Conforms to:
    - ADR-029: Quality Judge & Decision-Model Evaluator Architecture
    - ADR-060: Gap Filler Judge Criteria v2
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
    DEFAULT_BENCHMARK_MODELS,
    DEFAULT_GEMINI_THINKING_LEVEL,
    DEFAULT_JUDGE_GEMINI_MODEL,
    DEFAULT_JUDGE_OLLAMA_MODEL,
    DEFAULT_JUDGE_PASS_THRESHOLD,
    GeminiThinkingLevel,
    normalize_str_choice,
    parse_comma_separated_strings,
    parse_provider_chain,
)

LlmJudgeProviderName = Literal["gemini_api", "ollama", "typesafe"]

DEFAULT_TYPESAFE_MODEL: Final[str] = "jev-latest"
DEFAULT_LLM_JUDGE_MAX_ATTEMPTS: Final[int] = 2
DEFAULT_LLM_JUDGE_PROVIDERS: Final[tuple[LlmJudgeProviderName, ...]] = ("gemini_api", "ollama")


class LlmJudgeGeminiApiSettings(BaseModel):
    """Immutable Gemini API judge model and thinking configuration."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    model: str = Field(
        default=DEFAULT_JUDGE_GEMINI_MODEL,
        description="Gemini model variant for quality judge evaluations.",
    )
    thinking_level: GeminiThinkingLevel = Field(
        default=DEFAULT_GEMINI_THINKING_LEVEL,
        description="Reasoning effort level for Gemini quality judge evaluations.",
    )

    @field_validator("thinking_level", mode="before")
    @classmethod
    def _normalize_thinking_level(cls, value: Any) -> Any:
        return normalize_str_choice(value)


class LlmJudgeOllamaSettings(BaseModel):
    """Immutable local Ollama judge model configuration."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    model: str = Field(
        default=DEFAULT_JUDGE_OLLAMA_MODEL,
        description="Local Ollama model variant for quality judge evaluations.",
    )


class LlmJudgeTypeSafeSettings(BaseModel):
    """Immutable TypeSafe AI System One Jev judge model selection."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    model: str = Field(
        default=DEFAULT_TYPESAFE_MODEL,
        description="Model identifier for TypeSafe AI System One decision evaluations.",
    )


class LlmJudgeSettings(BaseModel):
    """Composed judge-role quality evaluator, provider chain, and benchmark settings."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    providers: Annotated[tuple[LlmJudgeProviderName, ...], NoDecode] = Field(
        default=DEFAULT_LLM_JUDGE_PROVIDERS,
        description="Ordered quality judge provider chain ('gemini_api', 'ollama', 'typesafe').",
    )
    blocking: bool = Field(
        default=False,
        description="Whether failed quality evaluations raise DomainValidationError or log warnings.",
    )
    max_attempts: int = Field(
        default=DEFAULT_LLM_JUDGE_MAX_ATTEMPTS,
        ge=1,
        description="Maximum execution attempts across pipeline stages when quality evaluation fails.",
    )
    pass_threshold: float = Field(
        default=DEFAULT_JUDGE_PASS_THRESHOLD,
        ge=0.0,
        le=1.0,
        description="Minimum score threshold required for quality judge evaluations to pass.",
    )
    benchmark_models: Annotated[tuple[str, ...], NoDecode] = Field(
        default=DEFAULT_BENCHMARK_MODELS,
        description="Canonical model specifications sequentially evaluated in calibration and benchmark harnesses.",
    )
    gemini_api: LlmJudgeGeminiApiSettings = Field(default_factory=LlmJudgeGeminiApiSettings)
    ollama: LlmJudgeOllamaSettings = Field(default_factory=LlmJudgeOllamaSettings)
    typesafe: LlmJudgeTypeSafeSettings = Field(default_factory=LlmJudgeTypeSafeSettings)

    @field_validator("providers", mode="before")
    @classmethod
    def _parse_providers(cls, value: Any) -> Any:
        return parse_provider_chain(value)

    @field_validator("benchmark_models", mode="before")
    @classmethod
    def _parse_benchmark_models(cls, value: Any) -> Any:
        return parse_comma_separated_strings(value)


__all__ = [
    "LlmJudgeGeminiApiSettings",
    "LlmJudgeOllamaSettings",
    "LlmJudgeProviderName",
    "LlmJudgeSettings",
    "LlmJudgeTypeSafeSettings",
]
