"""Hermetic unit tests for infrastructure-only Warmable lifecycle (ADR-081)."""

from __future__ import annotations

import threading
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from cresmo.application.pipeline.coordinator import CresmoPipeline
from cresmo.application.pipeline.stage_runner import PipelineStageRunner
from cresmo.application.ports import (
    LlmCritiqueSynthesisPort,
    LlmJudgePort,
    LlmSynthesisPort,
)
from cresmo.bootstrap.composition import build_pipeline
from cresmo.infrastructure.adapters.llm_judge.fallback_judge import FallbackLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_judge.metrics_decorator import MetricsLlmJudgeDecorator
from cresmo.infrastructure.adapters.llm_judge.ollama_judge import OllamaLlmJudgeAdapter
from cresmo.infrastructure.adapters.llm_judge.preflight_decorator import (
    MechanicalPreflightLlmJudgeDecorator,
)
from cresmo.infrastructure.adapters.llm_judge.telemetry_decorator import TelemetryLlmJudgeDecorator
from cresmo.infrastructure.adapters.llm_providers.warmup import (
    Warmable,
    unwrap_primary_adapter,
    warmup_primary_adapter,
)
from cresmo.infrastructure.adapters.llm_synthesis.critique_adapter import LlmCritiqueAdapter
from cresmo.infrastructure.adapters.llm_synthesis.fallback_synthesis import (
    FallbackLlmSynthesisAdapter,
)
from cresmo.infrastructure.adapters.llm_synthesis.metrics_decorator import (
    MetricsLlmSynthesisDecorator,
)
from cresmo.infrastructure.config import (
    CresmoSettings,
    LlmJudgeSettings,
    LlmProvidersSettings,
    LlmSynthesisSettings,
    StorageSettings,
)


class _DummyWarmable:
    def __init__(self) -> None:
        self.calls = 0

    def warmup(self) -> None:
        self.calls += 1


class _DummyNonWarmable:
    pass


class TestHexagonalWarmupPurity:
    """Ensure Application Ports, pipeline orchestrators, and decorators carry zero warmup() leakage."""

    @pytest.mark.parametrize(
        "target",
        [
            LlmSynthesisPort,
            LlmJudgePort,
            LlmCritiqueSynthesisPort,
            PipelineStageRunner,
            CresmoPipeline,
            FallbackLlmSynthesisAdapter,
            MetricsLlmSynthesisDecorator,
            LlmCritiqueAdapter,
        ],
    )
    def test_application_ports_and_decorators_have_no_warmup_method(self, target: type) -> None:
        """Business ports and layer wrappers must not define warmup()."""
        assert not hasattr(target, "warmup")


class TestWarmableAndUnwrapHelpers:
    """Tests for Warmable runtime protocol, unwrap_primary_adapter, and warmup_primary_adapter."""

    def test_warmable_runtime_protocol(self) -> None:
        assert isinstance(_DummyWarmable(), Warmable)
        assert not isinstance(_DummyNonWarmable(), Warmable)

    def test_unwrap_single_and_decorated_synthesis_and_judge(self) -> None:
        leaf = _DummyWarmable()
        assert unwrap_primary_adapter(leaf) is leaf

        synth_decorated = MetricsLlmSynthesisDecorator(leaf)  # type: ignore[arg-type]
        assert unwrap_primary_adapter(synth_decorated) is leaf

        judge_chain = TelemetryLlmJudgeDecorator(
            MechanicalPreflightLlmJudgeDecorator(
                MetricsLlmJudgeDecorator(leaf),  # type: ignore[arg-type]
            )
        )
        assert unwrap_primary_adapter(judge_chain) is leaf

    def test_unwrap_composite_selects_only_primary_zero(self) -> None:
        primary = _DummyWarmable()
        fallback = _DummyWarmable()
        composite_synth = FallbackLlmSynthesisAdapter(
            [
                MetricsLlmSynthesisDecorator(primary),  # type: ignore[arg-type]
                MetricsLlmSynthesisDecorator(fallback),  # type: ignore[arg-type]
            ]
        )
        assert unwrap_primary_adapter(composite_synth) is primary

        composite_judge = TelemetryLlmJudgeDecorator(
            MechanicalPreflightLlmJudgeDecorator(
                FallbackLlmJudgeAdapter([primary, fallback])  # type: ignore[list-item]
            )
        )
        assert unwrap_primary_adapter(composite_judge) is primary

    def test_unwrap_handles_cycles_and_empty_providers_safely(self) -> None:
        class _Cycle:
            pass

        cyclic = _Cycle()
        cyclic._inner = cyclic  # type: ignore[attr-defined]
        assert unwrap_primary_adapter(cyclic) is cyclic

        class _EmptyComposite:
            providers: tuple[object, ...] = ()

        empty = _EmptyComposite()
        assert unwrap_primary_adapter(empty) is empty

    def test_warmup_primary_adapter_warms_only_primary_and_returns_bool(self) -> None:
        primary = _DummyWarmable()
        fallback = _DummyWarmable()
        wrapped = FallbackLlmSynthesisAdapter([primary, fallback])  # type: ignore[list-item]

        assert warmup_primary_adapter(wrapped) is True
        assert primary.calls == 1
        assert fallback.calls == 0

        non_warmable_wrapped = FallbackLlmJudgeAdapter([_DummyNonWarmable(), fallback])  # type: ignore[list-item]
        assert warmup_primary_adapter(non_warmable_wrapped) is False
        assert fallback.calls == 0


