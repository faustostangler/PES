"""Hermetic Unit Tests for StageConfig and Closed-Loop Reflection in PipelineStageRunner.

Conforms to:
    - ADR-031: Standardized StageConfig, StageTranscript, CandidateText, and Closed-Loop Reflection Quality Fabric
    - SPEC-014: Standardized Stage Execution and Decision-Model Quality Fabric Specification
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pytest

from cresmo.application.pipeline.context import PipelineExecutionContext
from cresmo.application.pipeline.models import PipelineDependencies
from cresmo.application.pipeline.stage_descriptor import StageConfig
from cresmo.application.pipeline.stage_runner import PipelineStageRunner
from cresmo.application.ports import (
    LlmSynthesisPort,
    NoOpMetricsPort,
    NoOpPromptProviderPort,
    NoOpTelemetryPort,
    PromptProviderPort,
)
from cresmo.domain.entities import StageTranscript, UserIdentity
from cresmo.domain.value_objects import (
    CandidateText,
    Channel,
    ChannelId,
    ChannelName,
    ChatMessage,
    ChatPrompt,
    Content,
    ContentId,
    CriterionScore,
    JudgeCriterion,
    JudgeEvaluation,
    MediaProvenance,
    MessageRole,
    PromptKey,
    PromptSetId,
    StageEvaluationSpec,
)


class TestStageConfigRunner:
    """Test suite for StageConfig execution with closed-loop reflection."""

    def test_execute_stage_success_first_attempt(self) -> None:
        telemetry = NoOpTelemetryPort()
        metrics = NoOpMetricsPort()
        mock_judge = MagicMock()
        mock_judge.evaluate.return_value = JudgeEvaluation(
            target_stage="fluid_prose",
            passed=True,
            overall_score=0.95,
            criteria_scores=(
                CriterionScore(
                    criterion=JudgeCriterion.ORALITY_REMOVAL,
                    score=1.0,
                    passed=True,
                ),
            ),
            provider="test_judge",
        )

        mock_llm = MagicMock(spec=LlmSynthesisPort)
        mock_llm.synthesize.return_value = "Cleaned fluid prose text without oralities."

        prompt_provider = NoOpPromptProviderPort()
        runner = PipelineStageRunner(
            PipelineDependencies(
                telemetry_port=telemetry,
                metrics_port=metrics,
                prompt_provider=prompt_provider,
                llm_synthesis_port=mock_llm,
                llm_judge_port=mock_judge,
            )
        )

        source = StageTranscript(
            channel=Channel(name=ChannelName("Channel Alpha")),
            provenance=MediaProvenance(),
            content=Content(
                id=ContentId("content_test"),
                text="Um, so basically, this is raw spoken text.",
            ),
        )

        descriptor = StageConfig[StageTranscript, CandidateText](
            stage_name="fluid_prose",
            transform_prompt_key=PromptKey.FLUID_PROSE,
            eval_spec=StageEvaluationSpec(
                candidate_extractor=lambda c: c.text if isinstance(c, CandidateText) else str(c),
                required_criteria=(JudgeCriterion.ORALITY_REMOVAL,),
                max_attempts=3,
            ),
        )

        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=source.channel,
            content=source.content,
        )

        result = runner.execute_stage(
            descriptor,
            source,
            context=ctx,
        )

        assert isinstance(result, CandidateText)
        assert result.text == "Cleaned fluid prose text without oralities."
        assert mock_llm.synthesize.call_count == 1
        assert mock_judge.evaluate.call_count == 1

    def test_execute_stage_closed_loop_reflection_retry(self) -> None:
        telemetry = NoOpTelemetryPort()
        metrics = MagicMock(spec=NoOpMetricsPort())
        mock_judge = MagicMock()

        # Attempt 1 fails with critique; Attempt 2 passes
        failure_evaluation = JudgeEvaluation(
            target_stage="fluid_prose",
            passed=False,
            overall_score=0.4,
            criteria_scores=(
                CriterionScore(
                    criterion=JudgeCriterion.ORALITY_REMOVAL,
                    score=0.4,
                    passed=False,
                    reasoning="Found verbal filler 'tipo assim'.",
                    improvement_suggestion="Purge all instances of 'tipo assim'.",
                ),
            ),
            provider="test_judge",
        )
        success_evaluation = JudgeEvaluation(
            target_stage="fluid_prose",
            passed=True,
            overall_score=0.98,
            criteria_scores=(
                CriterionScore(
                    criterion=JudgeCriterion.ORALITY_REMOVAL,
                    score=1.0,
                    passed=True,
                ),
            ),
            provider="test_judge",
        )
        mock_judge.evaluate.side_effect = [failure_evaluation, success_evaluation]

        mock_llm = MagicMock(spec=LlmSynthesisPort)
        mock_llm.synthesize.side_effect = [
            "Attempt 1 with remaining verbal crutches.",
            "Attempt 2 fully cleansed of oralities.",
        ]

        prompt_provider = NoOpPromptProviderPort()
        runner = PipelineStageRunner(
            PipelineDependencies(
                telemetry_port=telemetry,
                metrics_port=metrics,
                prompt_provider=prompt_provider,
                llm_synthesis_port=mock_llm,
                llm_judge_port=mock_judge,
            )
        )

        source = StageTranscript(
            channel=Channel(name=ChannelName("Channel Beta")),
            provenance=MediaProvenance(),
            content=Content(
                id=ContentId("content_retry"),
                text="Text with oralities.",
            ),
        )

        descriptor = StageConfig[StageTranscript, CandidateText](
            stage_name="fluid_prose",
            transform_prompt_key=PromptKey.FLUID_PROSE,
            eval_spec=StageEvaluationSpec(
                candidate_extractor=lambda c: c.text if isinstance(c, CandidateText) else str(c),
                required_criteria=(JudgeCriterion.ORALITY_REMOVAL,),
                max_attempts=3,
            ),
        )

        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=source.channel,
            content=source.content,
        )

        result = runner.execute_stage(
            descriptor,
            source,
            context=ctx,
        )

        assert result.text == "Attempt 2 fully cleansed of oralities."
        assert mock_llm.synthesize.call_count == 2
        assert mock_judge.evaluate.call_count == 2

        # Verify critique was injected into prompt on attempt 2
        second_call_prompt = mock_llm.synthesize.call_args_list[1].kwargs.get("prompt")
        assert isinstance(second_call_prompt, ChatPrompt)
        assert "[PREVIOUS ATTEMPT QUALITY FEEDBACK]" in second_call_prompt.messages[-1].content
        assert "tipo assim" in second_call_prompt.messages[-1].content

    def test_execute_stage_with_post_processor(self) -> None:
        telemetry = NoOpTelemetryPort()
        metrics = NoOpMetricsPort()

        mock_llm = MagicMock(spec=LlmSynthesisPort)
        mock_llm.synthesize.return_value = "# Header Title\nClean continuous fluid prose."

        prompt_provider = NoOpPromptProviderPort()
        runner = PipelineStageRunner(
            PipelineDependencies(
                telemetry_port=telemetry,
                metrics_port=metrics,
                prompt_provider=prompt_provider,
                llm_synthesis_port=mock_llm,
                llm_judge_port=None,
            )
        )

        source = StageTranscript(
            channel=Channel(name=ChannelName("Channel Gamma")),
            provenance=MediaProvenance(),
            content=Content(
                id=ContentId("content_post"),
                text="Raw spoken text.",
            ),
        )

        def sample_post_processor(candidate: CandidateText, src: StageTranscript) -> str:
            # Strip header
            return candidate.text.replace("# Header Title\n", "").strip()

        descriptor = StageConfig[StageTranscript, str](
            stage_name="fluid_prose",
            transform_prompt_key=PromptKey.FLUID_PROSE,
            post_processor=sample_post_processor,
        )

        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=source.channel,
            content=source.content,
        )

        result = runner.execute_stage(
            descriptor,
            source,
            context=ctx,
        )

        assert result == "Clean continuous fluid prose."

    def test_execute_stage_symmetric_identity_metadata_parity(self) -> None:
        """Verify strict parity: analytical IDs (channel_id, content_id) and semantic text (channel_name, content_title)."""
        telemetry = NoOpTelemetryPort()
        metrics = NoOpMetricsPort()
        mock_judge = MagicMock()
        mock_judge.evaluate.return_value = JudgeEvaluation(
            target_stage="fluid_prose",
            passed=True,
            overall_score=1.0,
            criteria_scores=(
                CriterionScore(
                    criterion=JudgeCriterion.ORALITY_REMOVAL,
                    score=1.0,
                    passed=True,
                ),
            ),
            provider="test_judge",
        )

        captured_candidate: list[CandidateText] = []

        def capture_candidate(cand: CandidateText) -> str:
            captured_candidate.append(cand)
            return cand.text

        mock_llm = MagicMock(spec=LlmSynthesisPort)
        mock_llm.synthesize.return_value = "Symmetric output text."

        mock_prompt_provider = MagicMock(spec=NoOpPromptProviderPort())
        mock_prompt_provider.get_prompt.return_value = ChatPrompt.single_turn(
            user_prompt="user_prompt", system_prompt="sys_instruction"
        )

        runner = PipelineStageRunner(
            PipelineDependencies(
                telemetry_port=telemetry,
                metrics_port=metrics,
                prompt_provider=mock_prompt_provider,
                llm_synthesis_port=mock_llm,
                llm_judge_port=mock_judge,
            )
        )

        source = StageTranscript(
            channel=Channel(
                name=ChannelName("Sandeco Channel"),
                id=ChannelId("UC_SAND123"),
            ),
            provenance=MediaProvenance(),
            content=Content(
                id=ContentId("content_999"),
                title="SOTA DDD Architecture",
                text="Raw spoken body transcript.",
            ),
        )

        descriptor = StageConfig[StageTranscript, CandidateText](
            stage_name="fluid_prose",
            transform_prompt_key=PromptKey.FLUID_PROSE,
            eval_spec=StageEvaluationSpec(
                candidate_extractor=capture_candidate,
                required_criteria=(JudgeCriterion.ORALITY_REMOVAL,),
                max_attempts=1,
            ),
        )

        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=source.channel,
            content=source.content,
        )

        result = runner.execute_stage(
            descriptor,
            source,
            context=ctx,
        )

        assert isinstance(result, CandidateText)

        # 1. Verify build_transform_prompt received symmetric 2x2 pairs
        mock_prompt_provider.get_prompt.assert_called_once()
        prompt_call_kwargs = mock_prompt_provider.get_prompt.call_args[1]
        assert prompt_call_kwargs["channel_id"] == "UC_SAND123"
        assert prompt_call_kwargs["content_id"] == "content_999"
        assert prompt_call_kwargs["channel_name"] == "Sandeco Channel"
        assert prompt_call_kwargs["content_title"] == "SOTA DDD Architecture"

        # 2. Verify CandidateText.metadata parity
        assert len(captured_candidate) == 1
        cand_meta = captured_candidate[0].metadata
        assert cand_meta["channel_id"] == "UC_SAND123"
        assert cand_meta["content_id"] == "content_999"
        assert cand_meta["channel_name"] == "Sandeco Channel"
        assert cand_meta["content_title"] == "SOTA DDD Architecture"
        assert cand_meta["attempt"] == 1

        # 3. Verify EvaluationContext.metadata parity
        mock_judge.evaluate.assert_called_once()
        eval_ctx = mock_judge.evaluate.call_args[0][0]
        eval_meta = eval_ctx.metadata
        assert eval_meta["channel_id"] == "UC_SAND123"
        assert eval_meta["content_id"] == "content_999"
        assert eval_meta["channel_name"] == "Sandeco Channel"
        assert eval_meta["content_title"] == "SOTA DDD Architecture"
        assert eval_meta["attempt"] == 1

    def test_trace_id_fallback_prioritizes_analytical_channel_id(self) -> None:
        """Verify fallback trace ID prefers analytical channel_id over human channel_name."""
        from cresmo.application.pipeline.stage_telemetry import resolve_active_trace_id

        trace_id = resolve_active_trace_id(
            PipelineExecutionContext(
                user_identity=UserIdentity.worker(),
                channel=Channel(name="Human Channel Name", id=ChannelId("UC_CHAN_123")),
                content=Content(id=ContentId("content_abc"), text="placeholder"),
            )
        )
        assert trace_id == "cresmo_UC_CHAN_123_content_abc"

    def test_generate_candidate_and_evaluate_candidate_isolated(self) -> None:
        """Verify _generate_candidate and _evaluate_candidate can be invoked in isolation."""
        telemetry = NoOpTelemetryPort()
        metrics = NoOpMetricsPort()
        mock_judge = MagicMock()
        mock_judge.evaluate.return_value = JudgeEvaluation(
            target_stage="fluid_prose",
            passed=True,
            overall_score=0.98,
            criteria_scores=(),
            provider="test_judge",
        )

        mock_llm = MagicMock(spec=LlmSynthesisPort)
        mock_llm.synthesize.return_value = "Isolated candidate text"

        prompt_provider = MagicMock()
        prompt_provider.get_prompt.return_value = ChatPrompt.single_turn(
            user_prompt="user prompt", system_prompt="sys instruction"
        )

        PipelineStageRunner(
            PipelineDependencies(
                telemetry_port=telemetry,
                metrics_port=metrics,
                prompt_provider=prompt_provider,
                llm_synthesis_port=mock_llm,
                llm_judge_port=mock_judge,
            )
        )

        descriptor = StageConfig[StageTranscript, CandidateText](
            stage_name="fluid_prose",
            transform_prompt_key=PromptKey.FLUID_PROSE,
            eval_spec=StageEvaluationSpec(
                required_criteria=(),
            ),
        )

        source = StageTranscript(
            channel=Channel(name=ChannelName("Channel A")),
            provenance=MediaProvenance(),
            content=Content(
                id=ContentId("content_isolated"),
                text="Raw ground truth",
            ),
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=source.channel,
            content=source.content,
        )

        from cresmo.application.pipeline.stage_execution import (
            evaluate_stage_candidate,
            generate_stage_candidate,
        )

        # 1. Test isolated candidate generation
        candidate = generate_stage_candidate(
            descriptor,
            source,
            context=ctx,
            prompt_provider=prompt_provider,
            llm_synthesis_port=mock_llm,
            attempt=1,
            active_trace_id="trace_iso_1",
            critique="Focus on parataxis",
        )
        assert candidate.text == "Isolated candidate text"
        assert candidate.stage_name == "fluid_prose"
        assert candidate.metadata["attempt"] == 1
        assert candidate.metadata["channel_name"] == "Channel A"

        # 2. Test isolated candidate evaluation
        eval_result = evaluate_stage_candidate(
            descriptor,
            source,
            candidate,
            context=ctx,
            attempt=1,
            llm_judge_port=mock_judge,
            telemetry_port=telemetry,
            metrics_port=metrics,
        )
        assert eval_result is not None
        assert eval_result.passed is True
        assert eval_result.overall_score == 0.98
        mock_judge.evaluate.assert_called_once()


class TestStageConfigPromptBuilding:
    """Hermetic unit tests for StageConfig defaults, prompt building, and post-processing."""

    def test_stage_config_defaults_and_identity_post_processing(self) -> None:
        cfg = StageConfig[str, CandidateText](
            stage_name="default_stage",
            transform_prompt_key=PromptKey.FLUID_PROSE,
        )
        assert cfg.stage_name == "default_stage"
        assert cfg.transform_prompt_key == PromptKey.FLUID_PROSE
        assert cfg.judge_prompt_key is None
        assert cfg.eval_spec is None
        assert cfg.post_processor is None
        assert cfg.max_attempts == 1
        assert cfg.blocking is False

        cand = CandidateText(stage_name="default_stage", text="unprocessed text")
        assert cfg.post_process(cand, "dummy_source") is cand

    def test_build_transform_prompt_with_context(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        base_prompt = ChatPrompt(
            messages=(ChatMessage(role=MessageRole.USER, content="User instruction"),),
            system_prompt="System instruction",
        )
        mock_provider.get_prompt.return_value = base_prompt

        cfg = StageConfig[str, str](
            stage_name="test_stage",
            transform_prompt_key=PromptKey.FLUID_PROSE,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="MyChan", id=ChannelId("UC_chan")),
            content=Content(id=ContentId("vid_c123"), title="MyTitle", session_id="sess:1"),
        )
        result = cfg.build_transform_prompt(
            mock_provider,
            source="raw_source_text",
            context=ctx,
        )
        mock_provider.get_prompt.assert_called_once_with(
            PromptKey.FLUID_PROSE,
            prompt_set=PromptSetId("default"),
            channel_name="MyChan",
            channel_id="UC_chan",
            content_id="vid_c123",
            content_title="MyTitle",
            file_name="vid_c123.txt",
            raw_text="raw_source_text",
        )
        assert result is base_prompt

    def test_build_transform_prompt_with_channel_without_id(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        mock_provider.get_prompt.return_value = ChatPrompt(
            messages=(ChatMessage(role=MessageRole.USER, content="Text"),),
        )

        cfg = StageConfig[str, str](
            stage_name="test_stage",
            transform_prompt_key=PromptKey.FLUID_PROSE,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="NamedChannel", id=None),
            content=Content(id=ContentId("vid_c123"), title="MyTitle", session_id="sess:2"),
        )
        cfg.build_transform_prompt(
            mock_provider,
            source="raw",
            context=ctx,
        )
        called_kwargs = mock_provider.get_prompt.call_args[1]
        assert called_kwargs["channel_name"] == "NamedChannel"
        assert called_kwargs["channel_id"] == ""

    def test_build_transform_prompt_with_extra_context(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        mock_provider.get_prompt.return_value = ChatPrompt(
            messages=(ChatMessage(role=MessageRole.USER, content="Instruction"),),
        )

        cfg = StageConfig[str, str](
            stage_name="test_stage",
            transform_prompt_key=PromptKey.FLUID_PROSE,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="CustomChan", id=ChannelId("UC_chan")),
            content=Content(id=ContentId("vid_c456"), title="CustomTitle", session_id="sess:3"),
        )
        cfg.build_transform_prompt(
            mock_provider,
            source="custom_text",
            context=ctx,
            extra_param="extra_val",
        )
        mock_provider.get_prompt.assert_called_once_with(
            PromptKey.FLUID_PROSE,
            prompt_set=PromptSetId("default"),
            channel_name="CustomChan",
            channel_id="UC_chan",
            content_id="vid_c456",
            content_title="CustomTitle",
            file_name="vid_c456.txt",
            raw_text="custom_text",
            extra_param="extra_val",
        )

    def test_build_transform_prompt_source_extraction_variants(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        mock_provider.get_prompt.return_value = ChatPrompt(
            messages=(ChatMessage(role=MessageRole.USER, content="Text"),),
        )

        cfg = StageConfig[object, str](
            stage_name="test_stage",
            transform_prompt_key=PromptKey.FLUID_PROSE,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="Chan"),
            content=Content(id=ContentId("vid_1001"), session_id="sess:4"),
        )

        # 1. StageTranscript source
        source_transcript = StageTranscript(
            channel=Channel(name="Chan"),
            provenance=MediaProvenance(),
            content=Content(id="vid_1001", text="extracted from content.text"),
        )

        cfg.build_transform_prompt(mock_provider, source=source_transcript, context=ctx)
        assert mock_provider.get_prompt.call_args[1]["raw_text"] == "extracted from content.text"

        # 2. CandidateText source
        cand = CandidateText(stage_name="test_stage", text="extracted from text")

        cfg.build_transform_prompt(mock_provider, source=cand, context=ctx)
        assert mock_provider.get_prompt.call_args[1]["raw_text"] == "extracted from text"

        # 3. Fallback to str(source)
        class CustomObj:
            def __str__(self) -> str:
                return "custom_str_repr"

        cfg.build_transform_prompt(mock_provider, source=CustomObj(), context=ctx)
        assert mock_provider.get_prompt.call_args[1]["raw_text"] == "custom_str_repr"

    def test_build_transform_prompt_with_critique_multi_turn(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        base_prompt = ChatPrompt(
            messages=(
                ChatMessage(role=MessageRole.USER, content="Example user question"),
                ChatMessage(role=MessageRole.ASSISTANT, content="Example assistant response"),
                ChatMessage(role=MessageRole.USER, content="Actual task instruction"),
            ),
            system_prompt="System prompt directive",
        )
        mock_provider.get_prompt.return_value = base_prompt

        cfg = StageConfig[str, str](
            stage_name="test_stage",
            transform_prompt_key=PromptKey.FLUID_PROSE,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="Chan"),
            content=Content(id=ContentId("vid_1001"), session_id="sess:5"),
        )
        result = cfg.build_transform_prompt(
            mock_provider,
            source="raw",
            context=ctx,
            critique="Colloquialism detected: 'tipo assim'.",
        )

        assert len(result.messages) == 3
        # First message (USER) must NOT have critique appended
        assert result.messages[0].role == MessageRole.USER
        assert result.messages[0].content == "Example user question"
        # Second message (ASSISTANT) must NOT be mutated
        assert result.messages[1].role == MessageRole.ASSISTANT
        assert result.messages[1].content == "Example assistant response"
        # Only the final USER message must have the critique appended
        assert result.messages[2].role == MessageRole.USER
        assert result.messages[2].content == (
            "Actual task instruction\n\n[PREVIOUS ATTEMPT QUALITY FEEDBACK]\n"
            "The previous generation failed quality evaluation:\n"
            "Colloquialism detected: 'tipo assim'.\n"
            "Please correct these defects in your output."
        )
        assert result.system_prompt == "System prompt directive"

    def test_build_transform_prompt_with_critique_empty_messages_system_only(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        base_prompt = ChatPrompt(
            messages=(),
            system_prompt="System only directive",
        )
        mock_provider.get_prompt.return_value = base_prompt

        cfg = StageConfig[str, str](
            stage_name="test_stage",
            transform_prompt_key=PromptKey.FLUID_PROSE,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="Chan"),
            content=Content(id=ContentId("vid_1001"), session_id="sess:6"),
        )
        result = cfg.build_transform_prompt(
            mock_provider,
            source="raw",
            context=ctx,
            critique="Missing citations.",
        )

        assert len(result.messages) == 1
        assert result.messages[0].role == MessageRole.USER
        expected_content = (
            "[PREVIOUS ATTEMPT QUALITY FEEDBACK]\n"
            "The previous generation failed quality evaluation:\n"
            "Missing citations.\n"
            "Please correct these defects in your output."
        )
        assert result.messages[0].content == expected_content
        assert result.system_prompt == "System only directive"

    def test_build_transform_prompt_appends_draft_when_provider_omits_current_text(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        mock_provider.get_prompt.return_value = ChatPrompt(
            messages=(ChatMessage(role=MessageRole.USER, content="Transcrição:\nsource text"),),
            system_prompt="System prompt",
        )
        cfg = StageConfig[str, str](
            stage_name="gap_filler",
            transform_prompt_key=PromptKey.GAP_FILLER,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="Chan", id=ChannelId("UC_1")),
            content=Content(id=ContentId("vid_draft1"), title="Title", session_id="sess:d1"),
        )

        result = cfg.build_transform_prompt(
            mock_provider,
            source="source text",
            context=ctx,
            pass_num=2,
            prev_pass_num=1,
            total_passes=3,
            current_text="Pass 1 expanded text.",
        )

        passed_kwargs = mock_provider.get_prompt.call_args.kwargs
        assert (
            passed_kwargs["draft_section"]
            == '\n<draft pass="1">\nPass 1 expanded text.\n</draft>\n'
        )
        user_msg = result.messages[-1].content
        assert "Transcrição:\nsource text" in user_msg
        assert "Pass 2/3 — REFINE mode" in user_msg
        assert '<draft pass="1">\nPass 1 expanded text.\n</draft>' in user_msg

    def test_build_transform_prompt_does_not_duplicate_draft_when_provider_renders_it(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        already_rendered = (
            'Transcrição:\nsource text\n<draft pass="1">\nPass 1 expanded text.\n</draft>\n'
        )
        mock_provider.get_prompt.return_value = ChatPrompt(
            messages=(ChatMessage(role=MessageRole.USER, content=already_rendered),),
            system_prompt="System prompt",
        )
        cfg = StageConfig[str, str](
            stage_name="gap_filler",
            transform_prompt_key=PromptKey.GAP_FILLER,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="Chan", id=ChannelId("UC_1")),
            content=Content(id=ContentId("vid_draft2"), title="Title", session_id="sess:d2"),
        )

        result = cfg.build_transform_prompt(
            mock_provider,
            source="source text",
            context=ctx,
            pass_num=2,
            prev_pass_num=1,
            total_passes=3,
            current_text="Pass 1 expanded text.",
        )

        user_msg = result.messages[-1].content
        assert user_msg == already_rendered
        assert user_msg.count("<draft pass=") == 1

    def test_build_transform_prompt_preserves_draft_and_critique_ordering(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        mock_provider.get_prompt.return_value = ChatPrompt(
            messages=(ChatMessage(role=MessageRole.USER, content="Base source prompt"),),
        )
        cfg = StageConfig[str, str](
            stage_name="gap_filler",
            transform_prompt_key=PromptKey.GAP_FILLER,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="Chan", id=ChannelId("UC_1")),
            content=Content(id=ContentId("vid_draft3"), title="Title", session_id="sess:d3"),
        )

        result = cfg.build_transform_prompt(
            mock_provider,
            source="raw",
            context=ctx,
            critique="Deepen causal mechanism.",
            pass_num=2,
            prev_pass_num=1,
            total_passes=3,
            current_text="Pass 1 text.",
        )

        user_msg = result.messages[-1].content
        draft_idx = user_msg.find('<draft pass="1">\nPass 1 text.\n</draft>')
        critique_idx = user_msg.find("[PREVIOUS ATTEMPT QUALITY FEEDBACK]")
        assert draft_idx != -1
        assert critique_idx > draft_idx

    def test_post_process_invokes_callable_with_exact_candidate_and_source(self) -> None:
        received_args: list[tuple[Any, Any]] = []

        def custom_processor(cand: CandidateText, src: StageTranscript) -> str:
            received_args.append((cand, src))
            return f"Processed: {src.channel.name} -> {cand.text}"

        cfg = StageConfig[StageTranscript, str](
            stage_name="test_stage",
            transform_prompt_key=PromptKey.FLUID_PROSE,
            post_processor=custom_processor,
        )
        src = StageTranscript(
            channel=Channel(name=ChannelName("ChanA")),
            provenance=MediaProvenance(),
            content=Content(
                id=ContentId("cid1"),
                text="source_body",
            ),
        )
        cand = CandidateText(stage_name="test_stage", text="candidate_body")
        out = cfg.post_process(cand, src)

        assert out == "Processed: ChanA -> candidate_body"
        assert len(received_args) == 1
        assert received_args[0][0] is cand
        assert received_args[0][1] is src

    def test_stage_config_rejects_non_callable_saturation_policy_with_type_name(self) -> None:
        with pytest.raises(
            TypeError,
            match=r"^StageConfig\.saturation_policy must be callable, got int\.$",
        ):
            StageConfig[str, str](
                stage_name="bad_sat",
                transform_prompt_key=PromptKey.FLUID_PROSE,
                saturation_policy=123,  # type: ignore[arg-type]
            )

    def test_build_transform_prompt_draft_pass_fallback_variants(self) -> None:
        mock_provider = MagicMock(spec=PromptProviderPort)
        mock_provider.get_prompt.return_value = ChatPrompt(
            messages=(ChatMessage(role=MessageRole.USER, content="Base prompt"),),
        )
        cfg = StageConfig[str, str](
            stage_name="gap_filler",
            transform_prompt_key=PromptKey.GAP_FILLER,
        )
        ctx = PipelineExecutionContext(
            user_identity=UserIdentity.worker(),
            channel=Channel(name="Chan", id=ChannelId("UC_1")),
            content=Content(id=ContentId("vid_draft_var"), title="Title", session_id="sess:dv"),
        )

        # 1. Default pass_num=2, no prev_pass_num, no total_passes -> <draft pass="1"> and REFINE mode
        res_default = cfg.build_transform_prompt(
            mock_provider,
            source="raw",
            context=ctx,
            current_text="draft text",
        )
        assert (
            mock_provider.get_prompt.call_args.kwargs["draft_section"]
            == '\n<draft pass="1">\ndraft text\n</draft>\n'
        )
        assert "[REFINE mode: Iterative Expansion]" in res_default.messages[-1].content

        # 2. pass_num=3, total_passes=None, prev_pass_num=None -> <draft pass="2"> and REFINE mode
        res_pass3 = cfg.build_transform_prompt(
            mock_provider,
            source="raw",
            context=ctx,
            pass_num=3,
            current_text="draft text",
        )
        assert '<draft pass="2">\ndraft text\n</draft>' in res_pass3.messages[-1].content
        assert "[REFINE mode: Iterative Expansion]" in res_pass3.messages[-1].content

        # 3. pass_num=1, total_passes=3, prev_pass_num=None -> clamped <draft pass="1">
        res_pass1 = cfg.build_transform_prompt(
            mock_provider,
            source="raw",
            context=ctx,
            pass_num=1,
            total_passes=3,
            current_text="draft text",
        )
        assert '<draft pass="1">\ndraft text\n</draft>' in res_pass1.messages[-1].content
        assert "[Pass 1/3 — REFINE mode: Iterative Expansion]" in res_pass1.messages[-1].content

        # 4. Explicit prev_pass_num=5 overrides pass_num calculation
        res_prev5 = cfg.build_transform_prompt(
            mock_provider,
            source="raw",
            context=ctx,
            pass_num=2,
            prev_pass_num=5,
            current_text="draft text",
        )
        assert '<draft pass="5">\ndraft text\n</draft>' in res_prev5.messages[-1].content
