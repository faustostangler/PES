"""Unit tests for Cresmo Domain Taxonomy and Channel Classification.

Verifies deterministic channel-to-knowledge-domain mapping, volatility assignment,
case normalization, and default fallback per SPEC-001 §2.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from cresmo.application.ports import ChannelTaxonomyPort, NoOpChannelTaxonomyPort
from cresmo.domain.taxonomy import (
    DEFAULT_CHANNEL_CATEGORY,
    DEFAULT_CHANNEL_CLASSIFICATION,
    DEFAULT_CHANNEL_DOMAIN,
    ChannelClassification,
    TaxonomyCatalog,
    TaxonomyDomainEntry,
    _extract_channel_candidates,
    classify_channel_from_catalog,
    resolve_channel_classification,
)
from cresmo.domain.value_objects import DEFAULT_PROMPT_SET_ID, ChannelName, PromptSetId
from cresmo.infrastructure.adapters.taxonomy.json_taxonomy_adapter import (
    JsonTaxonomyCatalogAdapter,
    TaxonomyCatalogError,
)


class TestDomainTaxonomy:
    """Hermetic unit tests for pure domain taxonomy resolution and JSON catalog adapter."""

    def test_pure_classify_channel_from_catalog(self) -> None:
        catalog: TaxonomyCatalog = {
            "politics_br": TaxonomyDomainEntry(
                domain="politics_br",
                volatility="volatile",
                channels=frozenset({"ancapsu", "visão libertária"}),
                prompt_set=PromptSetId("current_affairs"),
                has_explicit_prompt_set=True,
            ),
            "tech_ai": TaxonomyDomainEntry(
                domain="tech_ai",
                volatility="perennial",
                channels=frozenset({"fabio akita"}),
                prompt_set=PromptSetId("tech_ai"),
                has_explicit_prompt_set=False,
            ),
        }
        assert classify_channel_from_catalog("ancapsu", catalog) == ("politics_br", "volatile")
        assert classify_channel_from_catalog("  VISÃO LIBERTÁRIA  ", catalog) == (
            "politics_br",
            "volatile",
        )
        assert classify_channel_from_catalog(ChannelName("Fabio Akita"), catalog) == (
            "tech_ai",
            "perennial",
        )
        assert classify_channel_from_catalog("https://youtube.com/@ancapsu/about", catalog) == (
            "politics_br",
            "volatile",
        )
        assert classify_channel_from_catalog("unknown channel", catalog) == (
            "uncategorized",
            "volatile",
        )
        assert NoOpChannelTaxonomyPort().classify("ancapsu") == ("uncategorized", "volatile")

    def test_resolve_channel_classification_precedence_and_uncategorized_fallthrough(self) -> None:
        catalog: TaxonomyCatalog = {
            "politics_br": TaxonomyDomainEntry(
                domain="politics_br",
                volatility="volatile",
                channels=frozenset({"ancapsu"}),
                prompt_set=PromptSetId("current_affairs"),
                has_explicit_prompt_set=True,
            ),
            "tech_ai": TaxonomyDomainEntry(
                domain="tech_ai",
                volatility="perennial",
                channels=frozenset({"fabio akita"}),
                prompt_set=PromptSetId("tech_ai"),
                has_explicit_prompt_set=False,
            ),
        }

        # Explicit registered category override wins over channel name
        overridden = resolve_channel_classification(
            "fabio akita", catalog, category_override="politics_br"
        )
        assert overridden == ChannelClassification(
            domain="politics_br",
            volatility="volatile",
            prompt_set=PromptSetId("current_affairs"),
            has_explicit_prompt_set=True,
        )

        overridden_perennial = resolve_channel_classification(
            "ancapsu", catalog, category_override="tech_ai"
        )
        assert overridden_perennial == ChannelClassification(
            domain="tech_ai",
            volatility="perennial",
            prompt_set=PromptSetId("tech_ai"),
            has_explicit_prompt_set=False,
        )

        # Channel lookup preserves explicit prompt_set metadata
        explicit_match = resolve_channel_classification("ancapsu", catalog)
        assert explicit_match == ChannelClassification(
            domain="politics_br",
            volatility="volatile",
            prompt_set=PromptSetId("current_affairs"),
            has_explicit_prompt_set=True,
        )

        # Stored frontmatter 'uncategorized' MUST NOT block classification by channel name
        fallthrough = resolve_channel_classification(
            "fabio akita", catalog, category_override="uncategorized"
        )
        assert fallthrough == ChannelClassification(
            domain="tech_ai",
            volatility="perennial",
            prompt_set=PromptSetId("tech_ai"),
            has_explicit_prompt_set=False,
        )

        # Unregistered custom category override uses sanitized PromptSetId or default
        custom_override = resolve_channel_classification(
            "unknown", catalog, category_override="custom_lab"
        )
        assert custom_override == ChannelClassification(
            domain="custom_lab",
            volatility="volatile",
            prompt_set=PromptSetId("custom_lab"),
            has_explicit_prompt_set=False,
        )

        unsafe_override = resolve_channel_classification(
            "unknown", catalog, category_override="../bad/cat"
        )
        assert unsafe_override == ChannelClassification(
            domain="../bad/cat",
            volatility="volatile",
            prompt_set=DEFAULT_PROMPT_SET_ID,
            has_explicit_prompt_set=False,
        )

        assert resolve_channel_classification("unknown", catalog) == DEFAULT_CHANNEL_CLASSIFICATION

    @pytest.mark.parametrize(
        ("channel_name", "expected_domain", "expected_volatility"),
        [
            # 1. Politics BR (Volatile)
            ("ancapsu", "politics_br", "volatile"),
            ("deltan dallagnol", "politics_br", "volatile"),
            ("  VISÃO LIBERTÁRIA  ", "politics_br", "volatile"),
            # 2. Geopolitics (Volatile)
            ("china unscripted", "geopolitics", "volatile"),
            ("serpentza", "geopolitics", "volatile"),
            ("  PROFESSOR RICARDO MARCILIO  ", "geopolitics", "volatile"),
            # 3. Tech & AI (Perennial)
            ("fabio akita", "tech_ai", "perennial"),
            ("ai engineer", "tech_ai", "perennial"),
            ("  FABIO AKITA  ", "tech_ai", "perennial"),
            # 4. Finance (Perennial)
            ("fernando ulrich", "finance", "perennial"),
            ("o primo rico", "finance", "perennial"),
            ("  FERNANDO ULRICH  ", "finance", "perennial"),
            # 5. Engineering (Perennial)
            ("ciencia todo dia", "engineering", "perennial"),
            ("technology connections", "engineering", "perennial"),
            ("  TECHNOLOGY CONNECTIONS  ", "engineering", "perennial"),
            # 6. Architecture (Perennial)
            ("ugreen consultoria e educacao", "architecture", "perennial"),
            ("planarq campos", "architecture", "perennial"),
            ("  PLANARQ CAMPOS  ", "architecture", "perennial"),
            # 7. History (Perennial)
            ("the present past", "history", "perennial"),
            ("marcelo andrade", "history", "perennial"),
            ("  THE PRESENT PAST  ", "history", "perennial"),
            # 8. Philosophy (Perennial)
            ("clóvis de barros", "philosophy", "perennial"),
            ("jefferson fisher", "philosophy", "perennial"),
            ("  JEFFERSON FISHER  ", "philosophy", "perennial"),
            # 9. Health (Perennial)
            ("sleepwise", "health", "perennial"),
            ("arata academy", "health", "perennial"),
            ("  SLEEPWISE  ", "health", "perennial"),
            # 10. Entertainment (Volatile)
            ("canal 90", "entertainment", "volatile"),
            ("canal peewee", "entertainment", "volatile"),
            ("  CANAL 90  ", "entertainment", "volatile"),
            # Fallback (Uncategorized Volatile)
            ("unknown random channel 987654", "uncategorized", "volatile"),
            ("", "uncategorized", "volatile"),
            ("   ", "uncategorized", "volatile"),
        ],
    )
    def test_classify_channel_branches(
        self,
        channel_name: str,
        expected_domain: str,
        expected_volatility: str,
    ) -> None:
        adapter: ChannelTaxonomyPort = JsonTaxonomyCatalogAdapter()
        domain, volatility = adapter.classify(channel_name)
        assert domain == expected_domain
        assert volatility == expected_volatility

    def test_default_constants(self) -> None:
        assert DEFAULT_CHANNEL_DOMAIN == "uncategorized"
        assert DEFAULT_CHANNEL_CATEGORY == "volatile"

    def test_classify_channel_with_channel_name_vo(self) -> None:
        adapter = JsonTaxonomyCatalogAdapter()
        domain, volatility = adapter.classify(ChannelName("Fabio Akita"))
        assert domain == "tech_ai"
        assert volatility == "perennial"

    def test_json_adapter_custom_path_and_invalid_schema(self, tmp_path: Path) -> None:
        custom_file = tmp_path / "custom_taxonomy.json"
        custom_file.write_text(
            '{"custom_domain": {"volatility": "perennial", "channels": ["MyChannel"]}}',
            encoding="utf-8",
        )
        custom_adapter = JsonTaxonomyCatalogAdapter(taxonomy_path=custom_file)
        assert custom_adapter.classify("mychannel") == ("custom_domain", "perennial")

        bad_file = tmp_path / "bad_taxonomy.json"
        bad_file.write_text("{not valid json", encoding="utf-8")
        with pytest.raises(TaxonomyCatalogError):
            JsonTaxonomyCatalogAdapter(taxonomy_path=bad_file)

    def test_extract_channel_candidates_url_with_at_sign(self) -> None:
        candidates = _extract_channel_candidates("https://www.youtube.com/@ancapsu")
        assert "https://www.youtube.com/@ancapsu" in candidates
        assert "@ancapsu" in candidates
        assert "ancapsu" in candidates

        # With trailing path and query parameter
        c2 = _extract_channel_candidates("https://www.youtube.com/@ancapsu/videos?sub=1")
        assert c2 == [
            "https://www.youtube.com/@ancapsu/videos?sub=1",
            "@ancapsu",
            "ancapsu",
        ]

        # Query parameter immediately following handle without intervening slash
        c_query_direct = _extract_channel_candidates(
            "https://www.youtube.com/@ancapsu?sub_confirmation=1"
        )
        assert c_query_direct == [
            "https://www.youtube.com/@ancapsu?sub_confirmation=1",
            "@ancapsu",
            "ancapsu",
        ]

        # Multiple /@ segments: must extract first occurrence
        c_multi_at = _extract_channel_candidates("https://example.com/@ancapsu/@secondary")
        assert c_multi_at == [
            "https://example.com/@ancapsu/@secondary",
            "@ancapsu",
            "ancapsu",
        ]

        # Multiple slashes and multiple query parameters after /@
        c_deep = _extract_channel_candidates(
            "https://www.youtube.com/@ancapsu/videos/featured?sub=1?extra=2"
        )
        assert c_deep == [
            "https://www.youtube.com/@ancapsu/videos/featured?sub=1?extra=2",
            "@ancapsu",
            "ancapsu",
        ]

        # Empty slug after /@
        c3 = _extract_channel_candidates("https://www.youtube.com/@")
        assert c3 == ["https://www.youtube.com/@"]

    def test_extract_channel_candidates_handle_starting_with_at(self) -> None:
        c1 = _extract_channel_candidates("@ancapsu")
        assert c1 == ["@ancapsu", "ancapsu"]

        # Just @ with nothing after
        c2 = _extract_channel_candidates("@")
        assert c2 == ["@"]

    def test_extract_channel_candidates_url_with_regular_slashes(self) -> None:
        # Standard channel path with query parameters and trailing slash
        c1 = _extract_channel_candidates("https://www.youtube.com/c/ancapsu/?param=value?extra=1")
        assert c1 == [
            "https://www.youtube.com/c/ancapsu/?param=value?extra=1",
            "ancapsu",
        ]

        # Path where last component starts with @
        c2 = _extract_channel_candidates("https://www.youtube.com/c/@ancapsu")
        assert c2 == [
            "https://www.youtube.com/c/@ancapsu",
            "@ancapsu",
            "ancapsu",
        ]

        # Slashes only
        c3 = _extract_channel_candidates("///")
        assert c3 == ["///"]

    def test_classify_channel_with_urls_and_handles(self) -> None:
        adapter = JsonTaxonomyCatalogAdapter()
        # Classify via URL with /@
        d1, v1 = adapter.classify("https://www.youtube.com/@ancapsu/about")
        assert d1 == "politics_br"
        assert v1 == "volatile"

        # Classify via handle @
        d2, v2 = adapter.classify("@ancapsu")
        assert d2 == "politics_br"
        assert v2 == "volatile"

        # Classify via standard URL /
        d3, v3 = adapter.classify("https://youtube.com/c/ancapsu")
        assert d3 == "politics_br"
        assert v3 == "volatile"
