"""Decoupled JSON Channel Taxonomy Catalog Adapter.

Loads deterministic channel-to-domain, volatility, and optional prompt_set
classifications from externalized JSON resources, isolating Domain/Application
logic from static datasets.

Conforms to:
    - ADR-001: Modular Monolith Domain Integrity
    - ADR-062: Structural Refactoring & Hexagonal Purity
    - ADR-085: Taxonomy-Scoped Sparse Prompt Overlay
"""

from __future__ import annotations

import importlib.resources
import json
from pathlib import Path
from typing import TYPE_CHECKING, Final, Literal

from pydantic import BaseModel, ConfigDict, Field

from cresmo.application.ports.taxonomy import ChannelTaxonomyPort
from cresmo.domain.exceptions import DomainValidationError
from cresmo.domain.taxonomy import (
    ChannelClassification,
    TaxonomyCatalog,
    TaxonomyDomainEntry,
    resolve_channel_classification,
)
from cresmo.domain.value_objects import PromptSetId
from cresmo.infrastructure.config.catalog import (
    DEFAULT_TAXONOMY_RESOURCE_NAME,
    DEFAULT_TAXONOMY_RESOURCE_PACKAGE,
)

if TYPE_CHECKING:
    from cresmo.domain.value_objects import ChannelName


class TaxonomyCatalogError(Exception):
    """Raised when the channel taxonomy JSON catalog fails loading or schema validation."""


_UTF8_ENCODING: Final[str] = "utf-8"


class TaxonomyDomainSpec(BaseModel):
    """Schema for a single domain entry in taxonomy.json."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    volatility: Literal["volatile", "perennial"]
    channels: list[str] = Field(default_factory=list)
    prompt_set: str | None = None


def load_taxonomy_catalog(taxonomy_path: Path | None = None) -> TaxonomyCatalog:
    """Load and validate channel taxonomy catalog from explicit path or bundled resource.

    Args:
        taxonomy_path: Optional explicit filesystem path overriding bundled taxonomy.json.

    Returns:
        Immutable TaxonomyCatalog mapping domain -> TaxonomyDomainEntry.

    Raises:
        TaxonomyCatalogError: If JSON cannot be read, parsed, or validated.
    """
    if taxonomy_path is not None:
        if not taxonomy_path.exists():
            raise TaxonomyCatalogError(f"Taxonomy catalog file not found: {taxonomy_path}")
        try:
            raw_text = taxonomy_path.read_text(encoding=_UTF8_ENCODING)
        except OSError as exc:
            raise TaxonomyCatalogError(
                f"Failed to read taxonomy JSON '{taxonomy_path}': {exc}"
            ) from exc
    else:
        try:
            resource_traversable = importlib.resources.files(
                DEFAULT_TAXONOMY_RESOURCE_PACKAGE
            ).joinpath(DEFAULT_TAXONOMY_RESOURCE_NAME)
            raw_text = resource_traversable.read_text(encoding=_UTF8_ENCODING)
        except Exception as exc:
            raise TaxonomyCatalogError(f"Failed to load bundled taxonomy resource: {exc}") from exc

    try:
        raw_data = json.loads(raw_text)
    except Exception as exc:
        raise TaxonomyCatalogError(f"Failed to parse taxonomy JSON: {exc}") from exc

    if not isinstance(raw_data, dict):
        raise TaxonomyCatalogError("Taxonomy catalog root must be a JSON object.")

    catalog: dict[str, TaxonomyDomainEntry] = {}
    for domain, entry in raw_data.items():
        if not isinstance(domain, str) or not domain.strip():
            raise TaxonomyCatalogError("Taxonomy domain keys must be non-empty strings.")
        clean_domain = domain.strip()
        if not isinstance(entry, dict):
            raise TaxonomyCatalogError(f"Taxonomy entry '{clean_domain}' must be a JSON object.")
        try:
            spec = TaxonomyDomainSpec(**entry)
        except Exception as exc:
            raise TaxonomyCatalogError(
                f"Failed validating taxonomy entry for '{clean_domain}': {exc}"
            ) from exc

        has_explicit_prompt_set = spec.prompt_set is not None
        raw_prompt_set = spec.prompt_set if spec.prompt_set is not None else clean_domain
        try:
            resolved_prompt_set = PromptSetId.from_string(raw_prompt_set)
        except DomainValidationError as exc:
            raise TaxonomyCatalogError(
                f"Invalid prompt_set for taxonomy entry '{clean_domain}': {exc}"
            ) from exc

        normalized_channels = frozenset(
            ch.lower().strip() for ch in spec.channels if isinstance(ch, str) and ch.strip()
        )
        catalog[clean_domain] = TaxonomyDomainEntry(
            domain=clean_domain,
            volatility=spec.volatility,
            channels=normalized_channels,
            prompt_set=resolved_prompt_set,
            has_explicit_prompt_set=has_explicit_prompt_set,
        )

    return catalog


class JsonTaxonomyCatalogAdapter(ChannelTaxonomyPort):
    """Hexagonal Adapter resolving channel taxonomy from bundled or configured JSON."""

    def __init__(self, taxonomy_path: Path | None = None) -> None:
        """Initialize adapter and eagerly validate the taxonomy JSON catalog."""
        self._catalog: TaxonomyCatalog = load_taxonomy_catalog(taxonomy_path=taxonomy_path)

    def resolve(
        self,
        channel_name: ChannelName | str,
        *,
        category_override: str = "",
    ) -> ChannelClassification:
        """Resolve full channel classification via loaded catalog."""
        return resolve_channel_classification(
            channel_name,
            self._catalog,
            category_override=category_override,
        )

    def classify(self, channel_name: ChannelName | str) -> tuple[str, str]:
        """Classify source channel deterministically via loaded catalog."""
        resolved = self.resolve(channel_name)
        return (resolved.domain, resolved.volatility)

    def iter_entries(self) -> tuple[TaxonomyDomainEntry, ...]:
        """Return immutable tuple of configured taxonomy entries."""
        return tuple(self._catalog.values())


__all__ = [
    "JsonTaxonomyCatalogAdapter",
    "TaxonomyCatalogError",
    "load_taxonomy_catalog",
]
