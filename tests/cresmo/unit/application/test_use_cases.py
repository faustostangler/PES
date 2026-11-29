"""Unit tests for Cresmo Application Use Cases.

Derived from SPEC-001 Section 4 (Acceptance Criteria Scenarios).
Pure, hermetic tests using Mock Ports (0 external I/O) with strict port verification.
"""

from __future__ import annotations

import json
from unittest.mock import MagicMock

import pytest

from cresmo.application.ports import (
    PromptProviderPort,
)
from cresmo.application.use_cases.discover_atomic_inventory import DiscoverAtomicInventoryUseCase
from cresmo.application.use_cases.ingest_raw_transcript import IngestRawTranscriptUseCase
from cresmo.application.use_cases.reconcile_mocs import ReconcileMOCsUseCase
from cresmo.application.use_cases.synthesize_atomic_batch import SynthesizeAtomicBatchUseCase
from cresmo.domain.entities import (
    AtomicNote,
    StageTranscript,
)
from cresmo.domain.exceptions import DomainValidationError
from cresmo.domain.services.entity_matching import normalize_entity_title_for_matching
from cresmo.domain.value_objects import (
    AtomicEntityInventory,
    CausalMatrix,
    Channel,
    ChannelId,
    Content,
    ContentId,
    CrossContextRelations,
    MediaProvenance,
    NoteTitle,
    NoteType,
)
from tests.doubles.mock_adapters import (
    InMemoryVaultAdapter,
    MockLlmSynthesisAdapter,
    MockMediaIngestionPort,
)


class TestNormHonorific:
    """Tests for honorific prefix stripping and title normalization."""

    @pytest.mark.parametrize(
        ("raw_title", "expected"),
        [
            ("Dom Pedro II", "pedroii"),
            ("dom pedro ii", "pedroii"),
            ("Dona Leopoldina", "leopoldina"),
            ("dona leopoldina", "leopoldina"),
            ("D. Pedro I", "pedroi"),
            ("d. manuel", "manuel"),
            ("d joão", "joão"),
            ("Vilfredo Pareto", "vilfredopareto"),
            ("Oligarquia - de. Ferro, (conceito)", "oligarquia deferroconceito".replace(" ", "")),
            ("   ", ""),
        ],
    )
    def test_norm_honorific_permutations(self, raw_title: str, expected: str) -> None:
        assert normalize_entity_title_for_matching(raw_title) == expected


class TestIngestRawTranscript:
    """SPEC-001 Scenario 1.1: Raw Transcript Ingestion."""

    def test_ingest_single_video_success(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        canned = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(id=cid, title="Example Channel", text="Raw spoken audio transcript."),
        )
        ingestion_port = MockMediaIngestionPort(canned_transcript=canned)
        vault_port = InMemoryVaultAdapter()

        use_case = IngestRawTranscriptUseCase(ingestion_port, vault_port)
        result = use_case.execute("https://youtube.com/watch?v=dQw4w9WgXcQ")

        assert result is not None
        assert result.content.id == cid
        assert vault_port.get_stage_transcript("raw", cid) == canned
        assert ingestion_port.ingest_single_calls == ["https://youtube.com/watch?v=dQw4w9WgXcQ"]

    def test_ingest_single_video_none_returns_none(self) -> None:
        ingestion_port = MockMediaIngestionPort(canned_transcript=None)
        vault_port = InMemoryVaultAdapter()

        use_case = IngestRawTranscriptUseCase(ingestion_port, vault_port)
        result = use_case.execute("https://youtube.com/watch?v=missing123")

        assert result is None
        assert len(vault_port.raw_transcripts) == 0


