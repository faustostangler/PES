"""Unit tests for LlmCritiqueAdapter and LlmCritiqueSynthesisPort (ADR-031, ADR-079, ADR-080)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from cresmo.application.ports import LlmSynthesisPort
from cresmo.domain.value_objects import (
    CriterionScore,
    JudgeCriterion,
    JudgeEvaluation,
)
from cresmo.infrastructure.adapters.llm_synthesis.critique_adapter import LlmCritiqueAdapter


def test_critique_synthesizer_warmup_forwards_only_when_configured() -> None:
    """Verify warmup forwards to llm_synthesis_port when configured and is safe when None."""
    LlmCritiqueAdapter(llm_synthesis_port=None).warmup()
    mock_llm = MagicMock(spec=LlmSynthesisPort)
    LlmCritiqueAdapter(llm_synthesis_port=mock_llm).warmup()
    mock_llm.warmup.assert_called_once_with()


def test_critique_synthesizer_passed_evaluation_returns_empty() -> None:
    """Verify that an evaluation that passed returns an empty critique string."""
    adapter = LlmCritiqueAdapter()
    evaluation = JudgeEvaluation(
        target_stage="fluid_prose",
        passed=True,
        overall_score=0.95,
        provider="ollama",
        criteria_scores=(
            CriterionScore(
                criterion=JudgeCriterion.ORALITY_REMOVAL,
                passed=True,
                score=0.95,
                reasoning="Clean prose.",
            ),
        ),
    )
    result = adapter.synthesize(evaluation, "fluid_prose")
    assert result == ""


def test_critique_synthesizer_fallback_when_no_llm_port() -> None:
    """Verify fallback to rule-based critique when no LLM transformation port is wired."""
    adapter = LlmCritiqueAdapter(llm_synthesis_port=None)
    evaluation = JudgeEvaluation(
        target_stage="fluid_prose",
        passed=False,
        overall_score=0.4,
        provider="ollama",
        criteria_scores=(
            CriterionScore(
                criterion=JudgeCriterion.ORALITY_REMOVAL,
                passed=False,
                score=0.4,
                reasoning="Contains 'você sabe' and filler words.",
                improvement_suggestion="Remove filler words.",
            ),
        ),
    )
    result = adapter.synthesize(evaluation, "fluid_prose")
    assert "orality_removal" in result
    assert "Remove filler words." in result


def test_critique_synthesizer_invokes_llm_port() -> None:
    """Verify that LlmCritiqueAdapter formats prompt and invokes LlmSynthesisPort."""
    mock_llm = MagicMock(spec=LlmSynthesisPort)
    mock_llm.synthesize.return_value = "1. Delete all speech fillers.\n2. Ensure neutral tone."

    adapter = LlmCritiqueAdapter(llm_synthesis_port=mock_llm)
    evaluation = JudgeEvaluation(
        target_stage="fluid_prose",
        passed=False,
        overall_score=0.5,
        provider="ollama",
        criteria_scores=(
            CriterionScore(
                criterion=JudgeCriterion.ORALITY_REMOVAL,
                passed=False,
                score=0.5,
                reasoning="Orality marks detected.",
            ),
        ),
    )

    result = adapter.synthesize(evaluation, "fluid_prose")
    assert result == "1. Delete all speech fillers.\n2. Ensure neutral tone."
    mock_llm.synthesize.assert_called_once()
    _, kwargs = mock_llm.synthesize.call_args
    assert kwargs["temperature"] == adapter.temperature


def test_critique_synthesizer_resilient_fallback_on_exception() -> None:
    """Verify graceful fallback to rule-based critique when LlmSynthesisPort raises error."""
    mock_llm = MagicMock(spec=LlmSynthesisPort)
    err = RuntimeError("Ollama socket connection refused")
    mock_llm.synthesize.side_effect = err

    adapter = LlmCritiqueAdapter(llm_synthesis_port=mock_llm)
    evaluation = JudgeEvaluation(
        target_stage="fluid_prose",
        passed=False,
        overall_score=0.3,
        provider="ollama",
        criteria_scores=(
            CriterionScore(
                criterion=JudgeCriterion.SEMANTIC_FAITHFULNESS,
                passed=False,
                score=0.3,
                reasoning="Hallucinated statements.",
            ),
        ),
    )

    with patch(
        "cresmo.infrastructure.adapters.llm_synthesis.critique_adapter.logger"
    ) as mock_logger:
        result = adapter.synthesize(evaluation, "fluid_prose")

    assert "semantic_faithfulness" in result
    assert "Hallucinated statements." in result
    mock_logger.warning.assert_called_once_with(
        "Critique synthesis failed for stage '%s': %s. Falling back to rule-based critique.",
        "fluid_prose",
        err,
    )


def test_critique_synthesizer_uses_custom_prompt_provider() -> None:
    """Verify that LlmCritiqueAdapter delegates prompt resolution to PromptProviderPort."""
    from cresmo.domain.value_objects import PromptKey
    from cresmo.domain.value_objects.prompt import ChatPrompt

    mock_llm = MagicMock(spec=LlmSynthesisPort)
    mock_llm.synthesize.return_value = "1. Direct instruction."
    mock_prompt_provider = MagicMock()
    custom_chat_prompt = ChatPrompt.single_turn(
        user_prompt="CUSTOM PROMPT", system_prompt="CUSTOM SYS"
    )
    mock_prompt_provider.get_prompt.return_value = custom_chat_prompt

    adapter = LlmCritiqueAdapter(
        llm_synthesis_port=mock_llm,
        prompt_provider=mock_prompt_provider,
    )
    evaluation = JudgeEvaluation(
        target_stage="fluid_prose",
        passed=False,
        overall_score=0.4,
        provider="ollama",
        criteria_scores=(
            CriterionScore(
                criterion=JudgeCriterion.ORALITY_REMOVAL,
                passed=False,
                score=0.4,
                reasoning="Orality marks detected.",
            ),
        ),
    )

    result = adapter.synthesize(evaluation, "fluid_prose")
    assert result == "1. Direct instruction."
    mock_prompt_provider.get_prompt.assert_called_once()
    args, kwargs = mock_prompt_provider.get_prompt.call_args
    assert args[0] == PromptKey.CRITIQUE_SYNTHESIS
    assert kwargs["stage_name"] == "fluid_prose"
    assert kwargs["overall_score"] == "0.40"
    assert "orality_removal" in kwargs["criteria_failures"]

    mock_llm.synthesize.assert_called_once_with(
        prompt=custom_chat_prompt,
        temperature=0.1,
    )
