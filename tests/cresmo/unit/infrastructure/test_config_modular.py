"""Hermetic unit tests for hierarchical immutable config sub-models and nested .env loading."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

import cresmo.infrastructure.config as cresmo_config
from cresmo.infrastructure.config import (
    CresmoSettings,
    EmbeddingSettings,
    GeminiApiProviderSettings,
    GeminiWebProviderSettings,
    LangfuseSettings,
    LlmJudgeGeminiApiSettings,
    LlmJudgeOllamaSettings,
    LlmJudgeSettings,
    LlmJudgeTypeSafeSettings,
    LlmProvidersSettings,
    LlmSynthesisGeminiApiSettings,
    LlmSynthesisOllamaSettings,
    LlmSynthesisSettings,
    ObservabilitySettings,
    OllamaProviderSettings,
    PipelineSettings,
    SaturationSettings,
    StageBudgetsSettings,
    StorageSettings,
    TypeSafeProviderSettings,
    WorkerPoolSettings,
    get_shared_settings,
    reset_shared_settings,
    resolve_shared_settings,
)
from cresmo.infrastructure.config.catalog import (
    DEFAULT_BENCHMARK_MODELS as CATALOG_DEFAULT_BENCHMARK_MODELS,
)
from cresmo.infrastructure.config.catalog import (
    DEFAULT_GEMINI_MODEL as CATALOG_DEFAULT_GEMINI_MODEL,
)
from cresmo.infrastructure.config.catalog import (
    DEFAULT_JUDGE_PASS_THRESHOLD as CATALOG_DEFAULT_JUDGE_PASS_THRESHOLD,
)
from cresmo.infrastructure.config.catalog import (
    DEFAULT_LANGFUSE_ENVIRONMENT as CATALOG_DEFAULT_LANGFUSE_ENVIRONMENT,
)
from cresmo.infrastructure.config.catalog import (
    DEFAULT_LANGFUSE_PROMPT_LABEL as CATALOG_DEFAULT_LANGFUSE_PROMPT_LABEL,
)
from cresmo.infrastructure.config.catalog import (
    DEFAULT_SYNTHESIS_GEMINI_MODEL as CATALOG_DEFAULT_SYNTHESIS_GEMINI_MODEL,
)
from cresmo.infrastructure.config.catalog import (
    DEFAULT_SYNTHESIS_OLLAMA_MODEL as CATALOG_DEFAULT_SYNTHESIS_OLLAMA_MODEL,
)
from cresmo.infrastructure.config.catalog import (
    GEMINI_FREE_TIER_MODELS as CATALOG_GEMINI_FREE_TIER_MODELS,
)
from cresmo.infrastructure.config.catalog import (
    GEMINI_THINKING_LEVELS as CATALOG_GEMINI_THINKING_LEVELS,
)
from cresmo.infrastructure.config.catalog import (
    LANGFUSE_ENVIRONMENT_PATTERN as CATALOG_LANGFUSE_ENVIRONMENT_PATTERN,
)


class TestModularExports:
    """Validate __all__ completeness and direct catalog constant alignment."""

    def test_catalog_exports_and_dunder_all(self) -> None:
        assert cresmo_config.DEFAULT_GEMINI_MODEL == CATALOG_DEFAULT_GEMINI_MODEL
        assert (
            cresmo_config.DEFAULT_SYNTHESIS_GEMINI_MODEL == CATALOG_DEFAULT_SYNTHESIS_GEMINI_MODEL
        )
        assert (
            cresmo_config.DEFAULT_SYNTHESIS_OLLAMA_MODEL == CATALOG_DEFAULT_SYNTHESIS_OLLAMA_MODEL
        )
        assert cresmo_config.DEFAULT_BENCHMARK_MODELS == CATALOG_DEFAULT_BENCHMARK_MODELS
        assert cresmo_config.DEFAULT_JUDGE_PASS_THRESHOLD == CATALOG_DEFAULT_JUDGE_PASS_THRESHOLD
        assert cresmo_config.DEFAULT_LANGFUSE_ENVIRONMENT == CATALOG_DEFAULT_LANGFUSE_ENVIRONMENT
        assert cresmo_config.DEFAULT_LANGFUSE_PROMPT_LABEL == CATALOG_DEFAULT_LANGFUSE_PROMPT_LABEL
        assert cresmo_config.GEMINI_FREE_TIER_MODELS == CATALOG_GEMINI_FREE_TIER_MODELS
        assert cresmo_config.GEMINI_THINKING_LEVELS == CATALOG_GEMINI_THINKING_LEVELS
        assert cresmo_config.LANGFUSE_ENVIRONMENT_PATTERN == CATALOG_LANGFUSE_ENVIRONMENT_PATTERN

    def test_catalog_helpers_and_edge_cases(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import importlib.metadata

        from cresmo.infrastructure.config.catalog import (
            parse_comma_separated_strings,
            parse_provider_chain,
            resolve_default_pipeline_version,
        )

        monkeypatch.setattr(
            importlib.metadata,
            "version",
            lambda name: "9.8.7" if name == "pes" else "0",
        )
        assert resolve_default_pipeline_version() == "cresmo:v9.8.7"

        def _not_found(_name: str) -> str:
            raise importlib.metadata.PackageNotFoundError("pes")

        monkeypatch.setattr(importlib.metadata, "version", _not_found)
        assert resolve_default_pipeline_version() == "cresmo:v0.0.0-dev"

        assert parse_comma_separated_strings('[" a ", "  ", "", "b"]') == ("a", "b")
        assert parse_comma_separated_strings([" a ", "   ", "", "b"]) == ("a", "b")

        with pytest.raises(ValueError):
            parse_comma_separated_strings("[not-valid-json")

        with pytest.raises(ValueError) as empty_chain_exc:
            parse_provider_chain([" ", ""])
        assert str(empty_chain_exc.value) == "Provider chain must contain at least one provider."

        expected = {
            "CresmoSettings",
            "EmbeddingSettings",
            "GeminiApiProviderSettings",
            "GeminiWebProviderSettings",
            "IngestionSettings",
            "LangfuseSettings",
            "LlmJudgeGeminiApiSettings",
            "LlmJudgeOllamaSettings",
            "LlmJudgeProviderName",
            "LlmJudgeSettings",
            "LlmJudgeTypeSafeSettings",
            "LlmProvidersSettings",
            "LlmSynthesisGeminiApiSettings",
            "LlmSynthesisOllamaSettings",
            "LlmSynthesisProviderName",
            "LlmSynthesisSettings",
            "LoggingSettings",
            "ObservabilitySettings",
            "OllamaProviderSettings",
            "PipelineSettings",
            "PrometheusSettings",
            "RuntimeTelemetrySettings",
            "SaturationSettings",
            "StageBudgetsSettings",
            "StorageSettings",
            "TypeSafeProviderSettings",
            "WorkerPoolSettings",
            "get_shared_settings",
            "reset_shared_settings",
            "resolve_shared_settings",
        }
        assert expected.issubset(set(cresmo_config.__all__))
        for removed_export in (
            "LlmSettings",
            "JudgeSettings",
            "GeminiSettings",
            "OllamaSettings",
            "GeminiWebSettings",
            "JudgeGeminiSettings",
            "JudgeOllamaSettings",
            "TypeSafeSettings",
            "SynthesisProviderName",
            "JudgeProviderName",
        ):
            assert not hasattr(cresmo_config, removed_export)


class TestLlmProvidersAndSynthesisSettings:
    """Validate LlmProvidersSettings, LlmSynthesisSettings, and EmbeddingSettings."""

    def test_providers_and_synthesis_defaults_and_immutability(self) -> None:
        providers = LlmProvidersSettings()
        assert providers.gemini_api.api_keys == ()
        assert providers.gemini_api.primary_api_key() == SecretStr("")
        assert providers.gemini_api.fallback_model == "gemini-3.6-flash"
        assert providers.gemini_api.max_output_tokens == 32_768
        assert providers.gemini_api.timeout_seconds == 300.0
        assert providers.ollama.base_url == "http://localhost:11434"
        assert providers.ollama.timeout_seconds == 300.0
        assert providers.ollama.warmup_timeout_seconds == 300.0
        assert providers.ollama.keep_alive == "1h"
        assert providers.gemini_web.url == "https://gemini.google.com/"
        assert providers.gemini_web.headless is False
        assert providers.gemini_web.timeout_seconds == 120.0
        assert providers.gemini_web.keep_thread is False
        assert providers.gemini_web.browser_channel == "chrome"
        assert providers.typesafe.api_key == SecretStr("")
        assert providers.typesafe.base_url == "https://api.typesafe.ai/v1"

        synthesis = LlmSynthesisSettings()
        assert synthesis.providers == ("gemini_web", "gemini_api", "ollama")
        assert synthesis.gemini_api.model == "gemini-3.5-flash-lite"
        assert synthesis.gemini_api.thinking_level == "low"
        assert synthesis.ollama.model == "qwen2.5:7b"
        assert synthesis.ollama.num_predict == 0
        assert synthesis.ollama.indexing_temperature == 0.2

        csv_synth = LlmSynthesisSettings(providers=" OLLAMA , Gemini_Web, ollama ")  # type: ignore[arg-type]
        assert csv_synth.providers == ("ollama", "gemini_web")

        with pytest.raises(ValidationError):
            LlmSynthesisSettings.model_validate({"providers": ""})
        with pytest.raises(ValidationError):
            LlmSynthesisSettings.model_validate({"providers": ["unknown"]})
        with pytest.raises(ValidationError):
            LlmProvidersSettings.model_validate({"unknown_key": "boom"})
        with pytest.raises(ValidationError):
            LlmSynthesisSettings.model_validate({"unknown_key": "boom"})

        with pytest.raises(ValidationError):
            synthesis.gemini_api.model = "other"  # type: ignore[misc]
        with pytest.raises(ValidationError):
            providers.gemini_api.fallback_model = "other"  # type: ignore[misc]

    def test_gemini_api_keys_parsing_modes(self) -> None:
        from_csv = GeminiApiProviderSettings(api_keys="key-one, key-two , , key-three")  # type: ignore[arg-type]
        assert [k.get_secret_value() for k in from_csv.api_keys] == [
            "key-one",
            "key-two",
            "key-three",
        ]
        assert from_csv.primary_api_key().get_secret_value() == "key-one"

        from_json = GeminiApiProviderSettings(api_keys='["j-1", "j-2"]')  # type: ignore[arg-type]
        assert [k.get_secret_value() for k in from_json.api_keys] == ["j-1", "j-2"]

        from_secret = GeminiApiProviderSettings(api_keys=SecretStr("solo"))  # type: ignore[arg-type]
        assert [k.get_secret_value() for k in from_secret.api_keys] == ["solo"]

        empty_secret = GeminiApiProviderSettings(api_keys=SecretStr("   "))  # type: ignore[arg-type]
        assert empty_secret.api_keys == ()

        from_seq = GeminiApiProviderSettings(api_keys=(SecretStr("s1"), SecretStr(" "), "s2"))  # type: ignore[arg-type]
        assert [k.get_secret_value() for k in from_seq.api_keys] == ["s1", "s2"]

        with pytest.raises(ValidationError):
            GeminiApiProviderSettings.model_validate({"api_keys": [123]})

    def test_thinking_level_bounds_and_ollama_temperature_bounds(self) -> None:
        normalized = LlmSynthesisGeminiApiSettings(thinking_level=" HIGH ")  # type: ignore[arg-type]
        assert normalized.thinking_level == "high"

        with pytest.raises(ValidationError):
            LlmSynthesisGeminiApiSettings.model_validate({"thinking_level": "ultra"})

        low = LlmSynthesisOllamaSettings(indexing_temperature=0.0)
        high = LlmSynthesisOllamaSettings(indexing_temperature=2.0)
        assert low.indexing_temperature == 0.0
        assert high.indexing_temperature == 2.0

        for invalid in (
            {"indexing_temperature": -0.1},
            {"indexing_temperature": 2.1},
            {"num_predict": -1},
        ):
            with pytest.raises(ValidationError):
                LlmSynthesisOllamaSettings.model_validate(invalid)

        for invalid_prov in (
            {"max_output_tokens": 255},
            {"timeout_seconds": 0.5},
        ):
            with pytest.raises(ValidationError):
                GeminiApiProviderSettings.model_validate(invalid_prov)

        with pytest.raises(ValidationError):
            OllamaProviderSettings.model_validate({"timeout_seconds": 0.5})
        with pytest.raises(ValidationError):
            GeminiWebProviderSettings.model_validate({"timeout_seconds": 0.5})
        with pytest.raises(ValidationError):
            TypeSafeProviderSettings.model_validate({"unknown_key": "boom"})

    def test_embedding_settings_defaults_and_normalization(self) -> None:
        emb = EmbeddingSettings()
        assert emb.provider == "gemini_api"
        assert emb.gemini_model == "gemini-embedding-001"
        assert emb.gemini_dimensions == 768
        assert emb.ollama_model == "nomic-embed-text"

        assert EmbeddingSettings(provider=" OLLAMA ").provider == "ollama"  # type: ignore[arg-type]
        assert EmbeddingSettings(provider=" TfIdF ").provider == "tfidf"  # type: ignore[arg-type]

        with pytest.raises(ValidationError):
            EmbeddingSettings.model_validate({"provider": "unknown"})
        with pytest.raises(ValidationError):
            EmbeddingSettings.model_validate({"gemini_dimensions": 0})


class TestObservabilitySettings:
    """Validate ObservabilitySettings, Langfuse environment regex, and runtime controls."""

    def test_defaults(self) -> None:
        obs = ObservabilitySettings()
        assert obs.langfuse.host == "https://cloud.langfuse.com"
        assert obs.langfuse.environment == "staging"
        assert obs.langfuse.prompt_label == "production"
        assert obs.langfuse.timeout_seconds == 30
        assert obs.prometheus.enabled is True
        assert obs.prometheus.endpoint == "http://localhost:9090"
        assert obs.logging.level == "WARNING"
        assert obs.logging.format == "json"
        assert obs.runtime.pipeline_version.startswith("cresmo:v")
        assert obs.runtime.git_sha is None
        assert obs.runtime.anonymization_enabled is True
        assert obs.runtime.enable_preflight_probes is True
        assert obs.runtime.preflight_probe_timeout_seconds == 2.0

    def test_langfuse_environment_validation(self) -> None:
        assert LangfuseSettings(environment="  Production ").environment == "production"
        assert LangfuseSettings(environment="a" * 40).environment == "a" * 40

        for invalid in (
            "",
            "   ",
            "langfuse",
            "langfuse-prod",
            "a" * 41,
            "prod/1",
            "prod.1",
            "prod env",
        ):
            with pytest.raises(ValidationError):
                LangfuseSettings(environment=invalid)


class TestStorageAndIngestionSettings:
    """Validate StorageSettings derived paths and IngestionSettings worker pool math."""

    def test_storage_derived_paths(self, tmp_path: Path) -> None:
        data_dir = tmp_path / "lake"
        vault_dir = tmp_path / "obsidian"
        storage = StorageSettings(data_dir=data_dir, vault_dir=vault_dir)

        assert storage.raw_dir == data_dir / "raw"
        assert storage.master_dir == data_dir / "master"
        assert storage.index_path == vault_dir / "_index.json"
        assert storage.mocs_dir == vault_dir / "MOCs"
        assert storage.sqlite_ledger_path == data_dir / "cresmo_ledger.db"
        assert storage.playlist_path == data_dir / "playlist.txt"
        assert storage.playlist_priority_path == data_dir / "playlist-priority.txt"
        assert storage.priority_texts_dir == data_dir / "priority"

    def test_worker_pool_frozen_multiples_and_overrides(self) -> None:
        default_workers = WorkerPoolSettings()
        assert default_workers.whisper == 1
        assert default_workers.channel_discovery == 10
        assert default_workers.discovery_queue_maxsize == 50

        scaled = WorkerPoolSettings(whisper=3)
        assert scaled.channel_discovery == 30

        explicit = WorkerPoolSettings(whisper=3, channel_discovery=11)
        assert explicit.channel_discovery == 11

        with pytest.raises(ValidationError):
            scaled.whisper = 99  # type: ignore[misc]

        with pytest.raises(ValidationError):
            WorkerPoolSettings.model_validate({"discovery_queue_maxsize": 0})

    def test_ingestion_cookies_file_default(self) -> None:
        from cresmo.infrastructure.config import IngestionSettings

        assert IngestionSettings().cookies_file is None


class TestPipelineAndLlmJudgeSettings:
    """Validate StageBudgetsSettings, SaturationSettings, and LlmJudgeSettings."""

    def test_stage_budgets_and_saturation_bounds(self) -> None:
        budgets = StageBudgetsSettings()
        assert budgets.expansion_max_passes == 5
        assert budgets.long_expander_max_passes == 7
        assert budgets.raw_index_max_attempts == 2

        for bad in (0, 11):
            with pytest.raises(ValidationError):
                StageBudgetsSettings.model_validate({"expansion_max_passes": bad})
            with pytest.raises(ValidationError):
                StageBudgetsSettings.model_validate({"long_expander_max_passes": bad})

        sat = SaturationSettings(
            lexical_threshold=1.0,
            max_word_delta=0.0,
            semantic_threshold=1.0,
            sliding_window_sentences=3,
            sliding_window_overlap=2,
        )
        assert sat.to_domain_thresholds().sliding_window_overlap == 2

        for payload in (
            {"lexical_threshold": 0.0},
            {"lexical_threshold": 1.01},
            {"max_word_delta": -0.01},
            {"semantic_threshold": 0.0},
            {"max_novel_paragraphs": -1},
            {"long_unit_word_cutoff": 0},
            {"sliding_window_sentences": 0},
            {"sliding_window_overlap": -1},
            {"sliding_window_sentences": 3, "sliding_window_overlap": 3},
        ):
            with pytest.raises(ValidationError):
                SaturationSettings.model_validate(payload)

    def test_llm_judge_settings_and_benchmark_models(self) -> None:
        judge = LlmJudgeSettings()
        assert judge.typesafe == LlmJudgeTypeSafeSettings()
        assert judge.gemini_api == LlmJudgeGeminiApiSettings()
        assert judge.ollama == LlmJudgeOllamaSettings()
        assert judge.ollama.model == "qwen2.5:7b"
        assert judge.typesafe.model == "jev-latest"
        assert judge.providers == ("gemini_api", "ollama")
        assert judge.blocking is False
        assert judge.max_attempts == 2
        assert judge.pass_threshold == 0.9
        assert judge.benchmark_models == (
            "gemini_api:gemini-3.5-flash-lite",
            "gemini_api:gemini-3.8-flash",
            "gemini_api:gemini-4-hydrogen",
        )

        custom = LlmJudgeSettings(
            providers="typesafe, ollama, typesafe",  # type: ignore[arg-type]
            benchmark_models="gemini_api:gemini-3.5-flash-lite, ollama:qwen2.5:14b",  # type: ignore[arg-type]
            gemini_api=LlmJudgeGeminiApiSettings(thinking_level=" XHIGH "),  # type: ignore[arg-type]
            ollama=LlmJudgeOllamaSettings(model="deepseek-r1:14b"),
            typesafe=LlmJudgeTypeSafeSettings(model="jev-v2"),
        )
        assert custom.providers == ("typesafe", "ollama")
        assert custom.benchmark_models == (
            "gemini_api:gemini-3.5-flash-lite",
            "ollama:qwen2.5:14b",
        )
        assert custom.gemini_api.thinking_level == "xhigh"
        assert custom.ollama.model == "deepseek-r1:14b"
        assert custom.typesafe.model == "jev-v2"

        with pytest.raises(ValidationError):
            LlmJudgeOllamaSettings.model_validate({"unknown_key": "boom"})
        with pytest.raises(ValidationError):
            LlmJudgeTypeSafeSettings.model_validate({"unknown_key": "boom"})
        with pytest.raises(ValidationError):
            custom.ollama.model = "other"  # type: ignore[misc]

        with pytest.raises(ValidationError):
            LlmJudgeSettings.model_validate({"providers": []})
        with pytest.raises(ValidationError):
            LlmJudgeSettings.model_validate({"providers": ["gemini_web"]})
        with pytest.raises(ValidationError):
            LlmJudgeSettings.model_validate({"max_attempts": 0})
        with pytest.raises(ValidationError):
            LlmJudgeSettings.model_validate({"pass_threshold": 1.1})


class TestNestedEnvLoadingAndSharedResolution:
    """Validate CRESMO_*__* .env loading across all 8 sections and singleton helpers."""

    def test_nested_env_file_loads_all_eight_sections(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        env_data_dir = tmp_path / "env_data"
        env_vault_dir = tmp_path / "env_vault"
        custom_env = tmp_path / "nested.env"
        custom_env.write_text(
            "\n".join(
                [
                    "CRESMO_LLM_PROVIDERS__GEMINI_API__API_KEYS=nested-k1,nested-k2",
                    "CRESMO_LLM_PROVIDERS__GEMINI_API__FALLBACK_MODEL=gemini-3.8-flash",
                    "CRESMO_LLM_PROVIDERS__OLLAMA__BASE_URL=http://localhost:11435",
                    "CRESMO_LLM_PROVIDERS__TYPESAFE__API_KEY=ts-secret-1",
                    "CRESMO_LLM_SYNTHESIS__PROVIDERS=ollama,gemini_api",
                    "CRESMO_LLM_SYNTHESIS__GEMINI_API__THINKING_LEVEL=medium",
                    "CRESMO_LLM_SYNTHESIS__OLLAMA__MODEL=qwen2.5:32b",
                    "CRESMO_EMBEDDINGS__PROVIDER=tfidf",
                    "CRESMO_PIPELINE__BATCH_SIZE=8",
                    "CRESMO_PIPELINE__STAGES__EXPANSION_MAX_PASSES=9",
                    "CRESMO_PIPELINE__SATURATION__SEMANTIC_THRESHOLD=0.92",
                    "CRESMO_LLM_JUDGE__PROVIDERS=typesafe,ollama",
                    "CRESMO_LLM_JUDGE__BENCHMARK_MODELS=gemini_api:gemini-3.5-flash-lite,ollama:qwen2.5:14b",
                    "CRESMO_LLM_JUDGE__OLLAMA__MODEL=deepseek-r1:14b",
                    "CRESMO_LLM_JUDGE__TYPESAFE__MODEL=jev-custom",
                    "CRESMO_LLM_JUDGE__BLOCKING=true",
                    "CRESMO_LLM_JUDGE__MAX_ATTEMPTS=4",
                    "CRESMO_INGESTION__WORKERS__WHISPER=2",
                    f"CRESMO_STORAGE__DATA_DIR={env_data_dir}",
                    f"CRESMO_STORAGE__VAULT_DIR={env_vault_dir}",
                    "CRESMO_OBSERVABILITY__RUNTIME__PIPELINE_VERSION=cresmo:v77-nested",
                    "CRESMO_OBSERVABILITY__RUNTIME__GIT_SHA=nestedsha123",
                    "CRESMO_OBSERVABILITY__LANGFUSE__HOST=https://nested.langfuse.local",
                    "CRESMO_OBSERVABILITY__LANGFUSE__ENVIRONMENT=qa-env_1",
                    "CRESMO_OBSERVABILITY__LOGGING__LEVEL=DEBUG",
                    "CRESMO_OBSERVABILITY__LOGGING__FORMAT=text",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        # Clear any ambient CRESMO_* overrides from shell
        for env_key in (
            "CRESMO_LLM_PROVIDERS__GEMINI_API__API_KEYS",
            "CRESMO_LLM_PROVIDERS__GEMINI_API__FALLBACK_MODEL",
            "CRESMO_LLM_PROVIDERS__OLLAMA__BASE_URL",
            "CRESMO_LLM_PROVIDERS__TYPESAFE__API_KEY",
            "CRESMO_LLM_SYNTHESIS__PROVIDERS",
            "CRESMO_LLM_SYNTHESIS__GEMINI_API__THINKING_LEVEL",
            "CRESMO_LLM_SYNTHESIS__OLLAMA__MODEL",
            "CRESMO_EMBEDDINGS__PROVIDER",
            "CRESMO_PIPELINE__BATCH_SIZE",
            "CRESMO_PIPELINE__STAGES__EXPANSION_MAX_PASSES",
            "CRESMO_PIPELINE__SATURATION__SEMANTIC_THRESHOLD",
            "CRESMO_LLM_JUDGE__PROVIDERS",
            "CRESMO_LLM_JUDGE__BENCHMARK_MODELS",
            "CRESMO_LLM_JUDGE__OLLAMA__MODEL",
            "CRESMO_LLM_JUDGE__TYPESAFE__MODEL",
            "CRESMO_LLM_JUDGE__BLOCKING",
            "CRESMO_LLM_JUDGE__MAX_ATTEMPTS",
            "CRESMO_INGESTION__WORKERS__WHISPER",
            "CRESMO_STORAGE__DATA_DIR",
            "CRESMO_STORAGE__VAULT_DIR",
            "CRESMO_OBSERVABILITY__RUNTIME__PIPELINE_VERSION",
            "CRESMO_OBSERVABILITY__RUNTIME__GIT_SHA",
            "CRESMO_OBSERVABILITY__LANGFUSE__HOST",
            "CRESMO_OBSERVABILITY__LANGFUSE__ENVIRONMENT",
            "CRESMO_OBSERVABILITY__LOGGING__LEVEL",
            "CRESMO_OBSERVABILITY__LOGGING__FORMAT",
        ):
            monkeypatch.delenv(env_key, raising=False)

        settings = CresmoSettings(_env_file=custom_env)

        assert [k.get_secret_value() for k in settings.llm_providers.gemini_api.api_keys] == [
            "nested-k1",
            "nested-k2",
        ]
        assert settings.llm_providers.gemini_api.fallback_model == "gemini-3.8-flash"
        assert settings.llm_providers.ollama.base_url == "http://localhost:11435"
        assert settings.llm_providers.typesafe.api_key == SecretStr("ts-secret-1")
        assert settings.llm_synthesis.providers == ("ollama", "gemini_api")
        assert settings.llm_synthesis.gemini_api.thinking_level == "medium"
        assert settings.llm_synthesis.ollama.model == "qwen2.5:32b"
        assert settings.embeddings.provider == "tfidf"
        assert settings.pipeline.batch_size == 8
        assert settings.pipeline.stages.expansion_max_passes == 9
        assert settings.pipeline.saturation.semantic_threshold == 0.92
        assert settings.llm_judge.providers == ("typesafe", "ollama")
        assert settings.llm_judge.benchmark_models == (
            "gemini_api:gemini-3.5-flash-lite",
            "ollama:qwen2.5:14b",
        )
        assert settings.llm_judge.ollama.model == "deepseek-r1:14b"
        assert settings.llm_judge.typesafe.model == "jev-custom"
        assert settings.llm_judge.blocking is True
        assert settings.llm_judge.max_attempts == 4
        assert settings.ingestion.workers.whisper == 2
        assert settings.ingestion.workers.channel_discovery == 20
        assert settings.storage.data_dir == env_data_dir
        assert settings.storage.vault_dir == env_vault_dir
        assert settings.observability.runtime.pipeline_version == "cresmo:v77-nested"
        assert settings.observability.runtime.git_sha == "nestedsha123"
        assert settings.observability.langfuse.host == "https://nested.langfuse.local"
        assert settings.observability.langfuse.environment == "qa-env_1"
        assert settings.observability.logging.level == "DEBUG"
        assert settings.observability.logging.format == "text"

    def test_shared_settings_caching_reset_and_override(self) -> None:
        reset_shared_settings()
        try:
            first = get_shared_settings()
            second = get_shared_settings()
            assert first is second
            assert resolve_shared_settings() is first
            assert resolve_shared_settings(None) is first

            explicit = CresmoSettings(_env_file=None, pipeline=PipelineSettings(batch_size=42))
            assert resolve_shared_settings(explicit) is explicit

            reset_shared_settings()
            third = get_shared_settings()
            assert third is not first
        finally:
            reset_shared_settings()