class TestOllamaJudgeWarmup:
    """Hermetic tests for OllamaLlmJudgeAdapter background VRAM warmup."""

    def test_warmup_posts_model_and_keep_alive_to_generate_endpoint(self) -> None:
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_client.post.return_value = mock_response
        adapter = OllamaLlmJudgeAdapter(
            http_client=mock_client,
            base_url="http://localhost:11434/",
            model="qwen2.5:14b",
            keep_alive="30m",
            warmup_timeout_seconds=180.0,
        )
        assert isinstance(adapter, Warmable)
        assert adapter._is_warmed_up is False

        adapter.warmup()
        thread = adapter._warmup_thread
        assert isinstance(thread, threading.Thread)
        assert thread.daemon is True
        assert thread.name == "ollama-judge-warmup-qwen2.5:14b"
        thread.join(timeout=2.0)
        assert adapter._is_warmed_up is True

        mock_client.post.assert_called_once_with(
            "http://localhost:11434/api/generate",
            json={"model": "qwen2.5:14b", "keep_alive": "30m"},
            timeout=180.0,
        )
        mock_response.raise_for_status.assert_called_once_with()

    def test_warmup_is_idempotent_while_active_and_after_completion(self) -> None:
        started = threading.Event()
        release = threading.Event()
        mock_client = MagicMock()

        def _slow_post(*args: object, **kwargs: object) -> MagicMock:
            started.set()
            release.wait(timeout=2.0)
            return MagicMock()

        mock_client.post.side_effect = _slow_post
        adapter = OllamaLlmJudgeAdapter(http_client=mock_client, model="qwen2.5:7b")

        adapter.warmup()
        assert started.wait(timeout=2.0)
        first_thread = adapter._warmup_thread
        adapter.warmup()
        assert adapter._warmup_thread is first_thread

        release.set()
        assert first_thread is not None
        first_thread.join(timeout=2.0)

        adapter.warmup()
        assert mock_client.post.call_count == 1

    def test_warmup_error_logs_warning_without_crashing(self) -> None:
        mock_client = MagicMock()
        err = RuntimeError("Ollama daemon offline")
        mock_client.post.side_effect = err
        adapter = OllamaLlmJudgeAdapter(http_client=mock_client, model="qwen2.5:7b")

        with patch("cresmo.infrastructure.adapters.llm_judge.ollama_judge.logger") as mock_logger:
            adapter.warmup()
            assert adapter._warmup_thread is not None
            adapter._warmup_thread.join(timeout=2.0)

        mock_logger.warning.assert_called_once_with(
            "[OllamaLlmJudgeAdapter] Background warmup failed for model '%s': %s",
            "qwen2.5:7b",
            err,
        )


class TestBootstrapEnableWarmupWiring:
    """Verify build_pipeline warmup lifecycle obeys enable_warmup=False default and True opt-in."""

    def test_build_pipeline_warmup_disabled_by_default_and_enabled_when_requested(
        self, tmp_path: Path
    ) -> None:
        settings = CresmoSettings(
            _env_file=None,
            storage=StorageSettings(data_dir=tmp_path / "data", vault_dir=tmp_path / "vault"),
            llm_providers=LlmProvidersSettings(),
            llm_synthesis=LlmSynthesisSettings(providers=("ollama",)),
            llm_judge=LlmJudgeSettings(providers=("ollama",)),
        )
        with (
            patch(
                "cresmo.infrastructure.adapters.llm_synthesis.ollama_synthesis.OllamaLlmSynthesisAdapter.warmup"
            ) as mock_synth_warmup,
            patch(
                "cresmo.infrastructure.adapters.llm_judge.ollama_judge.OllamaLlmJudgeAdapter.warmup"
            ) as mock_judge_warmup,
        ):
            build_pipeline(settings)
            mock_synth_warmup.assert_not_called()
            mock_judge_warmup.assert_not_called()

            build_pipeline(settings, enable_warmup=True)
            mock_synth_warmup.assert_called_once_with()
            mock_judge_warmup.assert_called_once_with()

    def test_build_llm_judge_adapter_wires_keep_alive_and_warmup_timeout(self) -> None:
        from cresmo.bootstrap.factories.llm_judge_factory import build_llm_judge_adapter
        from cresmo.infrastructure.config.llm_providers import OllamaProviderSettings

        settings = CresmoSettings(
            _env_file=None,
            llm_providers=LlmProvidersSettings(
                ollama=OllamaProviderSettings(keep_alive="15m", warmup_timeout_seconds=77.0)
            ),
            llm_judge=LlmJudgeSettings(providers=("ollama",)),
        )
        judge = build_llm_judge_adapter(settings)
        leaf = unwrap_primary_adapter(judge)
        assert isinstance(leaf, OllamaLlmJudgeAdapter)
        assert leaf._keep_alive == "15m"
        assert leaf._warmup_timeout_seconds == 77.0
