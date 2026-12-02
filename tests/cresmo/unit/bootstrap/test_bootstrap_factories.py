"""Unit tests for bootstrap factory modules.

Verifies adapter, llm_synthesis, llm_judge, telemetry, settings, and use case factory wiring
in isolation adhering to Hexagonal Architecture and Humble Object presentation pattern.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from pydantic import SecretStr

from cresmo.application.ports import (
    NoOpMetricsPort,
    NoOpTelemetryPort,
)
from cresmo.application.services.preflight import PreflightHealthChecker
from cresmo.application.use_cases.concat_master import ConcatMasterUseCase
from cresmo.application.use_cases.discovery.discover_batch_sources import (
    DiscoverBatchSourcesUseCase,
)
from cresmo.application.use_cases.indexing.index_raw_transcripts import IndexRawTranscriptsUseCase
from cresmo.application.use_cases.unify_duplicate_notes import UnifyDuplicateNotesUseCase
from cresmo.bootstrap.factories.adapter_factory import (
    _resolve_cookie_file,
    build_embedding_adapter,
    build_gemini_api_credential_pool,
    build_preflight_checker,
    build_prompt_provider,
    build_vault_adapter,
)
from cresmo.bootstrap.factories.llm_judge_factory import build_llm_judge_adapter
from cresmo.bootstrap.factories.llm_synthesis_factory import (
    build_critique_adapter,
    build_llm_synthesis_adapter,
)
from cresmo.bootstrap.factories.llm_wiring import LlmWiringContext
from cresmo.bootstrap.factories.telemetry_factory import (
    _build_mask_hook,
    _build_should_export_span,
    _clean_langfuse_env,
    build_anonymizer_adapter,
    build_metrics_adapter,
    build_telemetry_adapter,
    probe_langfuse_ready,
)
from cresmo.bootstrap.factories.use_case_factory import (
    build_concat_master_use_case,
    build_discover_batch_sources_use_case,
    build_index_raw_use_case,
    build_unify_duplicates_use_case,
)
from cresmo.infrastructure.adapters.anonymization.anonymizer_adapter import (
    NoOpAnonymizerAdapter,
    RegexAnonymizerAdapter,
)
from cresmo.infrastructure.adapters.embeddings.gemini_embedding_adapter import (
    GeminiEmbeddingAdapter,
)
from cresmo.infrastructure.adapters.embeddings.ollama_embedding_adapter import (
    OllamaEmbeddingAdapter,
)
from cresmo.infrastructure.adapters.embeddings.resilient_embedding_adapter import (
    ResilientEmbeddingAdapter,
)
from cresmo.infrastructure.adapters.embeddings.tfidf_embedding_adapter import TfidfEmbeddingAdapter
from cresmo.infrastructure.adapters.llm_judge.fallback_judge import FallbackLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_judge.gemini_judge import GeminiLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_judge.metrics_decorator import MetricsLlmJudgeDecorator
from cresmo.infrastructure.adapters.llm_judge.ollama_judge import OllamaLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_judge.preflight_decorator import (
    MechanicalPreflightLlmJudgeDecorator,
)
from cresmo.infrastructure.adapters.llm_judge.telemetry_decorator import TelemetryLlmJudgeDecorator
from cresmo.infrastructure.adapters.llm_judge.typesafe_judge import TypeSafeLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_providers.gemini_common import (
    GeminiAdapterConfig,
    GeminiCredentials,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_pool import GeminiApiCredentialPool
from cresmo.infrastructure.adapters.llm_synthesis.critique_adapter import LlmCritiqueAdapter
from cresmo.infrastructure.adapters.llm_synthesis.fallback_synthesis import (
    FallbackLlmSynthesisAdapter,
)
from cresmo.infrastructure.adapters.llm_synthesis.gemini_synthesis import GeminiLlmSynthesisAdapter
from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (
    GeminiWebLlmSynthesisAdapter,
)
from cresmo.infrastructure.adapters.llm_synthesis.metrics_decorator import (
    MetricsLlmSynthesisDecorator,
)
from cresmo.infrastructure.adapters.llm_synthesis.ollama_synthesis import OllamaLlmSynthesisAdapter
from cresmo.infrastructure.adapters.metrics.otlp_metrics_adapter import (
    OtlpMetricsAdapter,
)
from cresmo.infrastructure.adapters.obsidian.adapter import ObsidianVaultAdapter
from cresmo.infrastructure.adapters.prompts.json_provider import JsonPromptProvider
from cresmo.infrastructure.adapters.prompts.langfuse_provider import LangfusePromptProvider
from cresmo.infrastructure.adapters.telemetry.opentelemetry_adapter import (
    OpenTelemetryAdapter,
)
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
    PrometheusSettings,
    RuntimeTelemetrySettings,
    StorageSettings,
    TypeSafeProviderSettings,
    get_shared_settings,
    reset_shared_settings,
    resolve_shared_settings,
)


@pytest.fixture
def mock_settings(tmp_path: Path) -> CresmoSettings:
    """Provide isolated hierarchical test settings instance."""
    return CresmoSettings(
        _env_file=None,
        llm_providers=LlmProvidersSettings(
            gemini_api=GeminiApiProviderSettings(api_keys=(SecretStr("test-key-1"),)),
            typesafe=TypeSafeProviderSettings(api_key=SecretStr("test-typesafe-key")),
        ),
        observability=ObservabilitySettings(
            langfuse=LangfuseSettings(
                public_key="pk-test",
                secret_key=SecretStr("sk-test"),
                host="http://localhost:3000",
            ),
        ),
        storage=StorageSettings(
            vault_dir=tmp_path / "vault",
            data_dir=tmp_path / "data",
        ),
    )


class TestSettingsFactory:
    """Hermetic unit tests for settings factory."""

    def test_resolve_shared_settings(self, mock_settings: CresmoSettings) -> None:
        reset_shared_settings()
        resolved = resolve_shared_settings(mock_settings)
        assert resolved is mock_settings

        shared = resolve_shared_settings(None)
        assert isinstance(shared, CresmoSettings)

    def test_get_and_reset_shared_settings(self) -> None:
        reset_shared_settings()
        s1 = get_shared_settings()
        s2 = get_shared_settings()
        assert s1 is s2
        reset_shared_settings()


class TestTelemetryFactory:
    """Hermetic unit tests for telemetry factory."""

    def test_probe_langfuse_ready_localhost_fallback(self) -> None:
        with patch(
            "cresmo.bootstrap.factories.telemetry_factory.probe_http_endpoint",
            side_effect=[False, True],
        ) as mock_probe:
            assert probe_langfuse_ready("http://localhost:3000/") is True
            assert mock_probe.call_count == 2
            mock_probe.assert_any_call(
                "http://localhost:3000/api/public/health", timeout_seconds=2.0
            )
            mock_probe.assert_any_call(
                "http://127.0.0.1:3000/api/public/health", timeout_seconds=2.0
            )

        with patch(
            "cresmo.bootstrap.factories.telemetry_factory.probe_http_endpoint",
            return_value=False,
        ) as mock_probe_remote:
            assert probe_langfuse_ready("https://cloud.langfuse.com") is False
            mock_probe_remote.assert_called_once_with(
                "https://cloud.langfuse.com/api/public/health", timeout_seconds=2.0
            )

    def test_clean_langfuse_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        for var in (
            "LANGFUSE_PUBLIC_KEY",
            "LANGFUSE_SECRET_KEY",
            "LANGFUSE_HOST",
            "LANGFUSE_TRACING_ENVIRONMENT",
            "OTEL_EXPORTER_OTLP_TIMEOUT",
        ):
            monkeypatch.setenv(var, "dummy")
        _clean_langfuse_env()
        import os

        for var in (
            "LANGFUSE_PUBLIC_KEY",
            "LANGFUSE_SECRET_KEY",
            "LANGFUSE_HOST",
            "LANGFUSE_TRACING_ENVIRONMENT",
            "OTEL_EXPORTER_OTLP_TIMEOUT",
        ):
            assert var not in os.environ

    def test_build_should_export_span(self) -> None:
        predicate = _build_should_export_span()
        with patch(
            "cresmo.bootstrap.factories.telemetry_factory.is_default_export_span",
            return_value=False,
        ):
            cresmo_span = MagicMock()
            cresmo_span.instrumentation_scope.name = "cresmo.pipeline"
            assert predicate(cresmo_span) is True

            other_span = MagicMock()
            other_span.instrumentation_scope.name = "httpx"
            assert predicate(other_span) is False

    def test_build_mask_hook(self) -> None:
        assert _build_mask_hook(None) is None
        anonymizer = RegexAnonymizerAdapter()
        hook = _build_mask_hook(anonymizer)
        assert hook is not None

    def test_build_anonymizer_adapter(self) -> None:
        disabled = ObservabilitySettings(
            runtime=RuntimeTelemetrySettings(anonymization_enabled=False)
        )
        assert isinstance(build_anonymizer_adapter(disabled), NoOpAnonymizerAdapter)

        enabled = ObservabilitySettings(
            runtime=RuntimeTelemetrySettings(anonymization_enabled=True)
        )
        assert isinstance(build_anonymizer_adapter(enabled), RegexAnonymizerAdapter)

    def test_build_metrics_adapter(self) -> None:
        disabled = ObservabilitySettings(prometheus=PrometheusSettings(enabled=False))
        assert isinstance(build_metrics_adapter(disabled), NoOpMetricsPort)

        enabled = ObservabilitySettings(
            prometheus=PrometheusSettings(enabled=True),
            runtime=RuntimeTelemetrySettings(enable_preflight_probes=False),
        )
        assert isinstance(build_metrics_adapter(enabled), OtlpMetricsAdapter)

    def test_build_telemetry_adapter_disabled(self, mock_settings: CresmoSettings) -> None:
        adapter = build_telemetry_adapter(mock_settings.observability)
        assert isinstance(adapter, NoOpTelemetryPort)

    def test_build_telemetry_adapter_wires_dynamic_version_and_git_sha(self) -> None:
        obs = ObservabilitySettings(
            runtime=RuntimeTelemetrySettings(git_sha="12345678abcdef"),
        )
        mock_langfuse = MagicMock()
        adapter = build_telemetry_adapter(obs, langfuse_client=mock_langfuse)
        assert isinstance(adapter, OpenTelemetryAdapter)
        assert adapter._pipeline_version == obs.runtime.pipeline_version
        assert adapter._git_sha == "12345678"


class TestAdapterAndRoleFactories:
    """Hermetic unit tests for adapter, synthesis, and judge factories."""

    def test_resolve_cookie_file(self, tmp_path: Path, mock_settings: CresmoSettings) -> None:
        workspace_root = tmp_path / "workspace"
        workspace_root.mkdir(parents=True, exist_ok=True)

        with patch(
            "cresmo.bootstrap.factories.adapter_factory.find_workspace_root",
            return_value=workspace_root,
        ):
            assert _resolve_cookie_file(mock_settings.storage, None) is None

            ws_cookies = workspace_root / ".yt_dlp_cookies.txt"
            ws_cookies.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
            assert _resolve_cookie_file(mock_settings.storage, None) == ws_cookies

            cookie_file = tmp_path / "data" / "cookies.txt"
            cookie_file.parent.mkdir(parents=True, exist_ok=True)
            cookie_file.write_text("test cookies", encoding="utf-8")
            assert _resolve_cookie_file(mock_settings.storage, None) == cookie_file

    def test_segregated_settings_accepted_by_isp_factories(self, tmp_path: Path) -> None:
        """Verify segregated sub-settings work without instantiating full CresmoSettings (ADR-074)."""
        storage = StorageSettings(
            data_dir=tmp_path / "data",
            vault_dir=tmp_path / "vault",
        )
        gemini_prov = GeminiApiProviderSettings(api_keys=(SecretStr("isp-key-1"),))
        obs = ObservabilitySettings(
            runtime=RuntimeTelemetrySettings(anonymization_enabled=False),
            prometheus=PrometheusSettings(enabled=False),
            langfuse=LangfuseSettings(public_key=""),
        )

        assert isinstance(build_vault_adapter(storage), ObsidianVaultAdapter)
        assert build_gemini_api_credential_pool(gemini_prov) is not None
        assert isinstance(build_anonymizer_adapter(obs), NoOpAnonymizerAdapter)
        assert isinstance(build_metrics_adapter(obs), NoOpMetricsPort)
        assert isinstance(build_telemetry_adapter(obs), NoOpTelemetryPort)

    def test_build_vault_adapter(self, mock_settings: CresmoSettings) -> None:
        vault = build_vault_adapter(mock_settings.storage)
        assert isinstance(vault, ObsidianVaultAdapter)

    def test_build_llm_synthesis_adapter_providers_and_overrides(
        self, mock_settings: CresmoSettings
    ) -> None:
        default_synth = build_llm_synthesis_adapter(mock_settings)
        assert isinstance(default_synth, FallbackLlmSynthesisAdapter)
        assert len(default_synth.providers) == 3

        gemini_synth = build_llm_synthesis_adapter(mock_settings, providers=("gemini_api",))
        assert isinstance(gemini_synth, GeminiLlmSynthesisAdapter)

        ollama_synth = build_llm_synthesis_adapter(mock_settings, providers=("ollama",))
        assert isinstance(ollama_synth, OllamaLlmSynthesisAdapter)

        web_synth = build_llm_synthesis_adapter(mock_settings, providers=("gemini_web",))
        assert isinstance(web_synth, GeminiWebLlmSynthesisAdapter)

        chain = build_llm_synthesis_adapter(
            mock_settings,
            providers=("gemini_api", "gemini_web", "ollama"),
            wiring=LlmWiringContext(metrics_port=NoOpMetricsPort()),
        )
        assert isinstance(chain, FallbackLlmSynthesisAdapter)
        assert all(isinstance(p, MetricsLlmSynthesisDecorator) for p in chain.providers)
        assert isinstance(chain.providers[0]._inner, GeminiLlmSynthesisAdapter)
        assert isinstance(chain.providers[1]._inner, GeminiWebLlmSynthesisAdapter)
        assert isinstance(chain.providers[2]._inner, OllamaLlmSynthesisAdapter)

        with pytest.raises(ValueError, match="At least one synthesis provider"):
            build_llm_synthesis_adapter(mock_settings, providers=())

    def test_build_critique_adapter(self, mock_settings: CresmoSettings) -> None:
        llm_synthesis_port = build_llm_synthesis_adapter(mock_settings, providers=("ollama",))
        critique = build_critique_adapter(llm_synthesis_port=llm_synthesis_port)
        assert isinstance(critique, LlmCritiqueAdapter)
        assert critique.llm_synthesis_port is llm_synthesis_port

    def test_build_prompt_provider_json(self, mock_settings: CresmoSettings) -> None:
        provider = build_prompt_provider(mock_settings)
        assert isinstance(provider, LangfusePromptProvider)
        assert isinstance(provider._fallback, JsonPromptProvider)

    def test_build_preflight_checker_conditional_gemini_key(self, tmp_path: Path) -> None:
        ollama_only = CresmoSettings(
            _env_file=None,
            llm_synthesis=LlmSynthesisSettings(providers=("ollama",)),
            llm_judge=LlmJudgeSettings(providers=("ollama",)),
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
        )
        checker_no_key = build_preflight_checker(ollama_only, check_ffmpeg=False)
        assert isinstance(checker_no_key, PreflightHealthChecker)
        assert checker_no_key.check_all().is_healthy is True

        web_profile_dir = tmp_path / "web_profile"
        web_only = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_web=GeminiWebProviderSettings(user_data_dir=web_profile_dir),
            ),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_web",)),
            llm_judge=LlmJudgeSettings(providers=("ollama",)),
            storage=StorageSettings(vault_dir=tmp_path / "vault2", data_dir=tmp_path / "data2"),
        )
        web_unauth_res = build_preflight_checker(web_only, check_ffmpeg=False).check_all()
        assert web_unauth_res.is_healthy is False
        assert any("cresmo login-web" in err for err in web_unauth_res.errors)
        assert not any("GEMINI_API_KEY" in err for err in web_unauth_res.errors)

        import contextlib
        import sqlite3

        cookies_db = web_profile_dir / "Default" / "Cookies"
        cookies_db.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(cookies_db)) as conn:
            conn.execute("CREATE TABLE cookies (host_key TEXT, name TEXT)")
            conn.execute(
                "INSERT INTO cookies (host_key, name) VALUES ('.google.com', '__Secure-1PSID')"
            )
            conn.commit()
        assert build_preflight_checker(web_only, check_ffmpeg=False).check_all().is_healthy is True

        web_with_fallback = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_web=GeminiWebProviderSettings(user_data_dir=tmp_path / "unauth_web_profile"),
            ),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_web", "ollama")),
            llm_judge=LlmJudgeSettings(providers=("ollama",)),
            storage=StorageSettings(vault_dir=tmp_path / "vault2b", data_dir=tmp_path / "data2b"),
        )
        assert (
            build_preflight_checker(web_with_fallback, check_ffmpeg=False).check_all().is_healthy
            is True
        )

        gemini_judge_only = CresmoSettings(
            _env_file=None,
            llm_synthesis=LlmSynthesisSettings(providers=("ollama",)),
            llm_judge=LlmJudgeSettings(providers=("gemini_api", "ollama")),
            storage=StorageSettings(vault_dir=tmp_path / "vault3", data_dir=tmp_path / "data3"),
        )
        res = build_preflight_checker(gemini_judge_only, check_ffmpeg=False).check_all()
        assert res.is_healthy is False
        assert any("GEMINI_API_KEY" in err for err in res.errors)

    def test_build_gemini_api_credential_pool_uses_settings_and_handles_empty_keys(self) -> None:
        """Verify build_gemini_api_credential_pool uses configured keys/timeout or returns None."""
        gemini_api = GeminiApiProviderSettings(
            api_keys=(SecretStr("KEY_A"), SecretStr("KEY_B")),
            timeout_seconds=240.0,
        )
        pool = build_gemini_api_credential_pool(gemini_api)
        assert isinstance(pool, GeminiApiCredentialPool)
        assert pool.key_count == 2
        assert pool.timeout == 240.0

        empty_gemini = GeminiApiProviderSettings(api_keys=())
        assert build_gemini_api_credential_pool(empty_gemini) is None

    def test_factories_reuse_injected_credential_pool(self, tmp_path: Path) -> None:
        """Verify synthesis and judge factories reuse injected credential_pool."""
        settings = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(api_keys="KEY_1,KEY_2"),  # type: ignore[arg-type]
            ),
            storage=StorageSettings(vault_dir=tmp_path / "vault"),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_api",)),
            llm_judge=LlmJudgeSettings(providers=("gemini_api",)),
        )
        shared_pool = GeminiApiCredentialPool(keys=["KEY_1", "KEY_2"], timeout=120.0)

        synth = build_llm_synthesis_adapter(
            settings,
            wiring=LlmWiringContext(credential_pool=shared_pool),
        )
        assert isinstance(synth, GeminiLlmSynthesisAdapter)
        assert synth._pool is shared_pool

        judge = build_llm_judge_adapter(
            settings,
            enable_fallback=False,
            wiring=LlmWiringContext(credential_pool=shared_pool),
        )
        assert isinstance(judge, TelemetryLlmJudgeDecorator)
        assert isinstance(judge._inner_judge, MechanicalPreflightLlmJudgeDecorator)
        assert isinstance(judge._inner_judge._inner_judge, GeminiLlmJudgeAdapter)
        assert judge._inner_judge._inner_judge._pool is shared_pool

    def test_factories_propagate_thinking_level_and_max_output_tokens(self, tmp_path: Path) -> None:
        """Verify synthesis and judge factories propagate thinking_level, max_output_tokens, and model_override."""
        settings = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(
                    api_keys=(SecretStr("KEY_THINKING_1"),),
                    max_output_tokens=16_384,
                ),
            ),
            llm_synthesis=LlmSynthesisSettings(
                providers=("gemini_api",),
                gemini_api=LlmSynthesisGeminiApiSettings(thinking_level="minimal"),
            ),
            storage=StorageSettings(vault_dir=tmp_path / "vault"),
            llm_judge=LlmJudgeSettings(
                providers=("gemini_api",),
                gemini_api=LlmJudgeGeminiApiSettings(thinking_level="medium"),
            ),
        )

        synth = build_llm_synthesis_adapter(settings)
        assert isinstance(synth, GeminiLlmSynthesisAdapter)
        assert synth.thinking_level == "minimal"
        assert synth.max_output_tokens == 16_384

        overridden = build_llm_synthesis_adapter(
            settings, providers=("gemini_api",), model_override="gemini-3.6-flash"
        )
        assert isinstance(overridden, GeminiLlmSynthesisAdapter)
        assert overridden.model == "gemini-3.6-flash"
        assert overridden.thinking_level == "minimal"
        assert overridden.max_output_tokens == 16_384

        judge = build_llm_judge_adapter(settings, enable_fallback=False)
        assert isinstance(judge, TelemetryLlmJudgeDecorator)
        assert isinstance(judge._inner_judge, MechanicalPreflightLlmJudgeDecorator)
        primary_judge = judge._inner_judge._inner_judge
        assert isinstance(primary_judge, GeminiLlmJudgeAdapter)
        assert primary_judge.thinking_level == "medium"
        assert primary_judge.max_output_tokens == 16_384


class TestLlmJudgeFactory:
    """Hermetic unit tests for llm_judge_factory."""

    def test_build_llm_judge_adapter_gemini(self, mock_settings: CresmoSettings) -> None:
        cfg = mock_settings.model_copy(
            update={
                "llm_judge": mock_settings.llm_judge.model_copy(
                    update={"providers": ("gemini_api",)}
                )
            }
        )
        judge = build_llm_judge_adapter(cfg, enable_fallback=False)
        assert isinstance(judge, TelemetryLlmJudgeDecorator)
        assert isinstance(judge._inner_judge, MechanicalPreflightLlmJudgeDecorator)
        assert isinstance(judge._inner_judge._inner_judge, GeminiLlmJudgeAdapter)

    def test_build_llm_judge_adapter_ollama(self, mock_settings: CresmoSettings) -> None:
        cfg = mock_settings.model_copy(
            update={
                "llm_judge": mock_settings.llm_judge.model_copy(update={"providers": ("ollama",)})
            }
        )
        judge = build_llm_judge_adapter(cfg, enable_fallback=False)
        assert isinstance(judge, TelemetryLlmJudgeDecorator)
        assert isinstance(judge._inner_judge, MechanicalPreflightLlmJudgeDecorator)
        assert isinstance(judge._inner_judge._inner_judge, OllamaLlmJudgeAdapter)

    def test_build_llm_judge_adapter_typesafe(self, mock_settings: CresmoSettings) -> None:
        cfg = mock_settings.model_copy(
            update={
                "llm_judge": mock_settings.llm_judge.model_copy(update={"providers": ("typesafe",)})
            }
        )
        judge = build_llm_judge_adapter(cfg, enable_fallback=False)
        assert isinstance(judge, TelemetryLlmJudgeDecorator)
        assert isinstance(judge._inner_judge, MechanicalPreflightLlmJudgeDecorator)
        assert isinstance(judge._inner_judge._inner_judge, TypeSafeLlmJudgeAdapter)

    def test_build_llm_judge_adapter_multi_provider_and_metrics_wiring(
        self, mock_settings: CresmoSettings
    ) -> None:
        metrics_port = NoOpMetricsPort()
        judge = build_llm_judge_adapter(
            mock_settings,
            providers=("typesafe", "gemini_api", "ollama"),
            enable_fallback=True,
            wiring=LlmWiringContext(metrics_port=metrics_port),
        )
        assert isinstance(judge, TelemetryLlmJudgeDecorator)
        assert isinstance(judge._inner_judge, MechanicalPreflightLlmJudgeDecorator)
        fallback_chain = judge._inner_judge._inner_judge
        assert isinstance(fallback_chain, FallbackLlmJudgeAdapter)
        assert len(fallback_chain.providers) == 3
        assert all(isinstance(p, MetricsLlmJudgeDecorator) for p in fallback_chain.providers)
        assert isinstance(fallback_chain.providers[0]._inner, TypeSafeLlmJudgeAdapter)
        assert isinstance(fallback_chain.providers[1]._inner, GeminiLlmJudgeAdapter)
        assert isinstance(fallback_chain.providers[2]._inner, OllamaLlmJudgeAdapter)

        with pytest.raises(ValueError, match="At least one judge provider"):
            build_llm_judge_adapter(mock_settings, providers=())

    def test_build_llm_judge_adapter_with_telemetry(self, mock_settings: CresmoSettings) -> None:
        telemetry_port = NoOpTelemetryPort()
        judge = build_llm_judge_adapter(
            mock_settings,
            enable_fallback=False,
            wiring=LlmWiringContext(telemetry_port=telemetry_port),
        )
        assert isinstance(judge, TelemetryLlmJudgeDecorator)
        assert judge._telemetry is telemetry_port


class TestUseCaseFactory:
    """Hermetic unit tests for use case factory."""

    def test_build_index_raw_use_case(self, mock_settings: CresmoSettings) -> None:
        use_case = build_index_raw_use_case(settings=mock_settings)
        assert isinstance(use_case, IndexRawTranscriptsUseCase)

    def test_build_index_raw_use_case_shares_gemini_credential_pool(self, tmp_path: Path) -> None:
        """Verify build_index_raw_use_case shares one GeminiApiCredentialPool across synthesis and judge."""
        settings = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(api_keys="KEY_IDX_1,KEY_IDX_2"),  # type: ignore[arg-type]
            ),
            storage=StorageSettings(vault_dir=tmp_path / "vault"),
            llm_judge=LlmJudgeSettings(providers=("gemini_api", "ollama")),
        )
        use_case = build_index_raw_use_case(
            settings=settings, llm_synthesis_providers=("gemini_api",)
        )

        assert isinstance(use_case.llm_synthesis_port, GeminiLlmSynthesisAdapter)
        assert isinstance(use_case.llm_judge_port, TelemetryLlmJudgeDecorator)
        preflight = use_case.llm_judge_port._inner_judge
        assert isinstance(preflight, MechanicalPreflightLlmJudgeDecorator)
        composite = preflight._inner_judge
        assert isinstance(composite, FallbackLlmJudgeAdapter)
        assert isinstance(composite.providers[0], GeminiLlmJudgeAdapter)
        assert use_case.llm_synthesis_port._pool is composite.providers[0]._pool

    def test_build_concat_master_use_case(self, mock_settings: CresmoSettings) -> None:
        use_case = build_concat_master_use_case(settings=mock_settings)
        assert isinstance(use_case, ConcatMasterUseCase)

    def test_build_unify_duplicates_use_case(self, mock_settings: CresmoSettings) -> None:
        use_case = build_unify_duplicates_use_case(settings=mock_settings)
        assert isinstance(use_case, UnifyDuplicateNotesUseCase)

    def test_build_discover_batch_sources_use_case(self, mock_settings: CresmoSettings) -> None:
        use_case = build_discover_batch_sources_use_case(settings=mock_settings)
        assert isinstance(use_case, DiscoverBatchSourcesUseCase)

    def test_build_embedding_adapter_wires_timeouts_and_providers(self, tmp_path: Path) -> None:
        gemini_settings = CresmoSettings(
            _env_file=None,
            storage=StorageSettings(vault_dir=tmp_path / "vault"),
            embeddings=EmbeddingSettings(provider="gemini_api"),
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(
                    api_keys=(SecretStr("key-emb-1"),), timeout_seconds=45.0
                ),
            ),
        )
        gemini_wrapped = build_embedding_adapter(settings=gemini_settings)
        assert isinstance(gemini_wrapped, ResilientEmbeddingAdapter)
        assert isinstance(gemini_wrapped.primary, GeminiEmbeddingAdapter)
        assert gemini_wrapped.primary.timeout_seconds == 45.0

        ollama_settings = CresmoSettings(
            _env_file=None,
            storage=StorageSettings(vault_dir=tmp_path / "vault"),
            embeddings=EmbeddingSettings(provider="ollama"),
            llm_providers=LlmProvidersSettings(
                ollama=OllamaProviderSettings(timeout_seconds=12.5),
            ),
        )
        ollama_wrapped = build_embedding_adapter(settings=ollama_settings)
        assert isinstance(ollama_wrapped, ResilientEmbeddingAdapter)
        assert isinstance(ollama_wrapped.primary, OllamaEmbeddingAdapter)
        assert ollama_wrapped.primary.timeout_seconds == 12.5

        tfidf_settings = CresmoSettings(
            _env_file=None,
            storage=StorageSettings(vault_dir=tmp_path / "vault"),
            embeddings=EmbeddingSettings(provider="tfidf"),
        )
        assert isinstance(build_embedding_adapter(settings=tfidf_settings), TfidfEmbeddingAdapter)


class TestFactoryMutationBlindage:
    """Exhaustive parameter-forwarding and boundary assertions for synthesis and judge factories."""

    def test_synthesis_factory_exact_argument_forwarding_and_errors(self, tmp_path: Path) -> None:
        custom_dir = tmp_path / "web_profile"
        settings = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(
                    api_keys=(SecretStr("k-syn-1"), SecretStr("k-syn-2")),
                    fallback_model="gemini-fallback-custom",
                    max_output_tokens=12_345,
                    timeout_seconds=77.5,
                ),
                ollama=OllamaProviderSettings(
                    base_url="http://ollama-syn:11434",
                    timeout_seconds=88.0,
                    warmup_timeout_seconds=199.0,
                    keep_alive="30m",
                ),
                gemini_web=GeminiWebProviderSettings(
                    url="https://gemini.google.com/app",
                    user_data_dir=custom_dir,
                    headless=True,
                    timeout_seconds=66.0,
                    keep_thread=True,
                    browser_channel="chromium",
                ),
            ),
            llm_synthesis=LlmSynthesisSettings(
                gemini_api=LlmSynthesisGeminiApiSettings(
                    model="gemini-synth-custom",
                    thinking_level="high",
                ),
                ollama=LlmSynthesisOllamaSettings(
                    model="qwen-synth-custom",
                    num_predict=4096,
                    indexing_temperature=0.55,
                ),
            ),
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
        )
        telemetry = NoOpTelemetryPort()
        metrics = NoOpMetricsPort()
        pool = GeminiApiCredentialPool(keys=["k-syn-1", "k-syn-2"], timeout=77.5)

        with pytest.raises(ValueError, match=r"^At least one synthesis provider is required\.$"):
            build_llm_synthesis_adapter(settings, providers=())

        with pytest.raises(ValueError, match=r"^Unsupported synthesis provider: 'bogus'\.$"):
            build_llm_synthesis_adapter(settings, providers=("bogus",))  # type: ignore[arg-type]

        gem_wrapped = build_llm_synthesis_adapter(
            settings,
            providers=("gemini_api",),
            wiring=LlmWiringContext(
                telemetry_port=telemetry,
                credential_pool=pool,
                metrics_port=metrics,
            ),
        )
        assert isinstance(gem_wrapped, MetricsLlmSynthesisDecorator)
        assert gem_wrapped._metrics_port is metrics
        assert gem_wrapped._provider == "gemini_api"
        gem = gem_wrapped._inner
        assert isinstance(gem, GeminiLlmSynthesisAdapter)
        assert gem.model == "gemini-synth-custom"
        assert gem.fallback_model == "gemini-fallback-custom"
        assert gem.max_output_tokens == 12_345
        assert gem.thinking_level == "high"
        assert gem._telemetry is telemetry
        assert gem._pool is pool
        assert gem.timeout_seconds == 77.5

        with patch(
            "cresmo.infrastructure.adapters.llm_synthesis.gemini_synthesis.GeminiLlmSynthesisAdapter"
        ) as mock_syn_cls:
            mock_syn_cls.return_value = MagicMock()
            build_llm_synthesis_adapter(
                settings,
                providers=("gemini_api",),
                wiring=LlmWiringContext(
                    telemetry_port=telemetry,
                    credential_pool=None,
                ),
            )
            mock_syn_cls.assert_called_once_with(
                config=GeminiAdapterConfig(
                    model="gemini-synth-custom",
                    fallback_model="gemini-fallback-custom",
                    max_output_tokens=12_345,
                    thinking_level="high",
                    timeout_seconds=77.5,
                ),
                credentials=GeminiCredentials(
                    api_keys=["k-syn-1", "k-syn-2"],
                    credential_pool=None,
                ),
                telemetry_port=telemetry,
            )

        oll_wrapped = build_llm_synthesis_adapter(
            settings,
            providers=("ollama",),
            model_override="ollama-override",
            wiring=LlmWiringContext(
                telemetry_port=telemetry,
                metrics_port=metrics,
            ),
        )
        assert isinstance(oll_wrapped, MetricsLlmSynthesisDecorator)
        assert oll_wrapped._metrics_port is metrics
        assert oll_wrapped._provider == "ollama"
        oll = oll_wrapped._inner
        assert isinstance(oll, OllamaLlmSynthesisAdapter)
        assert oll.base_url == "http://ollama-syn:11434"
        assert oll.model == "ollama-override"
        assert oll.timeout_seconds == 88.0
        assert oll.default_temperature == 0.55
        assert oll.num_predict == 4096
        assert oll._telemetry is telemetry
        assert oll.keep_alive == "30m"
        assert oll.warmup_timeout_seconds == 199.0

        oll_default = build_llm_synthesis_adapter(settings, providers=("ollama",))
        assert isinstance(oll_default, OllamaLlmSynthesisAdapter)
        assert oll_default.model == "qwen-synth-custom"

        web = build_llm_synthesis_adapter(
            settings,
            providers=("gemini_web",),
            wiring=LlmWiringContext(telemetry_port=telemetry),
        )
        assert isinstance(web, GeminiWebLlmSynthesisAdapter)
        assert web.config.url == "https://gemini.google.com/app"
        assert web.config.user_data_dir == custom_dir
        assert web.config.headless is True
        assert web.config.timeout_seconds == 66.0
        assert web.config.keep_thread is True
        assert web.config.browser_channel == "chromium"
        assert web._telemetry is telemetry

        prompt_provider = JsonPromptProvider()
        critique = build_critique_adapter(
            llm_synthesis_port=oll_default,
            prompt_provider=prompt_provider,
            temperature=0.73,
        )
        assert isinstance(critique, LlmCritiqueAdapter)
        assert critique.llm_synthesis_port is oll_default
        assert critique._prompt_provider is prompt_provider
        assert critique.temperature == 0.73

    def test_judge_factory_exact_argument_forwarding_and_errors(self, tmp_path: Path) -> None:
        settings = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(
                    api_keys=(SecretStr("k-jdg-1"),),
                    fallback_model="gemini-judge-fb",
                    max_output_tokens=8192,
                    timeout_seconds=55.5,
                ),
                ollama=OllamaProviderSettings(
                    base_url="http://ollama-judge:11434",
                    timeout_seconds=44.0,
                ),
                typesafe=TypeSafeProviderSettings(
                    api_key=SecretStr("ts-judge-secret"),
                    base_url="https://typesafe.custom/v2",
                ),
            ),
            llm_judge=LlmJudgeSettings(
                providers=("ollama", "gemini_api"),
                pass_threshold=0.81,
                gemini_api=LlmJudgeGeminiApiSettings(
                    model="gemini-judge-custom",
                    thinking_level="high",
                ),
                ollama=LlmJudgeOllamaSettings(model="ollama-judge-custom"),
                typesafe=LlmJudgeTypeSafeSettings(model="jev-judge-custom"),
            ),
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
        )
        telemetry = NoOpTelemetryPort()
        metrics = NoOpMetricsPort()
        prompt_provider = JsonPromptProvider()
        pool = GeminiApiCredentialPool(keys=["k-jdg-1"], timeout=55.5)

        with pytest.raises(ValueError, match=r"^At least one judge provider is required\.$"):
            build_llm_judge_adapter(settings, providers=())

        with pytest.raises(ValueError, match=r"^Unsupported judge provider: 'bogus'\.$"):
            build_llm_judge_adapter(settings, providers=("bogus",))  # type: ignore[arg-type]

        # enable_fallback=False must instantiate only chain[0] ("ollama") without FallbackLlmJudgeAdapter
        oll_only = build_llm_judge_adapter(
            settings,
            enable_fallback=False,
            wiring=LlmWiringContext(
                telemetry_port=telemetry,
                prompt_provider=prompt_provider,
                metrics_port=metrics,
            ),
        )
        assert isinstance(oll_only, TelemetryLlmJudgeDecorator)
        assert oll_only._telemetry is telemetry
        preflight = oll_only._inner_judge
        assert isinstance(preflight, MechanicalPreflightLlmJudgeDecorator)
        oll_metric = preflight._inner_judge
        assert isinstance(oll_metric, MetricsLlmJudgeDecorator)
        assert oll_metric._metrics_port is metrics
        assert oll_metric._provider == "ollama"
        oll = oll_metric._inner
        assert isinstance(oll, OllamaLlmJudgeAdapter)
        assert oll._base_url == "http://ollama-judge:11434"
        assert oll._model == "ollama-judge-custom"
        assert oll._client.timeout.read == 44.0
        assert oll._pass_threshold == 0.81
        assert oll._prompt_provider is prompt_provider

        gem_wrapped = build_llm_judge_adapter(
            settings,
            providers=("gemini_api",),
            enable_fallback=True,
            wiring=LlmWiringContext(
                prompt_provider=prompt_provider,
                credential_pool=pool,
                metrics_port=metrics,
            ),
        )
        assert isinstance(gem_wrapped, TelemetryLlmJudgeDecorator)
        gem_metric = gem_wrapped._inner_judge._inner_judge
        assert isinstance(gem_metric, MetricsLlmJudgeDecorator)
        assert gem_metric._metrics_port is metrics
        assert gem_metric._provider == "gemini_api"
        gem = gem_metric._inner
        assert isinstance(gem, GeminiLlmJudgeAdapter)
        assert gem._model == "gemini-judge-custom"
        assert gem._fallback_model == "gemini-judge-fb"
        assert gem._pass_threshold == 0.81
        assert gem._thinking_level == "high"
        assert gem._max_output_tokens == 8192
        assert gem._prompt_provider is prompt_provider
        assert gem._pool is pool

        ts_wrapped = build_llm_judge_adapter(
            settings,
            providers=("typesafe",),
            enable_fallback=False,
            wiring=LlmWiringContext(metrics_port=metrics),
        )
        assert isinstance(ts_wrapped, TelemetryLlmJudgeDecorator)
        ts_metric = ts_wrapped._inner_judge._inner_judge
        assert isinstance(ts_metric, MetricsLlmJudgeDecorator)
        assert ts_metric._metrics_port is metrics
        assert ts_metric._provider == "typesafe"
        ts = ts_metric._inner
        assert isinstance(ts, TypeSafeLlmJudgeAdapter)
        assert ts._api_key == "ts-judge-secret"
        assert ts._model == "jev-judge-custom"
        assert ts._base_url == "https://typesafe.custom/v2"
        assert ts._pass_threshold == 0.81

        # Verify api_keys propagation when credential_pool is None
        with patch(
            "cresmo.infrastructure.adapters.llm_judge.gemini_judge.GeminiLlmJudgeAdapter"
        ) as mock_gem_cls:
            mock_gem_cls.return_value = MagicMock()
            build_llm_judge_adapter(
                settings,
                providers=("gemini_api",),
                enable_fallback=True,
                wiring=LlmWiringContext(
                    prompt_provider=prompt_provider,
                    credential_pool=None,
                ),
            )
            mock_gem_cls.assert_called_once_with(
                config=GeminiAdapterConfig(
                    model="gemini-judge-custom",
                    fallback_model="gemini-judge-fb",
                    max_output_tokens=8192,
                    thinking_level="high",
                    timeout_seconds=55.5,
                ),
                credentials=GeminiCredentials(
                    api_keys=["k-jdg-1"],
                    credential_pool=None,
                ),
                pass_threshold=0.81,
                prompt_provider=prompt_provider,
            )
