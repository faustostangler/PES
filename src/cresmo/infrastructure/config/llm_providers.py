"""Shared LLM provider connection, credential, and transport settings for Cresmo.

Conforms to:
    - ADR-064: Gemini Free-Tier Catalog & Thinking Level Governance
    - ADR-074: Hierarchical Immutable Settings & Pure Domain Policies
    - ADR-079: Unified Two-Role LLM Architecture & Configurable Provider Chains
    - ADR-080: Symmetric LlmSynthesis <-> LlmJudge & LlmProvidersSettings Decoupling
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Annotated, Any, Final

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator
from pydantic_settings import NoDecode

from cresmo.infrastructure.config.catalog import (
    DEFAULT_GEMINI_FALLBACK_MODEL,
    DEFAULT_GEMINI_MAX_OUTPUT_TOKENS,
    DEFAULT_GEMINI_TIMEOUT_SECONDS,
    parse_comma_separated_strings,
)

MIN_GEMINI_MAX_OUTPUT_TOKENS: Final[int] = 256
MAX_GEMINI_MAX_OUTPUT_TOKENS: Final[int] = 1_048_576
MIN_PROVIDER_TIMEOUT_SECONDS: Final[float] = 1.0
DEFAULT_OLLAMA_BASE_URL: Final[str] = "http://localhost:11434"
DEFAULT_OLLAMA_TIMEOUT_SECONDS: Final[float] = 300.0
DEFAULT_OLLAMA_WARMUP_TIMEOUT_SECONDS: Final[float] = 300.0
DEFAULT_OLLAMA_KEEP_ALIVE: Final[str] = "1h"
DEFAULT_GEMINI_WEB_URL: Final[str] = "https://gemini.google.com/"
DEFAULT_GEMINI_WEB_USER_DATA_DIR: Final[Path] = Path("~/.cache/cresmo/gemini_web_profile")
DEFAULT_GEMINI_WEB_TIMEOUT_SECONDS: Final[float] = 120.0
DEFAULT_GEMINI_WEB_BROWSER_CHANNEL: Final[str] = "chrome"
DEFAULT_TYPESAFE_BASE_URL: Final[str] = "https://api.typesafe.ai/v1"


class GeminiApiProviderSettings(BaseModel):
    """Immutable shared Google Gemini API credentials, fallback model, and inference limits."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    api_keys: Annotated[tuple[SecretStr, ...], NoDecode] = Field(
        default=(),
        description="Google Gemini API Keys for quota-aware failover and rotation.",
    )
    fallback_model: str = Field(
        default=DEFAULT_GEMINI_FALLBACK_MODEL,
        description="Fallback Gemini model variant if primary hits demand spikes or errors.",
    )
    max_output_tokens: int = Field(
        default=DEFAULT_GEMINI_MAX_OUTPUT_TOKENS,
        ge=MIN_GEMINI_MAX_OUTPUT_TOKENS,
        le=MAX_GEMINI_MAX_OUTPUT_TOKENS,
        description="Maximum output token ceiling (thinking + response tokens) for Gemini requests.",
    )
    timeout_seconds: float = Field(
        default=DEFAULT_GEMINI_TIMEOUT_SECONDS,
        ge=MIN_PROVIDER_TIMEOUT_SECONDS,
        description="HTTP/TCP socket timeout in seconds for Google Gemini API inference requests.",
    )

    @field_validator("api_keys", mode="before")
    @classmethod
    def _parse_api_keys(cls, value: Any) -> Any:
        """Normalize comma/JSON string, SecretStr, or sequence into tuple[SecretStr, ...]."""
        if isinstance(value, SecretStr):
            return (value,) if value.get_secret_value().strip() else ()
        if isinstance(value, str):
            return tuple(SecretStr(part) for part in parse_comma_separated_strings(value))
        if isinstance(value, (list, tuple)):
            secrets: list[SecretStr] = []
            for item in value:
                if isinstance(item, SecretStr):
                    if item.get_secret_value().strip():
                        secrets.append(item)
                elif isinstance(item, str) and item.strip():
                    secrets.append(SecretStr(item.strip()))
                else:
                    raise ValueError(f"Invalid Gemini API key entry: {item!r}")
            return tuple(secrets)
        return value

    def primary_api_key(self) -> SecretStr:
        """Return primary Gemini API key or empty SecretStr when unconfigured."""
        return self.api_keys[0] if self.api_keys else SecretStr("")


