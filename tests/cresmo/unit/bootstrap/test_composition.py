"""Unit tests for Cresmo Composition Root.

Verifies Dependency Injection assembly, port wiring, and configuration binding
per SPEC-002 §4.4, ADR-074, and ADR-080.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import ANY, MagicMock, patch

import pytest
import structlog.testing
from pydantic import SecretStr

from cresmo.application.pipeline.coordinator import CresmoPipeline
from cresmo.application.pipeline.stage_factory import StageFactory
from cresmo.application.pipeline.stage_runner import PipelineStageRunner
from cresmo.application.ports import (
    MediaIngestionPort,
    NoOpMetricsPort,
    NoOpTelemetryPort,
)
from cresmo.application.services.preflight import PreflightHealthChecker
from cresmo.application.use_cases.concat_master import ConcatMasterUseCase
from cresmo.application.use_cases.discovery.discover_batch_sources import (
    DiscoverBatchSourcesUseCase,
)
from cresmo.application.use_cases.indexing.index_raw_transcripts import IndexRawTranscriptsUseCase
from cresmo.application.use_cases.sync_channel import SyncChannelUseCase
from cresmo.application.use_cases.unify_duplicate_notes import UnifyDuplicateNotesUseCase
from cresmo.bootstrap.composition import (
    RunSynthesisOverrides,
    build_anonymizer_adapter,
    build_concat_master_use_case,
    build_discover_batch_sources_use_case,
    build_index_raw_use_case,
    build_metrics_adapter,
    build_pipeline,
    build_preflight_checker,
    build_prompt_provider,
    build_run_synthesis_use_case,
    build_sync_channel_use_case,
    build_telemetry_adapter,
    build_unify_duplicates_use_case,
    resolve_langfuse_client,
    resolve_shared_settings,
)
from cresmo.bootstrap.factories.llm_synthesis_factory import (
    build_critique_adapter,
    build_llm_synthesis_adapter,
)
from cresmo.bootstrap.factories.llm_wiring import LlmWiringContext
from cresmo.bootstrap.factories.telemetry_factory import (
    _build_mask_hook,
    _build_should_export_span,
    _clean_langfuse_env,
)
from cresmo.infrastructure.adapters.anonymization.anonymizer_adapter import (
    NoOpAnonymizerAdapter,
    RegexAnonymizerAdapter,
)
from cresmo.infrastructure.adapters.llm_judge.fallback_judge import FallbackLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_judge.gemini_judge import GeminiLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_judge.metrics_decorator import MetricsLlmJudgeDecorator
from cresmo.infrastructure.adapters.llm_judge.preflight_decorator import (
    MechanicalPreflightLlmJudgeDecorator,
)
from cresmo.infrastructure.adapters.llm_judge.telemetry_decorator import TelemetryLlmJudgeDecorator
from cresmo.infrastructure.adapters.llm_synthesis.critique_adapter import LlmCritiqueAdapter
from cresmo.infrastructure.adapters.llm_synthesis.fallback_synthesis import (
    FallbackLlmSynthesisAdapter,
)
from cresmo.infrastructure.adapters.llm_synthesis.gemini_synthesis import GeminiLlmSynthesisAdapter
from cresmo.infrastructure.adapters.llm_synthesis.metrics_decorator import (
    MetricsLlmSynthesisDecorator,
)
from cresmo.infrastructure.adapters.llm_synthesis.ollama_synthesis import OllamaLlmSynthesisAdapter
from cresmo.infrastructure.adapters.media.native_media_ingestion_adapter import (
    NativeMediaIngestionAdapter,
)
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
    GeminiApiProviderSettings,
    LangfuseSettings,
    LlmJudgeSettings,
    LlmProvidersSettings,
    LlmSynthesisSettings,
    ObservabilitySettings,
    PipelineSettings,
    PrometheusSettings,
    RuntimeTelemetrySettings,
    StorageSettings,
    get_shared_settings,
    reset_shared_settings,
)
from cresmo.infrastructure.persistence.sqlite_ledger_adapter import SqliteLedgerAdapter


class TestCompositionRoot:
    """Hermetic unit tests for the composition root factory."""

    @pytest.fixture
    def test_settings(self, tmp_path: Path) -> CresmoSettings:
        return CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(
                    api_keys=(SecretStr("TEST_FAKE_KEY_FOR_COMPOSITION"),)
                ),
            ),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_api",)),
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
            pipeline=PipelineSettings(batch_size=7),
        )

    def test_build_pipeline_wires_all_ports_correctly(self, test_settings: CresmoSettings) -> None:
        pipeline = build_pipeline(settings=test_settings)

        assert isinstance(pipeline, CresmoPipeline)
        assert isinstance(pipeline.stage_runner, PipelineStageRunner)
        assert isinstance(pipeline.stage_runner.stage_factory, StageFactory)
        assert isinstance(pipeline.media_ingestion_port, NativeMediaIngestionAdapter)
        assert isinstance(pipeline.stage_runner.llm_synthesis_port, MetricsLlmSynthesisDecorator)
        assert isinstance(
            pipeline.stage_runner.llm_synthesis_port._inner, GeminiLlmSynthesisAdapter
        )
        assert isinstance(pipeline.vault_port, ObsidianVaultAdapter)
        assert isinstance(pipeline.ledger_port, SqliteLedgerAdapter)

    def test_build_pipeline_wires_prompt_provider_to_llm_judge(
        self, test_settings: CresmoSettings
    ) -> None:
        with patch("cresmo.bootstrap.composition.build_llm_judge_adapter") as mock_build_judge:
            build_pipeline(settings=test_settings)
            mock_build_judge.assert_called_once()
            _, kwargs = mock_build_judge.call_args
            assert kwargs["wiring"].prompt_provider is not None
            assert kwargs["wiring"].metrics_port is not None

    def test_build_preflight_checker(self, test_settings: CresmoSettings) -> None:
        checker = build_preflight_checker(settings=test_settings, check_ffmpeg=False)
        assert isinstance(checker, PreflightHealthChecker)
        result = checker.check_all()
        assert result.is_healthy

    def test_build_sync_channel_use_case(self, test_settings: CresmoSettings) -> None:
        use_case = build_sync_channel_use_case(settings=test_settings, check_ffmpeg=False)
        assert isinstance(use_case, SyncChannelUseCase)

    def test_build_unify_duplicates_use_case(self, test_settings: CresmoSettings) -> None:
        use_case = build_unify_duplicates_use_case(settings=test_settings)
        assert isinstance(use_case, UnifyDuplicateNotesUseCase)
        assert isinstance(use_case.vault_port, ObsidianVaultAdapter)

    def test_build_discover_batch_sources_use_case(self, test_settings: CresmoSettings) -> None:
        cb = MagicMock()
        use_case = build_discover_batch_sources_use_case(
            settings=test_settings,
            progress_callback=cb,
        )
        assert isinstance(use_case, DiscoverBatchSourcesUseCase)
        assert isinstance(use_case.media_ingestion_port, NativeMediaIngestionAdapter)
        assert use_case.progress_callback is cb

    def test_build_discover_batch_sources_use_case_with_injected_port(
        self, test_settings: CresmoSettings
    ) -> None:
        mock_port = MagicMock(spec=MediaIngestionPort)
        use_case = build_discover_batch_sources_use_case(
            settings=test_settings,
            media_ingestion_port=mock_port,
        )
        assert isinstance(use_case, DiscoverBatchSourcesUseCase)
        assert use_case.media_ingestion_port is mock_port

    def test_factory_functions_fallback_to_default_settings(
        self, test_settings: CresmoSettings
    ) -> None:
        with patch(
            "cresmo.bootstrap.composition.resolve_shared_settings", return_value=test_settings
        ):
            p = build_pipeline(settings=None)
            assert isinstance(p, CresmoPipeline)

            c = build_preflight_checker(settings=None, check_ffmpeg=False)
            assert isinstance(c, PreflightHealthChecker)

            s = build_sync_channel_use_case(settings=None, check_ffmpeg=False)
            assert isinstance(s, SyncChannelUseCase)

            u = build_unify_duplicates_use_case(settings=None)
            assert isinstance(u, UnifyDuplicateNotesUseCase)

            d = build_discover_batch_sources_use_case(settings=None)
            assert isinstance(d, DiscoverBatchSourcesUseCase)

    def test_build_pipeline_with_langfuse_configured(self, tmp_path: Path) -> None:
        settings_with_langfuse = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(api_keys=(SecretStr("TEST_KEY"),))
            ),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_api",)),
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
            observability=ObservabilitySettings(
                langfuse=LangfuseSettings(
                    public_key="pk-lf-test",
                    secret_key=SecretStr("sk-lf-test"),
                    host="https://cloud.langfuse.com",
                ),
                runtime=RuntimeTelemetrySettings(anonymization_enabled=True),
            ),
        )

        mock_langfuse_instance = MagicMock()
        mock_langfuse_cls = MagicMock(return_value=mock_langfuse_instance)

        with (
            patch(
                "cresmo.bootstrap.factories.telemetry_factory.probe_langfuse_ready",
                return_value=True,
            ),
            patch.dict("sys.modules", {"langfuse": MagicMock(Langfuse=mock_langfuse_cls)}),
        ):
            pipeline = build_pipeline(settings=settings_with_langfuse)
            assert isinstance(pipeline, CresmoPipeline)
            assert not hasattr(pipeline, "stage_policy")
            assert isinstance(pipeline.vault_port, ObsidianVaultAdapter)
            assert pipeline.vault_port.vault_dir == (tmp_path / "vault").resolve()
            assert pipeline.stage_runner.stage_factory is not None
            assert (
                pipeline.stage_runner.stage_factory.policy
                == settings_with_langfuse.to_stage_execution_policy()
            )
            assert isinstance(pipeline.stage_runner.llm_judge_port, TelemetryLlmJudgeDecorator)
            assert pipeline.stage_runner.llm_judge_port._telemetry is pipeline.telemetry_port
            assert isinstance(pipeline.stage_runner.critique_synthesizer, LlmCritiqueAdapter)
            assert pipeline.stage_runner.critique_synthesizer.llm_synthesis_port is not None
            assert pipeline.media_ingestion_port is not None
            assert pipeline.vault_port is not None
            assert pipeline.ledger_port is not None
            assert isinstance(
                pipeline.stage_runner.llm_synthesis_port, MetricsLlmSynthesisDecorator
            )
            assert isinstance(
                pipeline.stage_runner.llm_synthesis_port._inner, GeminiLlmSynthesisAdapter
            )
            assert (
                pipeline.stage_runner.llm_synthesis_port._inner._telemetry
                is pipeline.telemetry_port
            )
            assert (
                getattr(pipeline.stage_runner.telemetry_port, "_langfuse", None)
                is mock_langfuse_instance
            )
            assert (
                getattr(pipeline.stage_runner.prompt_provider, "_client", None)
                is mock_langfuse_instance
            )
            assert (
                getattr(pipeline.stage_runner.critique_synthesizer, "llm_synthesis_port", None)
                is pipeline.stage_runner.llm_synthesis_port
            )
            assert (
                getattr(pipeline.stage_runner.critique_synthesizer, "_prompt_provider", None)
                is pipeline.stage_runner.prompt_provider
            )
            assert pipeline.stage_runner.ledger_port is pipeline.ledger_port

    def test_build_pipeline_skips_langfuse_when_probe_fails(self, tmp_path: Path) -> None:
        settings_with_langfuse = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(api_keys=(SecretStr("TEST_KEY"),))
            ),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_api",)),
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
            observability=ObservabilitySettings(
                langfuse=LangfuseSettings(
                    public_key="pk-lf-test",
                    secret_key=SecretStr("sk-lf-test"),
                    host="http://localhost:3000",
                ),
            ),
        )

        with (
            patch(
                "cresmo.bootstrap.factories.telemetry_factory.probe_langfuse_ready",
                return_value=False,
            ),
            structlog.testing.capture_logs() as captured_logs,
        ):
            pipeline = build_pipeline(settings=settings_with_langfuse)
            assert isinstance(pipeline, CresmoPipeline)
            assert isinstance(
                pipeline.stage_runner.llm_synthesis_port, MetricsLlmSynthesisDecorator
            )
            assert isinstance(
                pipeline.stage_runner.llm_synthesis_port._inner, GeminiLlmSynthesisAdapter
            )
            assert isinstance(
                pipeline.stage_runner.llm_synthesis_port._inner._telemetry,
                NoOpTelemetryPort,
            )

        assert any(
            entry.get("event") == "langfuse_preflight_unreachable"
            and entry.get("host") == "http://localhost:3000"
            and "docker compose -f docker-compose.langfuse.yml up -d"
            in str(entry.get("remediation", ""))
            for entry in captured_logs
        )

    def test_build_pipeline_with_langfuse_import_or_init_error(
        self,
        tmp_path: Path,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        settings_with_langfuse = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(api_keys=(SecretStr("TEST_KEY"),))
            ),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_api",)),
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
            observability=ObservabilitySettings(
                langfuse=LangfuseSettings(
                    public_key="pk-lf-test",
                    secret_key=SecretStr("sk-lf-test"),
                    host="https://cloud.langfuse.com",
                ),
            ),
        )

        with (
            patch(
                "cresmo.bootstrap.factories.telemetry_factory.probe_langfuse_ready",
                return_value=True,
            ),
            patch("langfuse.Langfuse", side_effect=RuntimeError("Langfuse init failed")),
            caplog.at_level(logging.WARNING),
        ):
            pipeline = build_pipeline(settings=settings_with_langfuse)
            assert isinstance(pipeline, CresmoPipeline)
            assert isinstance(
                pipeline.stage_runner.llm_synthesis_port, MetricsLlmSynthesisDecorator
            )
            assert isinstance(
                pipeline.stage_runner.llm_synthesis_port._inner, GeminiLlmSynthesisAdapter
            )
            assert isinstance(
                pipeline.stage_runner.llm_synthesis_port._inner._telemetry,
                NoOpTelemetryPort,
            )

        record = next(
            r for r in caplog.records if "Failed to initialize Langfuse client" in r.getMessage()
        )
        assert getattr(record, "error", "") == "Langfuse init failed"

    def test_build_pipeline_judge_attempts_and_blocking_configurations(
        self, tmp_path: Path
    ) -> None:
        s_custom = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(api_keys=(SecretStr("TEST"),))
            ),
            storage=StorageSettings(vault_dir=tmp_path / "v1", data_dir=tmp_path / "d1"),
            llm_judge=LlmJudgeSettings(blocking=True, max_attempts=5),
            observability=ObservabilitySettings(
                prometheus=PrometheusSettings(enabled=True),
                runtime=RuntimeTelemetrySettings(enable_preflight_probes=False),
            ),
        )
        p_custom = build_pipeline(settings=s_custom)
        assert p_custom.stage_runner.judge_blocking is True
        assert p_custom.stage_runner.judge_max_attempts == 5
        assert isinstance(p_custom.stage_runner.metrics_port, OtlpMetricsAdapter)

        s_default = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(api_keys=(SecretStr("TEST"),))
            ),
            storage=StorageSettings(vault_dir=tmp_path / "v2", data_dir=tmp_path / "d2"),
            observability=ObservabilitySettings(prometheus=PrometheusSettings(enabled=False)),
        )
        p_default = build_pipeline(settings=s_default)
        assert p_default.stage_runner.judge_blocking is False
        assert p_default.stage_runner.judge_max_attempts == 2
        assert isinstance(p_default.stage_runner.metrics_port, NoOpMetricsPort)

    def test_build_pipeline_critique_reuses_synthesis_llm_port(
        self, test_settings: CresmoSettings
    ) -> None:
        ollama_settings = test_settings.model_copy(
            update={
                "llm_synthesis": test_settings.llm_synthesis.model_copy(
                    update={"providers": ("ollama",)}
                )
            }
        )
        pipeline = build_pipeline(settings=ollama_settings)
        critique_port = getattr(
            pipeline.stage_runner.critique_synthesizer, "llm_synthesis_port", None
        )
        assert critique_port is pipeline.stage_runner.llm_synthesis_port
        assert isinstance(critique_port, MetricsLlmSynthesisDecorator)
        assert isinstance(critique_port._inner, OllamaLlmSynthesisAdapter)

    def test_build_pipeline_supports_multi_provider_synthesis_fallback_chain(
        self, test_settings: CresmoSettings
    ) -> None:
        chain_settings = test_settings.model_copy(
            update={
                "llm_synthesis": test_settings.llm_synthesis.model_copy(
                    update={"providers": ("gemini_api", "ollama")}
                ),
                "llm_judge": test_settings.llm_judge.model_copy(update={"providers": ("ollama",)}),
            }
        )
        pipeline = build_pipeline(settings=chain_settings)
        assert isinstance(pipeline.stage_runner.llm_synthesis_port, FallbackLlmSynthesisAdapter)
        assert len(pipeline.stage_runner.llm_synthesis_port.providers) == 2
        assert isinstance(
            pipeline.stage_runner.llm_synthesis_port.providers[0], MetricsLlmSynthesisDecorator
        )
        assert isinstance(
            pipeline.stage_runner.llm_synthesis_port.providers[0]._inner,
            GeminiLlmSynthesisAdapter,
        )
        assert isinstance(
            pipeline.stage_runner.llm_synthesis_port.providers[1], MetricsLlmSynthesisDecorator
        )
        assert isinstance(
            pipeline.stage_runner.llm_synthesis_port.providers[1]._inner,
            OllamaLlmSynthesisAdapter,
        )

    def test_probe_langfuse_ready_url_construction(self) -> None:
        from cresmo.bootstrap.factories.telemetry_factory import probe_langfuse_ready

        with patch(
            "cresmo.bootstrap.factories.telemetry_factory.probe_http_endpoint", return_value=True
        ) as mock_probe:
            assert probe_langfuse_ready("http://localhost:3000/serviceX") is True
            mock_probe.assert_called_once_with(
                "http://localhost:3000/serviceX/api/public/health",
                timeout_seconds=2.0,
            )

    def test_probe_langfuse_ready_strips_trailing_slash(self) -> None:
        from cresmo.bootstrap.factories.telemetry_factory import probe_langfuse_ready

        with patch(
            "cresmo.bootstrap.factories.telemetry_factory.probe_http_endpoint", return_value=True
        ) as mock_probe:
            assert (
                probe_langfuse_ready("http://localhost:3000/serviceX/", timeout_seconds=0.5) is True
            )
            mock_probe.assert_called_once_with(
                "http://localhost:3000/serviceX/api/public/health",
                timeout_seconds=0.5,
            )

    def test_resolve_langfuse_client_preflight_timeout_wiring(self) -> None:
        o1 = ObservabilitySettings(
            langfuse=LangfuseSettings(
                public_key="pk-1",
                secret_key=SecretStr("sk-1"),
                host="http://host1:3000",
            ),
        )
        with (
            patch(
                "cresmo.bootstrap.factories.telemetry_factory.probe_langfuse_ready",
                return_value=False,
            ) as mock_probe,
            structlog.testing.capture_logs() as captured_logs,
        ):
            assert resolve_langfuse_client(o1) is None
            mock_probe.assert_called_once_with("http://host1:3000", timeout_seconds=2.0)
            assert any(
                entry.get("event") == "langfuse_preflight_unreachable"
                and entry.get("host") == "http://host1:3000"
                for entry in captured_logs
            )

        o2 = ObservabilitySettings(
            langfuse=LangfuseSettings(
                public_key="pk-2",
                secret_key=SecretStr("sk-2"),
                host="http://host2:3000",
            ),
            runtime=RuntimeTelemetrySettings(preflight_probe_timeout_seconds=3.5),
        )
        with patch(
            "cresmo.bootstrap.factories.telemetry_factory.probe_langfuse_ready", return_value=False
        ) as mock_probe2:
            assert resolve_langfuse_client(o2) is None
            mock_probe2.assert_called_once_with("http://host2:3000", timeout_seconds=3.5)

    def test_build_concat_master_use_case(self, test_settings: CresmoSettings) -> None:
        uc = build_concat_master_use_case(settings=test_settings)
        assert isinstance(uc, ConcatMasterUseCase)
        assert uc.rollover_policy == test_settings.to_compendium_rollover_policy()

    def test_build_index_raw_use_case_default_and_provider_override(
        self, test_settings: CresmoSettings
    ) -> None:
        uc_default = build_index_raw_use_case(settings=test_settings)
        assert isinstance(uc_default, IndexRawTranscriptsUseCase)
        assert isinstance(uc_default.llm_synthesis_port, GeminiLlmSynthesisAdapter)
        assert isinstance(uc_default.vault_port, ObsidianVaultAdapter)

        uc_ollama = build_index_raw_use_case(
            settings=test_settings, llm_synthesis_providers=("ollama",)
        )
        assert isinstance(uc_ollama, IndexRawTranscriptsUseCase)
        assert isinstance(uc_ollama.llm_synthesis_port, OllamaLlmSynthesisAdapter)
        assert isinstance(uc_ollama.vault_port, ObsidianVaultAdapter)

    def test_build_run_synthesis_use_case_applies_provider_overrides_to_preflight_and_pipeline(
        self, tmp_path: Path
    ) -> None:
        settings_no_key = CresmoSettings(
            _env_file=None,
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
        )
        uc = build_run_synthesis_use_case(
            settings=settings_no_key,
            overrides=RunSynthesisOverrides(
                llm_synthesis_providers=("ollama",),
                llm_judge_providers=("ollama",),
            ),
            check_ffmpeg=False,
        )
        assert uc._preflight_checker.check_all().is_healthy is True
        built_pipeline = uc._pipeline_factory()
        assert isinstance(
            built_pipeline.stage_runner.llm_synthesis_port, MetricsLlmSynthesisDecorator
        )
        assert isinstance(
            built_pipeline.stage_runner.llm_synthesis_port._inner, OllamaLlmSynthesisAdapter
        )

        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            build_run_synthesis_use_case(
                settings=settings_no_key,
                overrides=RunSynthesisOverrides(llm_synthesis_providers=("invalid-vendor",)),
                check_ffmpeg=False,
            )

    def test_build_sync_channel_use_case_raises_runtime_error_when_ledger_port_missing(
        self, test_settings: CresmoSettings
    ) -> None:
        with patch("cresmo.bootstrap.composition.build_pipeline") as mock_build_pipeline:
            mock_pipeline = MagicMock(spec=CresmoPipeline)
            mock_pipeline.ledger_port = None
            mock_build_pipeline.return_value = mock_pipeline

            with pytest.raises(
                RuntimeError, match=r"^Ledger port must be wired for channel sync\.$"
            ):
                build_sync_channel_use_case(settings=test_settings)

    def test_resolve_shared_settings_respects_injected_instance(
        self, test_settings: CresmoSettings
    ) -> None:
        resolved = resolve_shared_settings(test_settings)
        assert resolved is test_settings

    def test_shared_settings_singleton_memoization_and_reset(self) -> None:
        reset_shared_settings()
        s1 = get_shared_settings()
        s2 = get_shared_settings()
        assert s1 is s2

        reset_shared_settings()
        s3 = get_shared_settings()
        assert s3 is not s1
        assert s3 == s1
        reset_shared_settings()

    def test_build_anonymizer_adapter_enabled_and_disabled(self) -> None:
        enabled = ObservabilitySettings(
            runtime=RuntimeTelemetrySettings(anonymization_enabled=True)
        )
        assert isinstance(build_anonymizer_adapter(enabled), RegexAnonymizerAdapter)

        disabled = ObservabilitySettings(
            runtime=RuntimeTelemetrySettings(anonymization_enabled=False)
        )
        assert isinstance(build_anonymizer_adapter(disabled), NoOpAnonymizerAdapter)

    def test_build_telemetry_adapter_with_and_without_client(
        self, test_settings: CresmoSettings
    ) -> None:
        mock_client = MagicMock()
        adapter = build_telemetry_adapter(test_settings.observability, langfuse_client=mock_client)
        assert isinstance(adapter, OpenTelemetryAdapter)

        noop = build_telemetry_adapter(test_settings.observability, langfuse_client=None)
        assert isinstance(noop, NoOpTelemetryPort)

    def test_build_metrics_adapter_enabled_and_disabled(self) -> None:
        enabled = ObservabilitySettings(
            prometheus=PrometheusSettings(enabled=True),
            runtime=RuntimeTelemetrySettings(enable_preflight_probes=False),
        )
        assert isinstance(build_metrics_adapter(enabled), OtlpMetricsAdapter)

        disabled = ObservabilitySettings(prometheus=PrometheusSettings(enabled=False))
        assert isinstance(build_metrics_adapter(disabled), NoOpMetricsPort)

        with patch(
            "cresmo.bootstrap.factories.telemetry_factory.probe_prometheus_ready",
            return_value=False,
        ):
            probed_down = ObservabilitySettings(
                prometheus=PrometheusSettings(enabled=True),
                runtime=RuntimeTelemetrySettings(enable_preflight_probes=True),
            )
            assert isinstance(build_metrics_adapter(probed_down), NoOpMetricsPort)

    def test_build_prompt_provider(self, test_settings: CresmoSettings) -> None:
        provider = build_prompt_provider(test_settings, langfuse_client=None)
        assert isinstance(provider, LangfusePromptProvider)
        assert isinstance(provider._fallback, JsonPromptProvider)

    def test_build_llm_synthesis_adapter_and_critique_adapter(
        self, test_settings: CresmoSettings
    ) -> None:
        gemini_adapter = build_llm_synthesis_adapter(
            test_settings,
            providers=("gemini_api",),
            wiring=LlmWiringContext(telemetry_port=None),
        )
        assert isinstance(gemini_adapter, GeminiLlmSynthesisAdapter)
        assert gemini_adapter.model == test_settings.llm_synthesis.gemini_api.model

        ollama_adapter = build_llm_synthesis_adapter(test_settings, providers=("ollama",))
        assert isinstance(ollama_adapter, OllamaLlmSynthesisAdapter)

        critique = build_critique_adapter(llm_synthesis_port=ollama_adapter)
        assert isinstance(critique, LlmCritiqueAdapter)
        assert critique.llm_synthesis_port is ollama_adapter

    def test_clean_langfuse_env_removes_all_targeted_keys(self) -> None:
        os.environ["LANGFUSE_PUBLIC_KEY"] = "pk-test"
        os.environ["LANGFUSE_SECRET_KEY"] = "sk-test"
        os.environ["LANGFUSE_HOST"] = "http://localhost:3000"
        os.environ["OTEL_EXPORTER_OTLP_TIMEOUT"] = "15"

        _clean_langfuse_env()

        assert "LANGFUSE_PUBLIC_KEY" not in os.environ
        assert "LANGFUSE_SECRET_KEY" not in os.environ
        assert "LANGFUSE_HOST" not in os.environ
        assert "OTEL_EXPORTER_OTLP_TIMEOUT" not in os.environ

    def test_build_should_export_span_filtering(self, capsys: pytest.CaptureFixture[str]) -> None:
        predicate = _build_should_export_span()

        with patch(
            "cresmo.bootstrap.factories.telemetry_factory.is_default_export_span", return_value=True
        ) as mock_default:
            span_default = SimpleNamespace()
            assert predicate(span_default) is True
            mock_default.assert_called_once_with(span_default)

        with patch(
            "cresmo.bootstrap.factories.telemetry_factory.is_default_export_span",
            return_value=False,
        ) as mock_not_default:
            span_cresmo = SimpleNamespace(
                instrumentation_scope=SimpleNamespace(name="cresmo.pipeline.runner")
            )
            assert predicate(span_cresmo) is True
            mock_not_default.assert_called_once_with(span_cresmo)

            span_other = SimpleNamespace(
                instrumentation_scope=SimpleNamespace(name="requests.opentelemetry")
            )
            assert predicate(span_other) is False

            span_none_scope = SimpleNamespace(instrumentation_scope=None)
            assert predicate(span_none_scope) is False

            span_no_scope = SimpleNamespace()
            assert predicate(span_no_scope) is False

        assert capsys.readouterr().out == ""

    def test_build_mask_hook_filtering_and_patching(self) -> None:
        assert _build_mask_hook(None) is None

        mock_anonymizer = MagicMock()
        mask_fn = _build_mask_hook(mock_anonymizer)
        assert mask_fn is not None

        mock_anonymizer.mask_mapping.return_value = {"key1": "val1"}
        span_clean = SimpleNamespace(attributes={"key1": "val1"})
        params_clean = SimpleNamespace(spans={"span-1": span_clean})
        assert mask_fn(params=params_clean) is None  # type: ignore[arg-type]
        mock_anonymizer.mask_mapping.assert_called_with({"key1": "val1"})

        raw = {"email": "user@test.com", "secret": "123", "normal": "public"}
        sanitized = {"email": "[REDACTED]", "normal": "public"}
        mock_anonymizer.mask_mapping.return_value = sanitized
        span_pii = SimpleNamespace(attributes=raw)
        params_pii = SimpleNamespace(spans={"span-2": span_pii})

        result = mask_fn(params=params_pii)  # type: ignore[arg-type]
        mock_anonymizer.mask_mapping.assert_called_with(raw)
        assert result is not None
        assert result.span_patches is not None
        patch_obj = result.span_patches.get("span-2")  # type: ignore[call-overload]
        assert patch_obj is not None
        assert patch_obj.set_attributes == {"email": "[REDACTED]"}
        assert patch_obj.delete_attributes == ("secret",)

        mock_anonymizer.mask_mapping.return_value = {}
        span_none_attr = SimpleNamespace(attributes=None)
        params_none = SimpleNamespace(spans={"span-3": span_none_attr})
        assert mask_fn(params=params_none) is None  # type: ignore[arg-type]
        mock_anonymizer.mask_mapping.assert_called_with({})

    def test_resolve_langfuse_client_probe_disabled_and_kwargs(self) -> None:
        obs = ObservabilitySettings(
            langfuse=LangfuseSettings(
                public_key="pk-custom",
                secret_key=SecretStr("sk-custom"),
                host="http://custom-host:3000",
                timeout_seconds=45,
                environment="staging",
            ),
            runtime=RuntimeTelemetrySettings(enable_preflight_probes=False),
        )

        mock_client = MagicMock()
        mock_langfuse_cls = MagicMock(return_value=mock_client)
        mock_anonymizer = MagicMock()

        with (
            patch("langfuse.Langfuse", mock_langfuse_cls),
            patch(
                "cresmo.bootstrap.factories.telemetry_factory.name_telemetry_threads"
            ) as mock_name_threads,
        ):
            client = resolve_langfuse_client(obs, anonymizer=mock_anonymizer)
            assert client is mock_client
            mock_name_threads.assert_called_once_with(mock_client)

            mock_langfuse_cls.assert_called_once()
            _, kwargs = mock_langfuse_cls.call_args
            assert kwargs["public_key"] == "pk-custom"
            assert kwargs["secret_key"] == "sk-custom"
            assert kwargs["host"] == "http://custom-host:3000"
            assert kwargs["timeout"] == 45
            assert kwargs["environment"] == "staging"
            assert callable(kwargs["should_export_span"])
            assert callable(kwargs["mask_otel_spans"])

            assert os.environ["LANGFUSE_PUBLIC_KEY"] == "pk-custom"
            assert os.environ["LANGFUSE_SECRET_KEY"] == "sk-custom"
            assert os.environ["LANGFUSE_HOST"] == "http://custom-host:3000"
            assert os.environ["LANGFUSE_TRACING_ENVIRONMENT"] == "staging"
            assert os.environ["OTEL_EXPORTER_OTLP_TIMEOUT"] == "45"

        _clean_langfuse_env()
        assert "LANGFUSE_TRACING_ENVIRONMENT" not in os.environ

    def test_resolve_langfuse_client_init_exception_logs_warning(
        self,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        obs = ObservabilitySettings(
            langfuse=LangfuseSettings(
                public_key="pk-err",
                secret_key=SecretStr("sk-err"),
                host="http://host-err:3000",
            ),
            runtime=RuntimeTelemetrySettings(enable_preflight_probes=False),
        )
        with (
            patch("langfuse.Langfuse", side_effect=RuntimeError("Langfuse boom")),
            caplog.at_level(logging.WARNING),
        ):
            client = resolve_langfuse_client(obs)
            assert client is None
            record = next(r for r in caplog.records if r.levelno == logging.WARNING)
            assert "Failed to initialize Langfuse client" in record.getMessage()
            assert getattr(record, "error", "") == "Langfuse boom"

    def test_resolve_langfuse_client_missing_keys_returns_none(self) -> None:
        o1 = ObservabilitySettings(
            langfuse=LangfuseSettings(public_key="", secret_key=SecretStr("sk-test"))
        )
        assert resolve_langfuse_client(o1) is None

        o2 = ObservabilitySettings(
            langfuse=LangfuseSettings(public_key="pk-test", secret_key=SecretStr(""))
        )
        assert resolve_langfuse_client(o2) is None

    def test_build_sync_channel_use_case_parameter_and_port_wiring(
        self, test_settings: CresmoSettings
    ) -> None:
        uc = build_sync_channel_use_case(settings=test_settings)
        assert (
            uc.pipeline.stage_runner.stage_factory.policy
            == test_settings.to_stage_execution_policy()
        )
        assert uc.media_ingestion_port is uc.pipeline.media_ingestion_port
        assert uc.ledger_port is uc.pipeline.ledger_port
        assert uc.preflight_checker is not None
        assert isinstance(uc.preflight_checker, PreflightHealthChecker)
        assert uc.preflight_checker._check_ffmpeg is True
        assert uc.preflight_checker._sqlite_ledger_path == test_settings.storage.sqlite_ledger_path

        uc_false = build_sync_channel_use_case(
            settings=test_settings,
            check_ffmpeg=False,
        )
        assert uc_false.preflight_checker is not None
        assert uc_false.preflight_checker._check_ffmpeg is False

        with patch(
            "cresmo.bootstrap.composition.resolve_shared_settings", return_value=test_settings
        ):
            uc_default = build_sync_channel_use_case(settings=None, check_ffmpeg=False)
            assert uc_default.pipeline is not None
            assert uc_default.media_ingestion_port is not None
            assert uc_default.ledger_port is not None

    def test_build_pipeline_logging_and_stage_runner_dependencies(
        self, test_settings: CresmoSettings
    ) -> None:
        with (
            patch("cresmo.bootstrap.composition.configure_logging") as mock_logging,
            patch(
                "cresmo.infrastructure.config.CresmoSettings.ensure_directories"
            ) as mock_ensure_dirs,
        ):
            pipeline = build_pipeline(settings=test_settings)
            mock_logging.assert_called_once_with(
                level=test_settings.observability.logging.level,
                fmt=test_settings.observability.logging.format,
            )
            mock_ensure_dirs.assert_called_once()

            runner = pipeline.stage_runner
            assert runner.telemetry_port is not None
            assert runner.metrics_port is not None
            assert runner.llm_judge_port is not None
            assert runner.judge_blocking == test_settings.llm_judge.blocking
            assert runner.judge_max_attempts == test_settings.llm_judge.max_attempts
            assert runner.prompt_provider is not None
            assert isinstance(runner.llm_synthesis_port, MetricsLlmSynthesisDecorator)
            assert isinstance(runner.llm_synthesis_port._inner, GeminiLlmSynthesisAdapter)
            assert runner.stage_factory is not None
            assert runner.critique_synthesizer is not None
            assert runner.ledger_port is pipeline.ledger_port

    def test_build_pipeline_subfactory_wiring_integrity(
        self, test_settings: CresmoSettings
    ) -> None:
        mock_anon_adapter = MagicMock()
        mock_lf_client = MagicMock(name="langfuse_client")
        mock_tel_adapter = MagicMock()
        mock_ingest_adapter = MagicMock()
        mock_prompt_prov = MagicMock()
        mock_pool = MagicMock()
        mock_synth_adapter = MagicMock()
        mock_judge_adapter = MagicMock()
        mock_critique_adapter = MagicMock()

        with (
            patch(
                "cresmo.bootstrap.composition.build_anonymizer_adapter",
                return_value=mock_anon_adapter,
            ) as mock_anon,
            patch(
                "cresmo.bootstrap.composition.resolve_langfuse_client",
                return_value=mock_lf_client,
            ) as mock_lf,
            patch(
                "cresmo.bootstrap.composition.build_telemetry_adapter",
                return_value=mock_tel_adapter,
            ) as mock_tel,
            patch(
                "cresmo.bootstrap.composition.build_media_ingestion_adapter",
                return_value=mock_ingest_adapter,
            ) as mock_ingest,
            patch(
                "cresmo.bootstrap.composition.build_prompt_provider",
                return_value=mock_prompt_prov,
            ) as mock_prompt,
            patch(
                "cresmo.bootstrap.composition.build_gemini_api_credential_pool",
                return_value=mock_pool,
            ) as mock_pool_builder,
            patch(
                "cresmo.bootstrap.composition.build_llm_synthesis_adapter",
                return_value=mock_synth_adapter,
            ) as mock_synth,
            patch(
                "cresmo.bootstrap.composition.build_llm_judge_adapter",
                return_value=mock_judge_adapter,
            ) as mock_judge,
            patch(
                "cresmo.bootstrap.composition.build_critique_adapter",
                return_value=mock_critique_adapter,
            ) as mock_critique,
            patch("cresmo.infrastructure.config.CresmoSettings.ensure_directories"),
        ):
            pipeline = build_pipeline(settings=test_settings)
            mock_anon.assert_called_once_with(test_settings.observability)
            mock_lf.assert_called_once_with(
                test_settings.observability, anonymizer=mock_anon_adapter
            )
            mock_tel.assert_called_once_with(
                test_settings.observability, langfuse_client=mock_lf_client
            )
            mock_ingest.assert_called_once_with(test_settings, metrics_port=ANY)
            mock_prompt.assert_called_once_with(test_settings, langfuse_client=mock_lf_client)
            mock_pool_builder.assert_called_once_with(test_settings.llm_providers.gemini_api)
            mock_synth.assert_called_once_with(
                test_settings,
                wiring=LlmWiringContext(
                    telemetry_port=mock_tel_adapter,
                    prompt_provider=mock_prompt_prov,
                    metrics_port=ANY,
                    credential_pool=mock_pool,
                ),
            )
            mock_judge.assert_called_once_with(
                test_settings,
                wiring=LlmWiringContext(
                    telemetry_port=mock_tel_adapter,
                    prompt_provider=mock_prompt_prov,
                    metrics_port=ANY,
                    credential_pool=mock_pool,
                ),
            )
            mock_critique.assert_called_once_with(
                llm_synthesis_port=mock_synth_adapter,
                prompt_provider=mock_prompt_prov,
            )
            assert pipeline.media_ingestion_port is mock_ingest_adapter
            assert pipeline.stage_runner.llm_synthesis_port is mock_synth_adapter
            assert pipeline.stage_runner.critique_synthesizer is mock_critique_adapter

    def test_build_sync_channel_use_case_wires_preflight_checker_with_settings(
        self, test_settings: CresmoSettings
    ) -> None:
        with patch("cresmo.bootstrap.composition.build_preflight_checker") as mock_pfc:
            mock_pfc.return_value = MagicMock()
            build_sync_channel_use_case(settings=test_settings, check_ffmpeg=True)
            mock_pfc.assert_called_once_with(test_settings, check_ffmpeg=True)

    def test_gemini_timeout_seconds_wired_into_synthesis_adapters(self, tmp_path: Path) -> None:
        """Verify llm_providers.gemini_api.timeout_seconds propagates to synthesis adapters."""
        settings = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(
                    api_keys=(SecretStr("TEST_FAKE_KEY_FOR_TIMEOUT"),),
                    timeout_seconds=180.0,
                ),
            ),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_api",)),
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
        )

        synthesis_adapter = build_llm_synthesis_adapter(
            settings, wiring=LlmWiringContext(telemetry_port=None)
        )
        assert isinstance(synthesis_adapter, GeminiLlmSynthesisAdapter)
        assert synthesis_adapter.timeout_seconds == 180.0
        assert synthesis_adapter._pool is not None
        assert synthesis_adapter._pool.timeout == 180.0

    def test_build_pipeline_shares_single_gemini_credential_pool_across_synthesis_and_judge(
        self, tmp_path: Path
    ) -> None:
        """Verify build_pipeline injects identical GeminiApiCredentialPool into synthesis and judge."""
        settings = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                gemini_api=GeminiApiProviderSettings(
                    api_keys=(SecretStr("KEY_PRIMARY_POOL"), SecretStr("KEY_SECONDARY_POOL")),
                ),
            ),
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_api",)),
            llm_judge=LlmJudgeSettings(providers=("gemini_api", "ollama")),
            observability=ObservabilitySettings(prometheus=PrometheusSettings(enabled=False)),
        )

        pipeline = build_pipeline(settings=settings)

        synthesis_wrapper = pipeline.stage_runner.llm_synthesis_port
        assert isinstance(synthesis_wrapper, MetricsLlmSynthesisDecorator)
        synthesis_adapter = synthesis_wrapper._inner
        assert isinstance(synthesis_adapter, GeminiLlmSynthesisAdapter)

        judge_adapter = pipeline.stage_runner.llm_judge_port
        assert isinstance(judge_adapter, TelemetryLlmJudgeDecorator)
        preflight = judge_adapter._inner_judge
        assert isinstance(preflight, MechanicalPreflightLlmJudgeDecorator)
        composite = preflight._inner_judge
        assert isinstance(composite, FallbackLlmJudgeAdapter)
        primary_metric = composite.providers[0]
        assert isinstance(primary_metric, MetricsLlmJudgeDecorator)
        primary_judge = primary_metric._inner
        assert isinstance(primary_judge, GeminiLlmJudgeAdapter)

        assert synthesis_adapter._pool is primary_judge._pool

        primary_key, _, _ = synthesis_adapter._pool.lease()
        synthesis_adapter._pool.report_quota_exhausted(primary_key, 300.0)
        assert primary_judge._pool is not None
        judge_key, _, _ = primary_judge._pool.lease()
        assert judge_key == "KEY_SECONDARY_POOL"


class TestBatchScopedBrowserComposition:
    """Verify Composition-Root batch-scoped GeminiWebBrowserSession ownership (ADR-084 / AC-06, AC-08)."""

    def test_open_pipeline_wires_and_closes_session_when_gemini_web_configured(
        self, tmp_path: Path
    ) -> None:
        from cresmo.bootstrap.composition import open_pipeline
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session import (
            GeminiWebBrowserSession,
        )
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (
            GeminiWebLlmSynthesisAdapter,
        )

        settings = CresmoSettings(
            _env_file=None,
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_web",)),
            llm_judge=LlmJudgeSettings(providers=("ollama",)),
            observability=ObservabilitySettings(prometheus=PrometheusSettings(enabled=False)),
        )

        captured_session: GeminiWebBrowserSession | None = None
        with open_pipeline(settings=settings) as pipeline:
            wrapper = pipeline.stage_runner.llm_synthesis_port
            assert isinstance(wrapper, MetricsLlmSynthesisDecorator)
            adapter = wrapper._inner
            assert isinstance(adapter, GeminiWebLlmSynthesisAdapter)
            bound_self = getattr(adapter._transport, "__self__", None)
            assert isinstance(bound_self, GeminiWebBrowserSession)
            captured_session = bound_self
            assert captured_session._closed is False

        assert captured_session is not None
        assert captured_session._closed is True

    def test_open_run_synthesis_use_case_honors_overrides_and_closes_on_exception(
        self, tmp_path: Path
    ) -> None:
        from cresmo.bootstrap.composition import open_run_synthesis_use_case
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session import (
            GeminiWebBrowserSession,
        )
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (
            GeminiWebLlmSynthesisAdapter,
        )

        settings = CresmoSettings(
            _env_file=None,
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
            llm_synthesis=LlmSynthesisSettings(providers=("ollama",)),
            llm_judge=LlmJudgeSettings(providers=("ollama",)),
            observability=ObservabilitySettings(prometheus=PrometheusSettings(enabled=False)),
        )

        captured_session: GeminiWebBrowserSession | None = None
        with pytest.raises(RuntimeError, match="mid-batch crash"):
            with open_run_synthesis_use_case(
                settings=settings,
                overrides=RunSynthesisOverrides(llm_synthesis_providers=("gemini_web",)),
                check_ffmpeg=False,
                enable_warmup=False,
                enable_batch_session=True,
            ) as use_case:
                pipeline = use_case._pipeline_factory()
                wrapper = pipeline.stage_runner.llm_synthesis_port
                assert isinstance(wrapper, MetricsLlmSynthesisDecorator)
                adapter = wrapper._inner
                assert isinstance(adapter, GeminiWebLlmSynthesisAdapter)
                bound_self = getattr(adapter._transport, "__self__", None)
                assert isinstance(bound_self, GeminiWebBrowserSession)
                captured_session = bound_self
                raise RuntimeError("mid-batch crash")

        assert captured_session is not None
        assert captured_session._closed is True

    def test_open_use_cases_skip_session_when_disabled_or_provider_absent(
        self, tmp_path: Path
    ) -> None:
        from cresmo.bootstrap.composition import (
            open_sync_batch_use_case,
            open_sync_channel_use_case,
        )
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_browser import (
            execute_web_turn,
        )
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_session import (
            GeminiWebBrowserSession,
        )
        from cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis import (
            GeminiWebLlmSynthesisAdapter,
        )

        web_settings = CresmoSettings(
            _env_file=None,
            storage=StorageSettings(vault_dir=tmp_path / "vault", data_dir=tmp_path / "data"),
            llm_synthesis=LlmSynthesisSettings(providers=("gemini_web",)),
            llm_judge=LlmJudgeSettings(providers=("ollama",)),
            observability=ObservabilitySettings(prometheus=PrometheusSettings(enabled=False)),
        )
        with open_sync_batch_use_case(
            settings=web_settings,
            check_ffmpeg=False,
            enable_batch_session=False,
        ) as dry_sync_uc:
            wrapper = dry_sync_uc._sync_channel_use_case.pipeline.stage_runner.llm_synthesis_port
            assert isinstance(wrapper, MetricsLlmSynthesisDecorator)
            adapter = wrapper._inner
            assert isinstance(adapter, GeminiWebLlmSynthesisAdapter)
            assert adapter._transport is execute_web_turn

        with open_sync_channel_use_case(
            settings=web_settings,
            check_ffmpeg=False,
            enable_batch_session=True,
        ) as live_sync_uc:
            wrapper_live = live_sync_uc.pipeline.stage_runner.llm_synthesis_port
            assert isinstance(wrapper_live, MetricsLlmSynthesisDecorator)
            adapter_live = wrapper_live._inner
            assert isinstance(adapter_live, GeminiWebLlmSynthesisAdapter)
            session = getattr(adapter_live._transport, "__self__", None)
            assert isinstance(session, GeminiWebBrowserSession)
            assert session._closed is False
        assert session._closed is True
