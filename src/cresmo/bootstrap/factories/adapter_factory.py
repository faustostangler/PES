"""Adapter factory functions for media ingestion, Obsidian vault, embeddings, and preflight health.

Conforms to:
- ADR-001: Modular Monolith Domain Integrity
- ADR-004: Native Media Ingestion Decommissioning
- ADR-074: Hierarchical Immutable Settings & Pure Domain Policies (Strict ISP)
- ADR-079: Unified Two-Role LLM Architecture & Configurable Provider Chains
- ADR-080: Symmetric LlmSynthesis <-> LlmJudge & LlmProvidersSettings Decoupling
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

import structlog

from cresmo.application.ports import (
    ChannelTaxonomyPort,
    MetricsPort,
    ProcessRuntimePort,
    PromptProviderPort,
    TextEmbeddingPort,
)
from cresmo.application.services.preflight import PreflightConfig, PreflightHealthChecker
from cresmo.infrastructure.adapters.media.native_media_ingestion_adapter import (
    NativeMediaIngestionAdapter,
)
from cresmo.infrastructure.adapters.obsidian.adapter import ObsidianVaultAdapter
from cresmo.infrastructure.adapters.prompts.catalog import PromptCatalog, load_prompt_catalog
from cresmo.infrastructure.adapters.prompts.json_provider import JsonPromptProvider
from cresmo.infrastructure.adapters.prompts.langfuse_provider import LangfusePromptProvider
from cresmo.infrastructure.adapters.scrapers.header_generator import RandomHeaderGenerator
from cresmo.infrastructure.adapters.system.preflight_probe_adapter import PreflightProbeAdapter
from cresmo.infrastructure.adapters.system.process_runtime_adapter import (
    SystemProcessRuntimeAdapter,
)
from cresmo.infrastructure.adapters.taxonomy.json_taxonomy_adapter import (
    JsonTaxonomyCatalogAdapter,
    TaxonomyCatalogError,
)
from cresmo.infrastructure.config import (
    PROVIDER_GEMINI_API,
    PROVIDER_GEMINI_WEB,
    PROVIDER_OLLAMA,
    PROVIDER_TFIDF,
    CresmoSettings,
    GeminiApiProviderSettings,
    StorageSettings,
    extract_non_empty_secrets,
    resolve_shared_settings,
)
from cresmo.infrastructure.environment import discover_cookies_file
from cresmo.infrastructure.paths import find_workspace_root

if TYPE_CHECKING:
    from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool

logger = structlog.get_logger(__name__)


def _resolve_cookie_file(storage: StorageSettings, cookies_file: Path | None) -> Path | None:
    """Resolve active cookie file via pure infrastructure environment discovery."""
    return discover_cookies_file(
        data_dir=storage.data_dir,
        workspace_dir=find_workspace_root(),
        configured=cookies_file,
    )


def build_taxonomy_adapter(
    storage: StorageSettings | None = None,
) -> ChannelTaxonomyPort:
    """Instantiate ChannelTaxonomyPort backed by bundled or custom taxonomy JSON."""
    resolved = storage if storage is not None else resolve_shared_settings(None).storage
    return JsonTaxonomyCatalogAdapter(taxonomy_path=resolved.taxonomy_path)


def build_media_ingestion_adapter(
    settings: CresmoSettings | None = None,
    *,
    metrics_port: MetricsPort | None = None,
) -> NativeMediaIngestionAdapter:
    """Instantiate and wire NativeMediaIngestionAdapter with resolved settings and active cookies."""
    resolved = resolve_shared_settings(settings)
    header_generator = RandomHeaderGenerator(headers_path=resolved.storage.browser_headers_path)
    cookie_file = _resolve_cookie_file(resolved.storage, resolved.ingestion.cookies_file)
    taxonomy_port = build_taxonomy_adapter(resolved.storage)

    return NativeMediaIngestionAdapter(
        header_generator=header_generator,
        whisper_concurrency_limit=resolved.ingestion.workers.whisper,
        cookie_file=cookie_file,
        metrics_port=metrics_port,
        taxonomy_port=taxonomy_port,
        whisper_device=resolved.ingestion.whisper_device,
        whisper_compute_type=resolved.ingestion.whisper_compute_type,
        whisper_vad_filter=resolved.ingestion.whisper_vad_filter,
        whisper_model=resolved.ingestion.whisper_model,
        enable_rss_fast_path=resolved.ingestion.enable_rss_fast_path,
    )


def build_vault_adapter(
    storage: StorageSettings | None = None,
) -> ObsidianVaultAdapter:
    """Instantiate and wire ObsidianVaultAdapter from storage settings."""
    resolved = storage if storage is not None else resolve_shared_settings(None).storage
    return ObsidianVaultAdapter(
        vault_dir=resolved.vault_dir,
        data_dir=resolved.data_dir,
    )


def build_preflight_checker(
    settings: CresmoSettings | None = None,
    check_ffmpeg: bool = True,
) -> PreflightHealthChecker:
    """Construct PreflightHealthChecker with resolved settings."""
    resolved = resolve_shared_settings(settings)
    service_health_urls: dict[str, str] = {}
    if resolved.observability.runtime.enable_preflight_probes:
        langfuse = resolved.observability.langfuse
        if langfuse.public_key.strip() and langfuse.secret_key.get_secret_value().strip():
            service_health_urls["langfuse"] = langfuse.health_url
        prometheus = resolved.observability.prometheus
        if prometheus.enabled and prometheus.endpoint.strip():
            service_health_urls["prometheus"] = prometheus.ready_url

    require_gemini_api_key = (
        PROVIDER_GEMINI_API in resolved.llm_synthesis.providers
        or PROVIDER_GEMINI_API in resolved.llm_judge.providers
    )
    # Fail preflight only when gemini_web is the sole configured synthesis provider (ADR-082).
    require_gemini_web_profile = resolved.llm_synthesis.providers == (PROVIDER_GEMINI_WEB,)

    return PreflightHealthChecker(
        config=PreflightConfig(
            gemini_api_key=resolved.llm_providers.gemini_api.primary_api_key().get_secret_value(),
            vault_dir=resolved.storage.vault_dir,
            sqlite_ledger_path=resolved.storage.sqlite_ledger_path,
            check_ffmpeg=check_ffmpeg,
            require_gemini_api_key=require_gemini_api_key,
            gemini_web_user_data_dir=resolved.llm_providers.gemini_web.user_data_dir,
            require_gemini_web_profile=require_gemini_web_profile,
            service_health_urls=service_health_urls,
            probe_timeout_seconds=resolved.observability.runtime.preflight_probe_timeout_seconds,
        ),
        probe_port=PreflightProbeAdapter(),
    )


def build_prompt_provider(
    settings: CresmoSettings | None = None,
    langfuse_client: Any | None = None,
) -> PromptProviderPort:
    """Instantiate PromptProviderPort with Langfuse decorator and local Json fallback."""
    resolved = resolve_shared_settings(settings)
    fallback_provider = JsonPromptProvider(
        prompts_path=resolved.storage.prompts_path,
        skills_dir=resolved.storage.skills_dir,
        language=resolved.pipeline.language,
    )
    return LangfusePromptProvider(
        langfuse_client=langfuse_client,
        fallback_provider=fallback_provider,
        label=resolved.observability.langfuse.prompt_label,
    )


def build_gemini_api_credential_pool(
    gemini_api: GeminiApiProviderSettings | None = None,
) -> GeminiApiCredentialPool | None:
    """Instantiate a shared GeminiApiCredentialPool from configured API keys and timeout."""
    from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool

    resolved = (
        gemini_api
        if gemini_api is not None
        else resolve_shared_settings(None).llm_providers.gemini_api
    )
    api_keys = extract_non_empty_secrets(resolved.api_keys)
    if not api_keys:
        return None
    return GeminiApiCredentialPool(
        keys=api_keys,
        timeout=resolved.timeout_seconds,
    )


def build_embedding_adapter(
    settings: CresmoSettings | None = None,
    credential_pool: GeminiApiCredentialPool | None = None,
) -> TextEmbeddingPort:
    """Instantiate resilient text embedding adapter configured from application settings."""
    from cresmo.infrastructure.adapters.embeddings.gemini_embedding_adapter import (
        GeminiEmbeddingAdapter,
    )
    from cresmo.infrastructure.adapters.embeddings.ollama_embedding_adapter import (
        OllamaEmbeddingAdapter,
    )
    from cresmo.infrastructure.adapters.embeddings.resilient_embedding_adapter import (
        ResilientEmbeddingAdapter,
    )
    from cresmo.infrastructure.adapters.embeddings.tfidf_embedding_adapter import (
        TfidfEmbeddingAdapter,
    )

    resolved = resolve_shared_settings(settings)
    embedding_settings = resolved.embeddings
    provider = embedding_settings.provider

    if provider == PROVIDER_TFIDF:
        return TfidfEmbeddingAdapter()

    if provider == PROVIDER_OLLAMA:
        ollama_adapter = OllamaEmbeddingAdapter(
            base_url=resolved.llm_providers.ollama.base_url,
            model=embedding_settings.ollama_model,
            timeout_seconds=resolved.llm_providers.ollama.timeout_seconds,
        )
        return ResilientEmbeddingAdapter(ollama_adapter, TfidfEmbeddingAdapter())

    if provider == PROVIDER_GEMINI_API:
        gemini_settings = resolved.llm_providers.gemini_api
        api_keys = extract_non_empty_secrets(gemini_settings.api_keys)
        if credential_pool is None and not api_keys:
            return TfidfEmbeddingAdapter()
        gemini_adapter = GeminiEmbeddingAdapter(
            model_name=embedding_settings.gemini_model,
            dimensions=embedding_settings.gemini_dimensions,
            credential_pool=credential_pool,
            api_keys=api_keys or None,
            timeout_seconds=gemini_settings.timeout_seconds,
        )
        return ResilientEmbeddingAdapter(gemini_adapter, TfidfEmbeddingAdapter())

    logger.warning(
        "Unknown embedding_provider configured; falling back to local TF-IDF adapter.",
        embedding_provider=provider,
    )
    return TfidfEmbeddingAdapter()


def build_process_runtime_adapter() -> ProcessRuntimePort:
    """Instantiate OS-backed ProcessRuntimePort adapter."""
    return SystemProcessRuntimeAdapter()


def build_local_prompt_provider() -> JsonPromptProvider:
    """Instantiate local manifest + Markdown JsonPromptProvider for seeding/CLI helpers."""
    return JsonPromptProvider()


def load_local_prompt_catalog(prompts_path: Path | None = None) -> PromptCatalog:
    """Load validated local PromptCatalog via bootstrap boundary."""
    return load_prompt_catalog(path=prompts_path)


def validate_taxonomy_prompt_sets(
    taxonomy_port: ChannelTaxonomyPort,
    catalog: PromptCatalog,
) -> None:
    """Fail fast if any taxonomy entry declares an explicit prompt_set missing from PromptCatalog."""
    available = ", ".join(s.value for s in catalog.prompt_sets)
    for entry in taxonomy_port.iter_entries():
        if entry.has_explicit_prompt_set and not catalog.has_prompt_set(entry.prompt_set):
            raise TaxonomyCatalogError(
                f"Taxonomy domain '{entry.domain}' declares explicit prompt_set "
                f"'{entry.prompt_set.value}', which does not exist in PromptCatalog "
                f"(available sets: [{available}])."
            )


def validate_storage_taxonomy_prompt_sets(storage: Any) -> None:
    """Validate taxonomy-to-prompt-catalog cross-references from StorageSettings (ADR-085)."""
    raw_tax = getattr(storage, "taxonomy_path", None)
    raw_prompts = getattr(storage, "prompts_path", None)
    taxonomy_path = raw_tax if isinstance(raw_tax, Path) else None
    prompts_path = raw_prompts if isinstance(raw_prompts, Path) else None
    validate_taxonomy_prompt_sets(
        JsonTaxonomyCatalogAdapter(taxonomy_path=taxonomy_path),
        load_prompt_catalog(path=prompts_path),
    )
