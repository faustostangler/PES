"""Unit tests for relocated JsonTaxonomyCatalogAdapter (ADR-071).

Conforms to:
    - ADR-062: Structural Consolidation & ChannelTaxonomyPort
    - ADR-071: Langfuse-Mirrored Prompt Resources, Context Normalization Parity & Taxonomy Relocation
"""

from __future__ import annotations

from pathlib import Path

import pytest

from cresmo.domain.taxonomy import DEFAULT_CHANNEL_CLASSIFICATION
from cresmo.domain.value_objects import PromptSetId
from cresmo.infrastructure.adapters.taxonomy.json_taxonomy_adapter import (
    JsonTaxonomyCatalogAdapter,
    TaxonomyCatalogError,
)


class TestJsonTaxonomyCatalogAdapter:
    """Hermetic unit tests for JSON-backed channel classification."""

    def test_known_politics_br_channel(self) -> None:
        category, volatility = JsonTaxonomyCatalogAdapter().classify("ancapsu")
        assert category == "politics_br"
        assert volatility == "volatile"

    def test_known_tech_ai_channel(self) -> None:
        category, volatility = JsonTaxonomyCatalogAdapter().classify("Fabio Akita")
        assert category == "tech_ai"
        assert volatility == "perennial"

    def test_known_finance_channel(self) -> None:
        category, volatility = JsonTaxonomyCatalogAdapter().classify("Fernando Ulrich")
        assert category == "finance"
        assert volatility == "perennial"

    def test_unknown_channel_fallback(self) -> None:
        category, volatility = JsonTaxonomyCatalogAdapter().classify(
            "Some Unknown Channel Name 12345"
        )
        assert category == "uncategorized"
        assert volatility == "volatile"

    def test_resolve_implicit_and_explicit_prompt_set(self, tmp_path: Path) -> None:
        taxonomy_file = tmp_path / "taxonomy.json"
        taxonomy_file.write_text(
            """
            {
              "politics_br": {
                "volatility": "volatile",
                "prompt_set": "current_affairs",
                "channels": ["ancapsu"]
              },
              "tech_ai": {
                "volatility": "perennial",
                "channels": ["fabio akita"]
              }
            }
            """,
            encoding="utf-8",
        )
        adapter = JsonTaxonomyCatalogAdapter(taxonomy_path=taxonomy_file)

        explicit_res = adapter.resolve("ancapsu")
        assert explicit_res.domain == "politics_br"
        assert explicit_res.prompt_set == PromptSetId("current_affairs")
        assert explicit_res.has_explicit_prompt_set is True

        implicit_res = adapter.resolve("fabio akita")
        assert implicit_res.domain == "tech_ai"
        assert implicit_res.prompt_set == PromptSetId("tech_ai")
        assert implicit_res.has_explicit_prompt_set is False

        assert adapter.resolve("unknown") == DEFAULT_CHANNEL_CLASSIFICATION
        assert len(adapter.iter_entries()) == 2

    def test_invalid_prompt_set_slug_in_taxonomy_raises_catalog_error(self, tmp_path: Path) -> None:
        taxonomy_file = tmp_path / "bad_prompt_set_taxonomy.json"
        taxonomy_file.write_text(
            '{"tech_ai": {"volatility": "perennial", "prompt_set": "../bad", "channels": []}}',
            encoding="utf-8",
        )
        with pytest.raises(TaxonomyCatalogError, match="prompt_set"):
            JsonTaxonomyCatalogAdapter(taxonomy_path=taxonomy_file)
