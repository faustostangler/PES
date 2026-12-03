"""Hexagonal Application Port for Directed Reflection Critique Synthesis (ADR-031, ADR-085)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from cresmo.domain.value_objects import DEFAULT_PROMPT_SET_ID, PromptSetId
from cresmo.domain.value_objects.quality import JudgeEvaluation


class LlmCritiqueSynthesisPort(ABC):
    """Port defining contract for converting structured JudgeEvaluation into directed natural language critique."""

    @abstractmethod
    def synthesize(
        self,
        evaluation: JudgeEvaluation,
        stage_name: str,
        *,
        prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID,
    ) -> str:
        """Synthesize structured verdict criteria failures into concise imperative instructions.

        Args:
            evaluation: The failed JudgeEvaluation containing criteria scores and reasoning.
            stage_name: Unique stage identifier (e.g. 'fluid_prose').
            prompt_set: Scoped PromptSetId resolving sparse critique prompt overlays.

        Returns:
            Concise, directed natural language critique to inject into reflection prompt.
        """
