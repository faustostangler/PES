"""Unit tests for Taxonomy-Scoped PromptSetId Conveyor Wiring, GenAI Linking, and Boot Validation (ADR-085)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from cresmo.application.pipeline.context import PipelineExecutionContext
from cresmo.application.pipeline.coordinator import CresmoPipeline, PipelineCoordinatorOptions
from cresmo.application.pipeline.models import PipelineDependencies
from cresmo.application.pipeline.stage_descriptor import StageConfig
from cresmo.application.pipeline.stage_factory import StageFactory
from cresmo.application.pipeline.stage_runner import PipelineStageRunner
from cresmo.application.ports import (
    LlmCritiqueSynthesisPort,
    LlmJudgePort,
    LlmSynthesisPort,
    NoOpMetricsPort,
    PromptProviderPort,
)
from cresmo.bootstrap.factories.adapter_factory import validate_taxonomy_prompt_sets
from cresmo.domain.entities import StageTranscript, UserIdentity
from cresmo.domain.value_objects import (
    Channel,
    ChannelName,
    ChatPrompt,
    Content,
    ContentId,
    CriterionScore,
    JudgeCriterion,
    JudgeEvaluation,
    MediaProvenance,
    PromptKey,
    PromptSetId,
    StageEvaluationSpec,
    StageExecutionPolicy,
)
from cresmo.infrastructure.adapters.prompts.catalog import load_prompt_catalog
from cresmo.infrastructure.adapters.taxonomy.json_taxonomy_adapter import (
    JsonTaxonomyCatalogAdapter,
    TaxonomyCatalogError,
)
from cresmo.infrastructure.adapters.telemetry.genai import build_genai_attributes
from tests.doubles.mock_adapters import InMemoryVaultAdapter, MockMediaIngestionPort
from tests.doubles.telemetry_fake import InMemoryTelemetryPort


def _write_minimal_overlay_catalog(root: Path, *, set_name: str = "tech_ai") -> Path:
    bundled = load_prompt_catalog()
    default_dir = root / "prompts" / "default"
    default_dir.mkdir(parents=True, exist_ok=True)
    default_manifest: dict[str, dict[str, object]] = {}
    for key, spec in bundled.items():
        key_dir = default_dir / key.value
        key_dir.mkdir(parents=True, exist_ok=True)
        (key_dir / "system.md").write_text(spec.system_prompt, encoding="utf-8")
        (key_dir / "user.md").write_text(spec.user_prompt, encoding="utf-8")
        entry: dict[str, object] = {
            "description": spec.description,
            "type": "chat",
            "skills": list(spec.skills),
        }
        if spec.langfuse_slug is not None:
            entry["langfuse_slug"] = spec.langfuse_slug
        default_manifest[key.value] = entry

    overlay_dir = root / "prompts" / set_name / "fluid_prose"
    overlay_dir.mkdir(parents=True, exist_ok=True)
    (overlay_dir / "system.md").write_text(
        "Overlay system {{description}}\n{{skill_block}}",
        encoding="utf-8",
    )
    manifest_file = root / "prompts.json"
    manifest_file.write_text(
        json.dumps(
            {"sets": {"default": default_manifest, set_name: {"fluid_prose": {}}}}, indent=2
        ),
        encoding="utf-8",
    )
    return manifest_file


class TestTaxonomyPromptSetWiring:
    """Verify symmetric propagation of PromptSetId across Coordinator, Runner, Judge, Critique, and Telemetry."""

    def test_stage_config_preserves_prompt_provenance_across_draft_and_critique(self) -> None:
        provider = MagicMock(spec=PromptProviderPort)
        provider.get_prompt.return_value = ChatPrompt.single_turn(
            user_prompt="Base user",
            system_prompt="Base sys",
            prompt_name="tech_ai/cresmo-gap-filler",
            prompt_version=5,
        )
        cfg = StageConfig[StageTranscript, str](
            stage_name="gap_filler",
            transform_prompt_key=PromptKey.GAP_FILLER,
        )
        channel = Channel(name="Fabio Akita", category="tech_ai")
        content = Content(id=ContentId("vid_123456"), title="Title", text="Source")
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=channel,
            content=content,
            prompt_set=PromptSetId("tech_ai"),
        )
        source = StageTranscript(channel=channel, provenance=MediaProvenance(), content=content)

        rendered = cfg.build_transform_prompt(
            provider,
            source,
            context=ctx,
            critique="Fix missing stats.",
            current_text="Draft pass 1",
            pass_num=2,
            total_passes=3,
        )
        assert rendered.prompt_name == "tech_ai/cresmo-gap-filler"
        assert rendered.prompt_version == 5
        _, kwargs = provider.get_prompt.call_args
        assert kwargs["prompt_set"] == PromptSetId("tech_ai")

    def test_stage_runner_propagates_prompt_set_to_synthesis_judge_and_critique(self) -> None:
        telemetry = InMemoryTelemetryPort()
        metrics = NoOpMetricsPort()
        prompt_provider = MagicMock(spec=PromptProviderPort)
        prompt_provider.get_prompt.return_value = ChatPrompt.single_turn(
            user_prompt="Prompt",
            system_prompt="Sys",
            prompt_name="tech_ai/cresmo-fluid-prose",
            prompt_version=2,
        )
        llm_synth = MagicMock(spec=LlmSynthesisPort)
        llm_synth.synthesize.return_value = "Synthesized fluid prose."

        llm_judge = MagicMock(spec=LlmJudgePort)
        llm_judge.evaluate.side_effect = [
            JudgeEvaluation(
                target_stage="fluid_prose",
                passed=False,
                overall_score=0.5,
                criteria_scores=(
                    CriterionScore(
                        criterion=JudgeCriterion.ORALITY_REMOVAL,
                        score=0.5,
                        passed=False,
                        reasoning="Orality found.",
                    ),
                ),
                provider="test",
            ),
            JudgeEvaluation(
                target_stage="fluid_prose",
                passed=True,
                overall_score=0.95,
                criteria_scores=(
                    CriterionScore(
                        criterion=JudgeCriterion.ORALITY_REMOVAL,
                        score=0.95,
                        passed=True,
                    ),
                ),
                provider="test",
            ),
        ]

        critique_synth = MagicMock(spec=LlmCritiqueSynthesisPort)
        critique_synth.synthesize.return_value = "Remove filler."

        runner = PipelineStageRunner(
            PipelineDependencies(
                telemetry_port=telemetry,
                metrics_port=metrics,
                prompt_provider=prompt_provider,
                llm_synthesis_port=llm_synth,
                llm_judge_port=llm_judge,
                judge_max_attempts=2,
                critique_synthesizer=critique_synth,
            )
        )

        tech_set = PromptSetId("tech_ai")
        channel = Channel(name="Fabio Akita", category="tech_ai")
        content = Content(id=ContentId("vid_987654"), title="T", text="Raw")
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=channel,
            content=content,
            prompt_set=tech_set,
        )
        stage_cfg = StageConfig[StageTranscript, str](
            stage_name="fluid_prose",
            transform_prompt_key=PromptKey.FLUID_PROSE,
            judge_prompt_key=PromptKey.JUDGE_FLUID_PROSE,
            eval_spec=StageEvaluationSpec(
                required_criteria=(JudgeCriterion.ORALITY_REMOVAL,),
                max_attempts=2,
            ),
            max_attempts=2,
        )
        source = StageTranscript(channel=channel, provenance=MediaProvenance(), content=content)

        runner.execute_stage(stage_cfg, source, context=ctx)

        assert llm_judge.evaluate.call_args_list[0].args[0].prompt_set == tech_set
        assert critique_synth.synthesize.call_args.kwargs["prompt_set"] == tech_set
        assert any(
            span.attributes.get("cresmo.stage.prompt_set") == "tech_ai" for span in telemetry.spans
        )

    def test_coordinator_resolves_taxonomy_uncategorized_fallthrough_and_backfills_category(
        self, tmp_path: Path
    ) -> None:
        taxonomy_file = tmp_path / "taxonomy.json"
        taxonomy_file.write_text(
            '{"tech_ai": {"volatility": "perennial", "channels": ["fabio akita"]}}',
            encoding="utf-8",
        )
        taxonomy_port = JsonTaxonomyCatalogAdapter(taxonomy_path=taxonomy_file)

        captured_contexts: list[PipelineExecutionContext] = []

        prompt_provider = MagicMock(spec=PromptProviderPort)
        prompt_provider.resolve_prompt_set.return_value = PromptSetId("tech_ai")
        prompt_provider.get_prompt.return_value = ChatPrompt.single_turn("U", "S")

        llm_synth = MagicMock(spec=LlmSynthesisPort)
        llm_synth.synthesize.return_value = (
            "# Title\n\nBody paragraph.\n\n### Extra Info\n\n- Datum: 2025."
        )

        runner = PipelineStageRunner(
            PipelineDependencies(
                telemetry_port=InMemoryTelemetryPort(),
                metrics_port=NoOpMetricsPort(),
                prompt_provider=prompt_provider,
                llm_synthesis_port=llm_synth,
                stage_factory=StageFactory(policy=StageExecutionPolicy(expansion_max_passes=1)),
            )
        )

        orig_execute = runner.execute_stage

        def _spy_execute(stage, source, *, context, max_passes=None):  # type: ignore[no-untyped-def]
            captured_contexts.append(context)
            return orig_execute(stage, source, context=context, max_passes=max_passes)

        runner.execute_stage = _spy_execute  # type: ignore[method-assign]

        pipeline = CresmoPipeline(
            media_ingestion_port=MockMediaIngestionPort(),
            vault_port=InMemoryVaultAdapter(),
            stage_runner=runner,
            options=PipelineCoordinatorOptions(taxonomy_port=taxonomy_port),
        )

        # Stored raw artifact had 'uncategorized' category -> MUST still classify as tech_ai!
        raw = StageTranscript(
            channel=Channel(name=ChannelName("Fabio Akita"), category="uncategorized"),
            provenance=MediaProvenance(),
            content=Content(id=ContentId("vid_akita_1"), title="Ep", text="Raw transcript body."),
        )
        pipeline.execute(raw=raw, expansion_max_passes=1)

        assert captured_contexts
        assert captured_contexts[0].prompt_set == PromptSetId("tech_ai")
        assert captured_contexts[0].channel.category == "tech_ai"

    def test_build_genai_attributes_emits_langfuse_prompt_name_and_version(self) -> None:
        attrs = build_genai_attributes(
            system="google",
            model="gemini-3.5-flash-lite",
            prompt_tokens=10,
            candidate_tokens=20,
            prompt_name="tech_ai/cresmo-fluid-prose",
            prompt_version=4,
        )
        assert attrs["langfuse.observation.prompt.name"] == "tech_ai/cresmo-fluid-prose"
        assert attrs["langfuse.observation.prompt.version"] == 4

    def test_validate_taxonomy_prompt_sets_allows_implicit_fallback_and_rejects_missing_explicit(
        self, tmp_path: Path
    ) -> None:
        manifest_file = _write_minimal_overlay_catalog(tmp_path, set_name="tech_ai")
        catalog = load_prompt_catalog(manifest_file)

        # Implicit domain 'entertainment' without overlay is valid (falls back to default)
        implicit_tax = tmp_path / "tax_implicit.json"
        implicit_tax.write_text(
            '{"entertainment": {"volatility": "volatile", "channels": ["canal 90"]}, '
            '"tech_ai": {"volatility": "perennial", "prompt_set": "tech_ai", "channels": []}}',
            encoding="utf-8",
        )
        validate_taxonomy_prompt_sets(JsonTaxonomyCatalogAdapter(implicit_tax), catalog)

        # Explicit prompt_set missing from PromptCatalog fails fast at boot
        broken_tax = tmp_path / "tax_broken.json"
        broken_tax.write_text(
            '{"politics_br": {"volatility": "volatile", "prompt_set": "missing_overlay", "channels": []}}',
            encoding="utf-8",
        )
        with pytest.raises(TaxonomyCatalogError, match="missing_overlay"):
            validate_taxonomy_prompt_sets(JsonTaxonomyCatalogAdapter(broken_tax), catalog)
