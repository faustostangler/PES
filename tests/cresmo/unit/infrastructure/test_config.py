"""Hermetic unit tests for hierarchical CresmoSettings, policy translators, and Anchor Marker resolution."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

from cresmo.domain.value_objects import (
    CompendiumRolloverPolicy,
    DiscoveryPolicy,
    SaturationThresholds,
    StageExecutionPolicy,
)
from cresmo.infrastructure.config import (
    CresmoSettings,
    EmbeddingSettings,
    IngestionSettings,
    LlmJudgeSettings,
    LlmProvidersSettings,
    LlmSynthesisOllamaSettings,
    LlmSynthesisSettings,
    ObservabilitySettings,
    PipelineSettings,
    StorageSettings,
)
from cresmo.infrastructure.paths import find_workspace_root


class TestAnchorMarkerResolution:
    """Validate resilient Anchor Marker workspace root discovery."""

    def test_find_workspace_root_discovers_pyproject_toml(self) -> None:
        root = find_workspace_root()
        assert (root / "pyproject.toml").exists()
        assert root.is_dir()

    def test_find_workspace_root_from_nested_directory(self) -> None:
        nested_path = Path(__file__).resolve()
        root = find_workspace_root(nested_path)
        assert (root / "pyproject.toml").exists()

    def test_find_workspace_root_with_simulated_synthetic_anchor(self, tmp_path: Path) -> None:
        repo_dir = tmp_path / "synthetic_repo"
        sub_dir = repo_dir / "a" / "b" / "c" / "d" / "e"
        sub_dir.mkdir(parents=True)
        (repo_dir / "pyproject.toml").touch()

        discovered = find_workspace_root(sub_dir)
        assert discovered == repo_dir

    def test_find_workspace_root_fallback_when_no_anchor(self, tmp_path: Path) -> None:
        leaf_dir = tmp_path / "l1" / "l2" / "l3" / "l4"
        leaf_dir.mkdir(parents=True)
        fallback = find_workspace_root(leaf_dir)
        assert fallback == leaf_dir.resolve().parents[3]


class TestCresmoSettingsRoot:
    """Validate composed root defaults, immutability, policy translators, and env overrides."""

    def test_default_tree_structure_and_zero_legacy_shims(self) -> None:
        settings = CresmoSettings(_env_file=None)

        assert isinstance(settings.llm_providers, LlmProvidersSettings)
        assert isinstance(settings.llm_synthesis, LlmSynthesisSettings)
        assert isinstance(settings.llm_judge, LlmJudgeSettings)
        assert isinstance(settings.embeddings, EmbeddingSettings)
        assert isinstance(settings.pipeline, PipelineSettings)
        assert isinstance(settings.ingestion, IngestionSettings)
        assert isinstance(settings.storage, StorageSettings)
        assert isinstance(settings.observability, ObservabilitySettings)
        assert not hasattr(settings, "llm")
        assert not hasattr(settings, "judge")

        # Storage defaults anchored to workspace
        assert settings.storage.data_dir.name == "data"
        assert settings.storage.vault_dir.name == "vault"
        assert settings.storage.raw_dir == settings.storage.data_dir / "raw"
        assert settings.storage.master_dir == settings.storage.data_dir / "master"
        assert settings.storage.index_path == settings.storage.vault_dir / "_index.json"
        assert settings.storage.sqlite_ledger_path == settings.storage.data_dir / "cresmo_ledger.db"
        assert not hasattr(settings.storage, "enriched_dir")
        assert not hasattr(settings.storage, "fluid_dir")

        # Zero legacy flat attributes or ClassVar mirrors
        for removed in (
            "DEFAULT_GEMINI_MODEL",
            "DEFAULT_LANGUAGE",
            "gemini_model",
            "gemini_api_key",
            "max_retries",
            "judge_calibration_models",
            "generator_benchmark_models",
            "vault_dir",
            "data_dir",
            "batch_size",
            "llm",
            "judge",
        ):
            assert not hasattr(settings, removed)
            assert not hasattr(CresmoSettings, removed)

    def test_env_file_centralized_to_workspace_root_ssot(self) -> None:
        env_file = CresmoSettings.model_config.get("env_file")
        expected = str(find_workspace_root() / ".env")
        assert isinstance(env_file, str)
        assert env_file == expected
        assert "vault" not in env_file
        assert "data" not in env_file

    def test_root_is_frozen_and_nested_models_forbid_extra(self) -> None:
        settings = CresmoSettings(_env_file=None)
        with pytest.raises(ValidationError):
            settings.pipeline = PipelineSettings()  # type: ignore[misc]

        with pytest.raises(ValidationError):
            LlmProvidersSettings.model_validate({"unknown_key": "boom"})

        with pytest.raises(ValidationError):
            LlmSynthesisSettings.model_validate({"unknown_key": "boom"})

        with pytest.raises(ValidationError):
            LlmJudgeSettings.model_validate({"unknown_key": "boom"})

        with pytest.raises(ValidationError):
            PipelineSettings.model_validate({"unknown_key": 123})

    def test_policy_translators_produce_pure_domain_value_objects(self, tmp_path: Path) -> None:
        settings = CresmoSettings(
            _env_file=None,
            llm_synthesis=LlmSynthesisSettings(
                ollama=LlmSynthesisOllamaSettings(indexing_temperature=0.45)
            ),
            pipeline=PipelineSettings(
                concat_max_words=120_000,
                stages={"expansion_max_passes": 4, "long_expander_max_passes": 9},  # type: ignore[arg-type]
                saturation={"semantic_threshold": 0.91},  # type: ignore[arg-type]
            ),
            llm_judge=LlmJudgeSettings(blocking=True, max_attempts=3),
            ingestion=IngestionSettings(
                days_lookback=30,
                enable_channel_crawler=True,
                workers={"whisper": 2, "discovery_queue_maxsize": 25},  # type: ignore[arg-type]
            ),
            storage=StorageSettings(data_dir=tmp_path / "data", vault_dir=tmp_path / "vault"),
        )

        stage_policy = settings.to_stage_execution_policy()
        assert stage_policy == StageExecutionPolicy(
            expansion_max_passes=4,
            long_expander_max_passes=9,
            judge_max_attempts=3,
            judge_blocking=True,
            saturation_thresholds=SaturationThresholds(semantic_similarity_threshold=0.91),
        )

        discovery_policy = settings.to_discovery_policy()
        assert discovery_policy == DiscoveryPolicy(
            lookback_days=30,
            discovery_workers=20,
            queue_maxsize=25,
            enable_channel_crawler=True,
        )

        rollover_policy = settings.to_compendium_rollover_policy()
        assert rollover_policy == CompendiumRolloverPolicy(max_words=120_000)

    def test_ensure_directories_creates_all_dirs_and_is_idempotent(self, tmp_path: Path) -> None:
        settings = CresmoSettings(
            _env_file=None,
            storage=StorageSettings(data_dir=tmp_path / "data", vault_dir=tmp_path / "vault"),
        )
        settings.ensure_directories()
        settings.ensure_directories()

        for expected in (
            settings.storage.data_dir,
            settings.storage.vault_dir,
            settings.storage.mocs_dir,
            settings.storage.raw_dir,
            settings.storage.data_dir / "fluid_prose",
            settings.storage.data_dir / "gap_filler",
            settings.storage.data_dir / "long_expander",
            settings.storage.data_dir / "wide_expander",
            settings.storage.master_dir,
            settings.storage.priority_texts_dir,
        ):
            assert expected.is_dir()

    def test_nested_env_override_for_gemini_api_keys_and_workers(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("CRESMO_LLM_PROVIDERS__GEMINI_API__API_KEYS", "k-env-1, k-env-2")
        monkeypatch.setenv("CRESMO_INGESTION__WORKERS__WHISPER", "3")
        monkeypatch.delenv("CRESMO_INGESTION__WORKERS__CHANNEL_DISCOVERY", raising=False)

        settings = CresmoSettings(_env_file=None)
        assert settings.llm_providers.gemini_api.api_keys == (
            SecretStr("k-env-1"),
            SecretStr("k-env-2"),
        )
        assert settings.llm_providers.gemini_api.primary_api_key().get_secret_value() == "k-env-1"
        assert settings.ingestion.workers.whisper == 3
        assert settings.ingestion.workers.channel_discovery == 30

    def test_ingestion_high_throughput_media_settings_defaults_and_overrides(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        defaults = CresmoSettings(_env_file=None)
        assert defaults.ingestion.whisper_device == "auto"
        assert defaults.ingestion.whisper_compute_type == "auto"
        assert defaults.ingestion.whisper_vad_filter is True
        assert defaults.ingestion.enable_rss_fast_path is True

        monkeypatch.setenv("CRESMO_INGESTION__WHISPER_DEVICE", "cuda")
        monkeypatch.setenv("CRESMO_INGESTION__WHISPER_COMPUTE_TYPE", "float16")
        monkeypatch.setenv("CRESMO_INGESTION__WHISPER_VAD_FILTER", "false")
        monkeypatch.setenv("CRESMO_INGESTION__ENABLE_RSS_FAST_PATH", "false")

        overridden = CresmoSettings(_env_file=None)
        assert overridden.ingestion.whisper_device == "cuda"
        assert overridden.ingestion.whisper_compute_type == "float16"
        assert overridden.ingestion.whisper_vad_filter is False
        assert overridden.ingestion.enable_rss_fast_path is False

        with pytest.raises(ValidationError):
            IngestionSettings.model_validate({"whisper_device": "tpu"})

        with pytest.raises(ValidationError):
            IngestionSettings.model_validate({"whisper_compute_type": "bf16"})