class TestDiscoverAtomicInventory:
    """SPEC-001 Scenario 4.1: Holistic Inventory Discovery."""

    def test_discover_inventory_success(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body describing Vilfredo Pareto and Gaetano Mosca.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        llm_json = json.dumps(
            [
                {"title": "Vilfredo Pareto", "type": "entity"},
                {"title": "Oligarquia de Ferro", "type": "concept"},
            ]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[llm_json])

        use_case = DiscoverAtomicInventoryUseCase(llm_synthesis_port)
        inventory = use_case.execute(compendium)

        assert len(inventory.items) == 2
        titles = [t.value for t, _ in inventory.items]
        assert "Vilfredo Pareto" in titles
        assert "Oligarquia de Ferro" in titles

        # Verify strict behavioral port verification
        assert len(llm_synthesis_port.call_history) == 1
        call = llm_synthesis_port.call_history[0]
        assert call["temperature"] == 0.0
        assert call["session_id"] == "Example Channel:dQw4w9WgXcQ"
        assert call["user_id"] == "anonymous"
        user_prompt = call["prompt"].messages[-1].content
        assert "Teoria das Elites" in user_prompt
        assert "Example Channel" in user_prompt
        assert "Continuous body describing Vilfredo Pareto" in user_prompt

    def test_discover_inventory_uses_channel_id_when_available(self) -> None:
        """When ChannelId is available on the compendium, session_id and user_id use the ID."""
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel", id=ChannelId("UC_TestChannelId")),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body describing Vilfredo Pareto and Gaetano Mosca.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        llm_json = json.dumps([{"title": "Vilfredo Pareto", "type": "entity"}])
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[llm_json])

        use_case = DiscoverAtomicInventoryUseCase(llm_synthesis_port)
        use_case.execute(compendium)

        call = llm_synthesis_port.call_history[0]
        assert call["session_id"] == "UC_TestChannelId:dQw4w9WgXcQ"
        assert call["user_id"] == "anonymous"

    def test_discover_inventory_deduplicates_case_insensitively(self) -> None:
        cid = ContentId("dQw4w9XcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9XcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Body content.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        llm_json = json.dumps(
            [
                {"title": "Vilfredo Pareto", "type": "entity"},
                {"title": "vilfredo pareto", "type": "concept"},
                {"title": "VILFREDO PARETO", "type": "entity"},
            ]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[llm_json])

        use_case = DiscoverAtomicInventoryUseCase(llm_synthesis_port)
        inventory = use_case.execute(compendium)

        assert len(inventory.items) == 1
        assert inventory.items[0][0].value == "Vilfredo Pareto"

    def test_discover_inventory_skips_malformed_entries_and_defaults_type(self) -> None:
        cid = ContentId("dQw4w9XcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9XcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Body content.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        llm_json = json.dumps(
            [
                "string_entry_not_dict",
                123,
                {"missing_title": True},
                {"title": ""},
                {"title": 12345},
                {"title": "Unrecognized Typology", "type": "unknown_fantasy_type"},
            ]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[llm_json])

        use_case = DiscoverAtomicInventoryUseCase(llm_synthesis_port)
        inventory = use_case.execute(compendium)

        assert len(inventory.items) == 1
        title, note_type = inventory.items[0]
        assert title.value == "Unrecognized Typology"
        assert note_type == NoteType.CONCEPT

    def test_discover_inventory_non_list_json_raises_domain_validation_error(self) -> None:
        cid = ContentId("dQw4w9XcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9XcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Body content.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        llm_json = json.dumps({"not": "a list", "title": "Vilfredo Pareto"})
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[llm_json])

        use_case = DiscoverAtomicInventoryUseCase(llm_synthesis_port)
        with pytest.raises(
            DomainValidationError,
            match=r"Expected JSON array of entities for 'Teoria das Elites', got: dict",
        ):
            use_case.execute(compendium)