class OllamaProviderSettings(BaseModel):
    """Immutable shared local Ollama server connection and keep-alive settings."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    base_url: str = Field(
        default=DEFAULT_OLLAMA_BASE_URL,
        description="Local Ollama endpoint URL.",
    )
    timeout_seconds: float = Field(
        default=DEFAULT_OLLAMA_TIMEOUT_SECONDS,
        ge=MIN_PROVIDER_TIMEOUT_SECONDS,
        description="HTTP timeout in seconds for local Ollama inference requests.",
    )
    warmup_timeout_seconds: float = Field(
        default=DEFAULT_OLLAMA_WARMUP_TIMEOUT_SECONDS,
        ge=MIN_PROVIDER_TIMEOUT_SECONDS,
        description="Extended HTTP timeout in seconds for initial Ollama model preload into VRAM.",
    )
    keep_alive: str = Field(
        default=DEFAULT_OLLAMA_KEEP_ALIVE,
        description="Duration to keep the model loaded in Ollama VRAM/RAM (e.g. '1h', '60m', '-1').",
    )


class GeminiWebProviderSettings(BaseModel):
    """Immutable Playwright browser automation settings for optional Gemini Web synthesis."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    url: str = Field(
        default=DEFAULT_GEMINI_WEB_URL,
        description="Target Gemini Web application or Gem URL.",
    )
    user_data_dir: Path = Field(
        default=DEFAULT_GEMINI_WEB_USER_DATA_DIR,
        description="Persistent Chromium/Chrome user data directory preserving Google session.",
    )
    headless: bool = Field(
        default=False,
        description="Run Playwright browser context in headless mode.",
    )
    timeout_seconds: float = Field(
        default=DEFAULT_GEMINI_WEB_TIMEOUT_SECONDS,
        ge=MIN_PROVIDER_TIMEOUT_SECONDS,
        description="Maximum wait timeout in seconds for Gemini Web prompt response stabilization.",
    )
    keep_thread: bool = Field(
        default=False,
        description="Retain Gemini Web conversation thread instead of deleting it after capture.",
    )
    browser_channel: str | None = Field(
        default=DEFAULT_GEMINI_WEB_BROWSER_CHANNEL,
        description="Optional Playwright browser channel (e.g. 'chrome') before Chromium fallback.",
    )


class TypeSafeProviderSettings(BaseModel):
    """Immutable shared TypeSafe AI API credentials and endpoint URL."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    api_key: SecretStr = Field(
        default=SecretStr(""),
        description="TypeSafe AI API Key for System One Jev decision evaluations.",
    )
    base_url: str = Field(
        default=DEFAULT_TYPESAFE_BASE_URL,
        description="Base URL endpoint for TypeSafe AI API.",
    )


class LlmProvidersSettings(BaseModel):
    """Shared vendor connection and credential registry consumed across roles."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    gemini_api: GeminiApiProviderSettings = Field(default_factory=GeminiApiProviderSettings)
    ollama: OllamaProviderSettings = Field(default_factory=OllamaProviderSettings)
    gemini_web: GeminiWebProviderSettings = Field(default_factory=GeminiWebProviderSettings)
    typesafe: TypeSafeProviderSettings = Field(default_factory=TypeSafeProviderSettings)


def extract_non_empty_secrets(secrets: Sequence[SecretStr]) -> list[str]:
    """Return stripped non-empty secret string values from a SecretStr sequence."""
    extracted: list[str] = []
    for secret_value in secrets:
        stripped = secret_value.get_secret_value().strip()
        if stripped:
            extracted.append(stripped)
    return extracted


__all__ = [
    "GeminiApiProviderSettings",
    "GeminiWebProviderSettings",
    "LlmProvidersSettings",
    "OllamaProviderSettings",
    "TypeSafeProviderSettings",
    "extract_non_empty_secrets",
]
