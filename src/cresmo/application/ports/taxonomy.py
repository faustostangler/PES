"""Application Port for deterministic channel-to-domain taxonomy classification.

Decouples pure Domain/Application logic from external channel catalog files
(e.g., bundled taxonomy JSON or remote configuration catalogs).

Conforms to:
- ADR-001: Modular Monolith Domain Integrity (Ports & Adapters)
- ADR-062: Structural Refactoring & Hexagonal Purity
- ADR-085: Taxonomy-Scoped Sparse Prompt Overlay
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from cresmo.domain.taxonomy import (
    DEFAULT_CHANNEL_CATEGORY,
    DEFAULT_CHANNEL_CLASSIFICATION,
    DEFAULT_CHANNEL_DOMAIN,
    ChannelClassification,
    TaxonomyDomainEntry,
)
from cresmo.domain.value_objects.prompt import PromptSetId

if TYPE_CHECKING:
    from cresmo.domain.value_objects import ChannelName


class ChannelTaxonomyPort(ABC):
    """Abstract Port interface for classifying channels into domain, volatility, and prompt_set."""

    @abstractmethod
    def classify(self, channel_name: ChannelName | str) -> tuple[str, str]:
        """Classify source channel deterministically into (domain, volatility_category)."""
        raise NotImplementedError

    def resolve(
        self,
        channel_name: ChannelName | str,
        *,
        category_override: str = "",
    ) -> ChannelClassification:
        """Resolve full channel classification including sparse prompt_set overlay."""
        clean_override = category_override.strip().lower()
        if clean_override and clean_override != DEFAULT_CHANNEL_DOMAIN:
            return ChannelClassification(
                domain=clean_override,
                volatility=DEFAULT_CHANNEL_CATEGORY,
                prompt_set=PromptSetId.try_from_string_or_default(clean_override),
                has_explicit_prompt_set=False,
            )
        domain, volatility = self.classify(channel_name)
        return ChannelClassification(
            domain=domain,
            volatility=volatility,
            prompt_set=PromptSetId.try_from_string_or_default(domain),
            has_explicit_prompt_set=False,
        )

    def iter_entries(self) -> tuple[TaxonomyDomainEntry, ...]:
        """Return all configured taxonomy domain entries for boot-time cross-validation."""
        return ()


class NoOpChannelTaxonomyPort(ChannelTaxonomyPort):
    """Fallback taxonomy port returning default uncategorized/volatile classification."""

    def classify(self, channel_name: ChannelName | str) -> tuple[str, str]:
        """Return default uncategorized/volatile classification."""
        _ = channel_name
        return (DEFAULT_CHANNEL_DOMAIN, DEFAULT_CHANNEL_CATEGORY)

    def resolve(
        self,
        channel_name: ChannelName | str,
        *,
        category_override: str = "",
    ) -> ChannelClassification:
        """Return default uncategorized/volatile classification."""
        _ = (channel_name, category_override)
        return DEFAULT_CHANNEL_CLASSIFICATION


__all__ = [
    "ChannelTaxonomyPort",
    "NoOpChannelTaxonomyPort",
]