class TestSynthesizeAtomicBatch:
    """SPEC-001 Scenario 5.1: Batched Atomic Synthesis."""

    def test_synthesize_batch_success(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body describing elites.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        inv = AtomicEntityInventory(items=((NoteTitle("Vilfredo Pareto"), NoteType.ENTITY),))

        batch_json = json.dumps(
            [
                {
                    "title": "Vilfredo Pareto",
                    "type": "entity",
                    "definition": "Sociólogo e economista italiano formulador do conceito de circulação das elites.",
                    "direct_relations": ["Teoria das Elites"],
                    "causal_matrix": {
                        "cause": "Heterogeneidade social",
                        "effect": "Substituição cíclica de lideranças",
                        "epistemic_attribution": "Tratado Geral de Sociologia",
                    },
                    "cross_context": {
                        "precursors": "Maquiavel",
                        "lateral_events": "Revolução Marginalista",
                        "aftermath": "Fascismo italiano",
                    },
                    "aliases": ["Pareto", "V. Pareto"],
                    "content_tags": ["sociologia", "elites"],
                    "domain": "Ciência Política",
                    "cluster": "Teoria das Elites",
                    "source": "Teoria das Elites",
                }
            ]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[batch_json])
        vault_port = InMemoryVaultAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port, batch_size=5)
        notes = use_case.execute(inv, compendium)

        assert len(notes) == 1
        note = notes[0]
        assert note.title.value == "Vilfredo Pareto"
        assert note.note_type == NoteType.ENTITY
        assert note.domain == "Ciência Política"
        assert note.cluster == "Teoria das Elites"
        assert note.source == "Teoria das Elites"
        assert note.aliases == ("Pareto", "V. Pareto")
        assert note.content_tags == ("sociologia", "elites")
        assert note.direct_relations == (NoteTitle("Teoria das Elites"),)
        assert note.causal_matrix == CausalMatrix(
            cause="Heterogeneidade social",
            effect="Substituição cíclica de lideranças",
            epistemic_attribution="Tratado Geral de Sociologia",
        )
        assert note.cross_context == CrossContextRelations(
            precursors="Maquiavel",
            lateral_events="Revolução Marginalista",
            aftermath="Fascismo italiano",
        )
        assert vault_port.atomic_notes["vilfredo pareto"] == note

        # Verify strict port interactions
        assert len(llm_synthesis_port.call_history) == 1
        call = llm_synthesis_port.call_history[0]
        assert call["session_id"] == "Example Channel:dQw4w9WgXcQ"
        assert call["user_id"] == "anonymous"
        user_prompt = call["prompt"].messages[-1].content
        assert "Teoria das Elites" in user_prompt
        assert "Example Channel" in user_prompt
        assert "Continuous body describing elites." in user_prompt
        assert "Vilfredo Pareto" in user_prompt

    def test_synthesize_batch_uses_channel_id_when_available(self) -> None:
        """When ChannelId is available on the compendium, session_id and user_id use the ID."""
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel", id=ChannelId("UC_TestChannelId")),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body describing elites.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        inv = AtomicEntityInventory(items=((NoteTitle("Vilfredo Pareto"), NoteType.ENTITY),))
        batch_json = json.dumps(
            [
                {
                    "title": "Vilfredo Pareto",
                    "type": "entity",
                    "definition": "Economista e sociólogo italiano conhecido pela teoria das elites.",
                    "conceptual_typology": {
                        "theoretical_lineage": "Sociologia Clássica",
                        "lateral_events": "Revolução Marginalista",
                        "aftermath": "Fascismo italiano",
                    },
                    "aliases": ["Pareto"],
                    "content_tags": ["sociologia"],
                    "domain": "Ciência Política",
                    "cluster": "Teoria das Elites",
                    "source": "Teoria das Elites",
                }
            ]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[batch_json])
        vault_port = InMemoryVaultAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port, batch_size=5)
        use_case.execute(inv, compendium)

        assert len(llm_synthesis_port.call_history) == 1
        call = llm_synthesis_port.call_history[0]
        assert call["session_id"] == "UC_TestChannelId:dQw4w9WgXcQ"
        assert call["user_id"] == "anonymous"

    def test_synthesize_batch_non_list_json_raises_domain_validation_error(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body describing elites.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        inv = AtomicEntityInventory(items=((NoteTitle("Vilfredo Pareto"), NoteType.ENTITY),))
        llm_json = json.dumps({"title": "Vilfredo Pareto", "type": "entity"})
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[llm_json])
        vault_port = InMemoryVaultAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port, batch_size=5)
        with pytest.raises(
            DomainValidationError,
            match=r"Batch synthesis expected JSON array, got: dict",
        ):
            use_case.execute(inv, compendium)

    def test_synthesize_batch_short_definition_raises_domain_validation_error(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body describing elites.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        inv = AtomicEntityInventory(items=((NoteTitle("Vilfredo Pareto"), NoteType.ENTITY),))
        llm_json = json.dumps(
            [{"title": "Vilfredo Pareto", "type": "entity", "definition": "Short"}]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[llm_json])
        vault_port = InMemoryVaultAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port, batch_size=5)
        with pytest.raises(
            DomainValidationError,
            match=r"must contain at least 20 characters",
        ):
            use_case.execute(inv, compendium)

    def test_synthesize_batch_existing_note_exact_match_skips_llm(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body describing elites.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        existing = AtomicNote(
            title=NoteTitle("Vilfredo Pareto"),
            note_type=NoteType.ENTITY,
            definition="Existing definition.",
        )
        vault_port = InMemoryVaultAdapter()
        vault_port.save_atomic_note(existing)

        inv = AtomicEntityInventory(items=((NoteTitle("vilfredo pareto"), NoteType.ENTITY),))
        llm_synthesis_port = MockLlmSynthesisAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port, batch_size=5)
        notes = use_case.execute(inv, compendium)

        assert len(notes) == 1
        assert notes[0] == existing
        assert len(llm_synthesis_port.call_history) == 0

    def test_synthesize_batch_existing_note_alias_match_skips_llm(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body describing elites.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        existing = AtomicNote(
            title=NoteTitle("Vilfredo Pareto"),
            note_type=NoteType.ENTITY,
            definition="Existing definition.",
            aliases=("Pareto",),
        )
        vault_port = InMemoryVaultAdapter()
        vault_port.save_atomic_note(existing)

        inv = AtomicEntityInventory(items=((NoteTitle("pareto"), NoteType.ENTITY),))
        llm_synthesis_port = MockLlmSynthesisAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port, batch_size=5)
        notes = use_case.execute(inv, compendium)

        assert len(notes) == 1
        assert notes[0] == existing
        assert len(llm_synthesis_port.call_history) == 0

    def test_synthesize_batch_existing_note_honorific_match_skips_llm(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="História do Brasil",
                text="Continuous body.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        existing = AtomicNote(
            title=NoteTitle("Dom Pedro II"),
            note_type=NoteType.ENTITY,
            definition="Imperador do Brasil.",
        )
        vault_port = InMemoryVaultAdapter()
        vault_port.save_atomic_note(existing)

        # Inventory requests "Pedro II" without honorific prefix
        inv = AtomicEntityInventory(items=((NoteTitle("Pedro II"), NoteType.ENTITY),))
        llm_synthesis_port = MockLlmSynthesisAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port, batch_size=5)
        notes = use_case.execute(inv, compendium)

        assert len(notes) == 1
        assert notes[0] == existing
        assert len(llm_synthesis_port.call_history) == 0

    def test_synthesize_batch_partitions_chunks_by_batch_size(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        inv = AtomicEntityInventory(
            items=(
                (NoteTitle("Item 1"), NoteType.CONCEPT),
                (NoteTitle("Item 2"), NoteType.CONCEPT),
                (NoteTitle("Item 3"), NoteType.CONCEPT),
                (NoteTitle("Item 4"), NoteType.CONCEPT),
                (NoteTitle("Item 5"), NoteType.CONCEPT),
            )
        )
        chunk1_json = json.dumps(
            [
                {
                    "title": "Item 1",
                    "type": "concept",
                    "definition": "Definition text for item 1 with analysis.",
                },
                {
                    "title": "Item 2",
                    "type": "concept",
                    "definition": "Definition text for item 2 with analysis.",
                },
            ]
        )
        chunk2_json = json.dumps(
            [
                {
                    "title": "Item 3",
                    "type": "concept",
                    "definition": "Definition text for item 3 with analysis.",
                },
                {
                    "title": "Item 4",
                    "type": "concept",
                    "definition": "Definition text for item 4 with analysis.",
                },
            ]
        )
        chunk3_json = json.dumps(
            [
                {
                    "title": "Item 5",
                    "type": "concept",
                    "definition": "Definition text for item 5 with analysis.",
                },
            ]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(
            responses=[chunk1_json, chunk2_json, chunk3_json]
        )
        vault_port = InMemoryVaultAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port, batch_size=2)
        notes = use_case.execute(inv, compendium)

        assert len(notes) == 5
        assert len(llm_synthesis_port.call_history) == 3

    def test_synthesize_batch_skips_malformed_entries_and_defaults_type(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Continuous body.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        inv = AtomicEntityInventory(items=((NoteTitle("Vilfredo Pareto"), NoteType.ENTITY),))
        batch_json = json.dumps(
            [
                "non_dict_entry",
                {"missing_title": True},
                {"title": ""},
                {"title": 999},
                {
                    "title": "Vilfredo Pareto",
                    "type": "invalid_type_defaults_to_concept",
                    "definition": "Valid definition with sufficient length.",
                },
            ]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[batch_json])
        vault_port = InMemoryVaultAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port, batch_size=5)
        notes = use_case.execute(inv, compendium)

        assert len(notes) == 1
        assert notes[0].title.value == "Vilfredo Pareto"
        assert notes[0].note_type == NoteType.CONCEPT


class TestReconcileMOCs:
    """SPEC-001 Scenario 6.1: MOC Reconciliation."""

    def test_reconcile_mocs_success(self) -> None:
        vault_port = InMemoryVaultAdapter()
        note = AtomicNote(
            title=NoteTitle("Vilfredo Pareto"),
            note_type=NoteType.ENTITY,
            definition="Sociólogo italiano formulador do conceito de circulação das elites políticas e econômicas.",
            domain="Ciência Política",
        )
        vault_port.save_atomic_note(note)

        moc_json = json.dumps(
            [
                {
                    "title": "MOC Teoria Politica",
                    "theme": "Ciência Política",
                    "overview": "Mapeamento das teorias de liderança.",
                    "associated_notes": ["Vilfredo Pareto"],
                }
            ]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[moc_json])

        use_case = ReconcileMOCsUseCase(llm_synthesis_port, vault_port)
        mocs = use_case.execute()

        assert len(mocs) == 1
        moc = mocs[0]
        assert moc.title.value == "MOC Teoria Politica"
        assert moc.theme == "Ciência Política"
        assert moc.overview == "Mapeamento das teorias de liderança."
        assert NoteTitle("Vilfredo Pareto") in moc.associated_notes
        assert vault_port.mocs.get("moc teoria politica") == moc

        # Verify strict port interactions
        assert len(llm_synthesis_port.call_history) == 1
        call = llm_synthesis_port.call_history[0]
        user_prompt = call["prompt"].messages[-1].content
        assert '"title": "Vilfredo Pareto"' in user_prompt
        assert '"type": "entity"' in user_prompt
        assert '"domain": "Ciência Política"' in user_prompt

    def test_reconcile_mocs_init_options(self) -> None:
        llm = MockLlmSynthesisAdapter()
        vault = InMemoryVaultAdapter()
        uc_def = ReconcileMOCsUseCase(llm, vault)

        assert isinstance(uc_def.prompt_provider, PromptProviderPort)

        custom_pp = MagicMock()
        uc_cust = ReconcileMOCsUseCase(llm, vault, prompt_provider=custom_pp)
        assert uc_cust.prompt_provider is custom_pp

    def test_reconcile_mocs_skips_malformed_entries_and_deduplicates_notes(self) -> None:
        vault_port = InMemoryVaultAdapter()
        note = AtomicNote(
            title=NoteTitle("Vilfredo Pareto"),
            note_type=NoteType.ENTITY,
            definition="Sociólogo italiano formulador do conceito de circulação das elites.",
        )
        vault_port.save_atomic_note(note)

        moc_json = json.dumps(
            [
                "non_dict",
                {"missing_title": True},
                {"title": ""},
                {"title": "MOC Empty Notes", "associated_notes": []},
                {
                    "title": "MOC Valid",
                    "theme": "  Sociologia  ",
                    "overview": "  Overview text.  ",
                    "associated_notes": [
                        "Vilfredo Pareto",
                        "vilfredo pareto",  # Duplicate
                        "",  # Empty string
                        123,  # Non-string
                    ],
                },
            ]
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=[moc_json])

        use_case = ReconcileMOCsUseCase(llm_synthesis_port, vault_port)
        mocs = use_case.execute()

        assert len(mocs) == 1
        moc = mocs[0]
        assert moc.title.value == "MOC Valid"
        assert moc.theme == "Sociologia"
        assert moc.overview == "Overview text."
        assert len(moc.associated_notes) == 1
        assert moc.associated_notes[0].value == "Vilfredo Pareto"


class TestUseCasesEdgeCases:
    """Boundary conditions and exception branch coverage."""

    def test_discover_inventory_non_list_raises_error(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Body content.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=['{"not_a_list": true}'])
        use_case = DiscoverAtomicInventoryUseCase(llm_synthesis_port)

        with pytest.raises(DomainValidationError, match="Expected JSON array"):
            use_case.execute(compendium)

    def test_discover_inventory_empty_items_raises_error(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Body content.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=["[]"])
        use_case = DiscoverAtomicInventoryUseCase(llm_synthesis_port)

        with pytest.raises(DomainValidationError, match="No valid entities discovered"):
            use_case.execute(compendium)

    def test_synthesize_batch_non_list_raises_error(self) -> None:
        cid = ContentId("dQw4w9WgXcQ")
        compendium = StageTranscript(
            channel=Channel(name="Example Channel"),
            provenance=MediaProvenance.create(url="https://youtube.com/watch?v=dQw4w9WgXcQ"),
            content=Content(
                id=cid,
                title="Teoria das Elites",
                text="Body content.\n\n### Extra Info\n\nComplementary info.",
            ),
        )
        inv = AtomicEntityInventory(items=((NoteTitle("Vilfredo Pareto"), NoteType.ENTITY),))
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=['{"not_a_list": true}'])
        vault_port = InMemoryVaultAdapter()

        use_case = SynthesizeAtomicBatchUseCase(llm_synthesis_port, vault_port)
        with pytest.raises(DomainValidationError, match="Batch synthesis expected JSON array"):
            use_case.execute(inv, compendium)

    def test_reconcile_mocs_non_list_raises_error(self) -> None:
        vault_port = InMemoryVaultAdapter()
        note = AtomicNote(
            title=NoteTitle("Vilfredo Pareto"),
            note_type=NoteType.ENTITY,
            definition="Sociólogo italiano formulador do conceito de circulação das elites.",
        )
        vault_port.save_atomic_note(note)
        llm_synthesis_port = MockLlmSynthesisAdapter(responses=['{"error": "not a list"}'])

        use_case = ReconcileMOCsUseCase(llm_synthesis_port, vault_port)
        with pytest.raises(DomainValidationError, match="MOC reconciliation expected JSON array"):
            use_case.execute()
