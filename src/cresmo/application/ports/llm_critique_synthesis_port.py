"""Hexagonal Application Port for Directed Reflection Critique Synthesis (ADR-031)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from cresmo.domain.value_objects.quality import JudgeEvaluation


class LlmCritiqueSynthesisPort(ABC):
    """Port defining contract for converting structured JudgeEvaluation into directed natural language critique."""

    @abstractmethod
    def synthesize(
        self,
        evaluation: JudgeEvaluation,
        stage_name: str,
    ) -> str:
        """Synthesize structured verdict criteria failures into concise imperative instructions.

        Args:
            evaluation: The failed JudgeEvaluation containing criteria scores and reasoning.
            stage_name: Unique stage identifier (e.g. 'fluid_prose').

        Returns:
            Concise, directed natural language critique to inject into reflection prompt.
        """

    def warmup(self) -> None:
        """Optional background warmup hook for local critique synthesizer engines."""
        return None
