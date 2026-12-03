"""Domain taxonomy and channel classification primitives for Cresmo Knowledge Synthesis.

Provides deterministic channel handle/URL candidate extraction and catalog-driven
classification into knowledge domains, volatility types, and PromptSetId overlays.
Channel lists are externalized into infrastructure resources behind ChannelTaxonomyPort.

Conforms to:
- SPEC-001: §2.1 (Domain Invariants & Categorization Rules)
- ADR-001: Modular Monolith Domain Integrity
- ADR-062: Structural Refactoring & Hexagonal Purity
- ADR-085: Taxonomy-Scoped Sparse Prompt Overlay
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

from cresmo.domain.value_objects.prompt import DEFAULT_PROMPT_SET_ID, PromptSetId

if TYPE_CHECKING:
    from cresmo.domain.value_objects import ChannelName

DEFAULT_CHANNEL_DOMAIN: str = "uncategorized"
DEFAULT_CHANNEL_CATEGORY: str = "volatile"
YOUTUBE_HANDLE_PATH_MARKER: Final[str] = "/@"
URL_PATH_SEPARATOR: Final[str] = "/"
URL_QUERY_SEPARATOR: Final[str] = "?"
CHANNEL_HANDLE_PREFIX: Final[str] = "@"


@dataclass(frozen=True, slots=True)
class TaxonomyDomainEntry:
    """Validated taxonomy domain entry associating channels with volatility and prompt_set."""

    domain: str
    volatility: str
    channels: frozenset[str]
    prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID
    has_explicit_prompt_set: bool = False


@dataclass(frozen=True, slots=True)
class ChannelClassification:
    """Resolved channel taxonomy classification including sparse prompt overlay target."""

    domain: str = DEFAULT_CHANNEL_DOMAIN
    volatility: str = DEFAULT_CHANNEL_CATEGORY
    prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID
    has_explicit_prompt_set: bool = False


DEFAULT_CHANNEL_CLASSIFICATION: Final[ChannelClassification] = ChannelClassification()

TaxonomyCatalog = Mapping[str, TaxonomyDomainEntry]
ChannelClassifierFn = Callable[["ChannelName | str"], tuple[str, str]]


def _extract_channel_candidates(raw: str) -> list[str]:
    """Extract candidate channel handles, slugs, and normalized tokens from URL or raw text."""
    candidates: list[str] = [raw]
    if YOUTUBE_HANDLE_PATH_MARKER in raw:
        _, _, after_at = raw.partition(YOUTUBE_HANDLE_PATH_MARKER)
        slug = after_at.partition(URL_PATH_SEPARATOR)[0].partition(URL_QUERY_SEPARATOR)[0].strip()
        if slug:
            candidates.extend([f"{CHANNEL_HANDLE_PREFIX}{slug}", slug])
    elif raw.startswith(CHANNEL_HANDLE_PREFIX):
        slug = raw[1:].strip()
        if slug:
            candidates.append(slug)
    elif URL_PATH_SEPARATOR in raw:
        base_raw = raw.partition(URL_QUERY_SEPARATOR)[0]
        parts = [part for part in base_raw.split(URL_PATH_SEPARATOR) if part]
        if parts:
            slug = parts[-1].strip()
            if slug:
                candidates.append(slug)
    return candidates


def resolve_channel_classification(
    channel_name: ChannelName | str,
    catalog: TaxonomyCatalog,
    *,
    category_override: str = "",
) -> ChannelClassification:
    """Resolve full ChannelClassification with frontmatter override and uncategorized fallthrough.

    Precedence:
        1. Non-empty ``category_override`` excluding ``uncategorized``.
        2. Candidate handle/URL/name lookup in ``catalog``.
        3. ``DEFAULT_CHANNEL_CLASSIFICATION``.
    """
    clean_override = category_override.strip().lower()
    if clean_override and clean_override != DEFAULT_CHANNEL_DOMAIN:
        matched_entry = catalog.get(clean_override)
        if matched_entry is not None:
            return ChannelClassification(
                domain=matched_entry.domain,
                volatility=matched_entry.volatility,
                prompt_set=matched_entry.prompt_set,
                has_explicit_prompt_set=matched_entry.has_explicit_prompt_set,
            )
        return ChannelClassification(
            domain=clean_override,
            volatility=DEFAULT_CHANNEL_CATEGORY,
            prompt_set=PromptSetId.try_from_string_or_default(clean_override),
            has_explicit_prompt_set=False,
        )

    raw = str(channel_name).lower().strip()
    candidates = _extract_channel_candidates(raw)

    for name_clean in candidates:
        for entry in catalog.values():
            if name_clean in entry.channels:
                return ChannelClassification(
                    domain=entry.domain,
                    volatility=entry.volatility,
                    prompt_set=entry.prompt_set,
                    has_explicit_prompt_set=entry.has_explicit_prompt_set,
                )

    return DEFAULT_CHANNEL_CLASSIFICATION


def classify_channel_from_catalog(
    channel_name: ChannelName | str,
    catalog: TaxonomyCatalog,
) -> tuple[str, str]:
    """Classify source channel deterministically against an injected taxonomy catalog.

    Args:
        channel_name: Human-readable name, handle, or URL of the channel.
        catalog: Mapping of domain name to TaxonomyDomainEntry.

    Returns:
        Tuple of (domain_name, volatility_category) defaulting to
        (DEFAULT_CHANNEL_DOMAIN, DEFAULT_CHANNEL_CATEGORY).
    """
    resolved = resolve_channel_classification(channel_name, catalog)
    return resolved.domain, resolved.volatility


__all__ = [
    "DEFAULT_CHANNEL_CATEGORY",
    "DEFAULT_CHANNEL_CLASSIFICATION",
    "DEFAULT_CHANNEL_DOMAIN",
    "ChannelClassification",
    "ChannelClassifierFn",
    "TaxonomyCatalog",
    "TaxonomyDomainEntry",
    "classify_channel_from_catalog",
    "resolve_channel_classification",
]
