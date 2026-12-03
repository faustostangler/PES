"""Unit tests for Unified Prompt Catalog SSOT in JSON with Sparse Overlays (ADR-052, ADR-085).

Verifies that prompts.json is the sole SSOT for prompt templates, descriptions,
skills, and sparse taxonomy overlays, maintaining strict bijective validation with PromptKey
and symmetric Langfuse v4 virtual folders.
"""

from __future__ import annotations

import json
import locale
from pathlib import Path

import pytest
from pydantic import ValidationError

from cresmo.domain.value_objects import DEFAULT_PROMPT_SET_ID, PromptKey, PromptSetId
from cresmo.infrastructure.adapters.prompts.catalog import (
    PromptCatalog,
    PromptCatalogError,
    PromptSpec,
    load_prompt_catalog,
)


def _write_default_bundle(
    root: Path,
    *,
    extra_sets: dict[str, dict[str, dict[str, object]]] | None = None,
) -> tuple[Path, dict[str, dict[str, object]]]:
    """Materialize a valid default prompt bundle under `root` for isolated catalog tests."""
    bundled = load_prompt_catalog()
    prompts_dir = root / "prompts" / "default"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    default_manifest: dict[str, dict[str, object]] = {}
    for key, spec in bundled.items():
        key_dir = prompts_dir / key.value
        key_dir.mkdir(parents=True, exist_ok=True)
        (key_dir / "system.md").write_text(spec.system_prompt, encoding="utf-8")
        (key_dir / "user.md").write_text(spec.user_prompt, encoding="utf-8")
        entry: dict[str, object] = {
            "description": spec.description,
            "type": "chat",
            "skills": list(spec.skills),
        }
        if spec.langfuse_slug is not None:
            entry["langfuse_slug"] = spec.langfuse_slug
        default_manifest[key.value] = entry

    sets_payload: dict[str, dict[str, dict[str, object]]] = {"default": default_manifest}
    if extra_sets:
        sets_payload.update(extra_sets)

    manifest_file = root / "prompts.json"
    manifest_file.write_text(
        json.dumps({"sets": sets_payload}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return manifest_file, default_manifest


class TestPromptCatalog:
    """Test suite verifying PromptCatalog integrity, sparse overlays, and fail-fast guarantees."""

    def test_load_bundled_catalog_matches_all_prompt_keys(self) -> None:
        """Verify that the bundled prompts.json contains all canonical PromptKey members with 1:1 bijection."""
        catalog = load_prompt_catalog()
        assert isinstance(catalog, PromptCatalog)
        assert len(catalog) == len(PromptKey)
        assert catalog.prompt_sets == (DEFAULT_PROMPT_SET_ID,)
        for key in PromptKey:
            assert key in catalog
            spec = catalog[key]
            assert isinstance(spec, PromptSpec)
            assert spec.key == key
            assert spec.prompt_set == DEFAULT_PROMPT_SET_ID
            assert len(spec.description.strip()) > 0
            assert len(spec.user_prompt.strip()) > 0
            assert spec.langfuse_name.startswith("default/cresmo-")

    def test_prompt_spec_langfuse_slug_override(self) -> None:
        """Verify that langfuse_slug override in prompts.json is prefixed with prompt_set virtual folder."""
        catalog = load_prompt_catalog()
        reconcile_spec = catalog[PromptKey.RECONCILE_MOCS]
        assert reconcile_spec.langfuse_slug == "cresmo-mocs-reconciliation"
        assert reconcile_spec.base_slug == "cresmo-mocs-reconciliation"
        assert reconcile_spec.langfuse_name == "default/cresmo-mocs-reconciliation"

    def test_prompt_spec_deterministic_langfuse_name(self) -> None:
        """Verify default deterministic naming with symmetric virtual folder."""
        catalog = load_prompt_catalog()
        fluid_spec = catalog[PromptKey.FLUID_PROSE]
        assert fluid_spec.langfuse_slug is None
        assert fluid_spec.base_slug == "cresmo-fluid-prose"
        assert fluid_spec.langfuse_name == "default/cresmo-fluid-prose"

    def test_load_catalog_missing_sets_or_missing_key_raises_error(self, tmp_path: Path) -> None:
        """Verify missing 'sets' root or missing canonical PromptKey in default raises PromptCatalogError."""
        missing_sets = tmp_path / "no_sets.json"
        missing_sets.write_text('{"fluid_prose": {}}', encoding="utf-8")
        with pytest.raises(PromptCatalogError, match="sets"):
            load_prompt_catalog(missing_sets)

        incomplete_data = {
            "sets": {
                "default": {
                    "fluid_prose": {
                        "description": "Fluid prose test",
                        "skills": [],
                    }
                }
            }
        }
        test_file = tmp_path / "prompts_incomplete.json"
        test_file.write_text(json.dumps(incomplete_data), encoding="utf-8")

        with pytest.raises(PromptCatalogError, match="Missing canonical PromptKey"):
            load_prompt_catalog(test_file)

    def test_load_catalog_extra_key_raises_error(self, tmp_path: Path) -> None:
        """Verify that an unrecognized key in default manifest raises PromptCatalogError."""
        manifest_file, default_manifest = _write_default_bundle(tmp_path)
        bad_default = dict(default_manifest)
        bad_default["unrecognized_extra_key"] = {
            "description": "Extra",
            "skills": [],
        }
        manifest_file.write_text(json.dumps({"sets": {"default": bad_default}}), encoding="utf-8")

        with pytest.raises(PromptCatalogError, match="Unrecognized prompt keys"):
            load_prompt_catalog(manifest_file)

    def test_prompt_spec_forbids_extra_fields(self) -> None:
        """Verify that PromptSpec rejects unknown extra attributes (e.g. legacy 'task')."""
        with pytest.raises(ValidationError):
            PromptSpec(
                key=PromptKey.FLUID_PROSE,
                description="Test desc",
                system_prompt="sys",
                user_prompt="usr",
                skills=[],
                task="legacy task should fail",  # type: ignore[call-arg]
            )

    def test_catalog_lookup_by_key_and_string(self) -> None:
        """Verify lookup by PromptKey enum, key string, and virtual-folder langfuse name."""
        catalog = load_prompt_catalog()
        spec_enum = catalog[PromptKey.GAP_FILLER]
        spec_str = catalog["gap_filler"]
        spec_lf = catalog["default/cresmo-mocs-reconciliation"]
        assert spec_enum == spec_str
        assert spec_lf.key == PromptKey.RECONCILE_MOCS

    def test_catalog_invalid_key_raises_key_error(self) -> None:
        """Verify that looking up a nonexistent key raises KeyError with exact diagnostic."""
        catalog = load_prompt_catalog()
        with pytest.raises(KeyError, match="Unknown prompt key: 'nonexistent'"):
            _ = catalog["nonexistent"]

    def test_manifest_rejects_inline_prompt_bodies_and_missing_or_orphan_markdown(
        self, tmp_path: Path
    ) -> None:
        """Verify ADR-071 / ADR-085 manifest bans inline prompt bodies, missing .md, and orphan dirs."""
        manifest_file, default_manifest = _write_default_bundle(tmp_path)

        # 1) Inline system_prompt rejected
        bad_inline = dict(default_manifest)
        bad_inline["fluid_prose"] = {
            **default_manifest["fluid_prose"],
            "system_prompt": "inline forbidden",
        }
        manifest_file.write_text(json.dumps({"sets": {"default": bad_inline}}), encoding="utf-8")
        with pytest.raises(PromptCatalogError, match="Schema validation failed"):
            load_prompt_catalog(manifest_file)

        # 2) Valid manifest + orphan set/key directory rejected
        manifest_file.write_text(
            json.dumps({"sets": {"default": default_manifest}}), encoding="utf-8"
        )
        (tmp_path / "prompts" / "orphan_set").mkdir()
        with pytest.raises(PromptCatalogError, match="Orphan"):
            load_prompt_catalog(manifest_file)
        (tmp_path / "prompts" / "orphan_set").rmdir()

        (tmp_path / "prompts" / "default" / "orphan_stage").mkdir()
        with pytest.raises(PromptCatalogError, match="Orphan"):
            load_prompt_catalog(manifest_file)
        (tmp_path / "prompts" / "default" / "orphan_stage").rmdir()

        # 3) Missing user.md in default rejected
        (tmp_path / "prompts" / "default" / "fluid_prose" / "user.md").unlink()
        with pytest.raises(
            PromptCatalogError,
            match=(
                r"^Missing required Markdown template 'default/fluid_prose/user\.md' "
                r"for prompt key 'fluid_prose'\.$"
            ),
        ):
            load_prompt_catalog(manifest_file)

    def test_load_catalog_rejects_skill_placeholder_mismatch(self, tmp_path: Path) -> None:
        """Verify ADR-076 fail-fast bijection between manifest skills and {{skill_block}}."""
        manifest_file, default_manifest = _write_default_bundle(tmp_path)

        # 1) Non-empty skills without placeholder -> error
        bad_skills = {
            **default_manifest,
            "judge_fluid_prose": {
                **default_manifest["judge_fluid_prose"],
                "skills": ["cresmo-fluid-prose"],
            },
        }
        manifest_file.write_text(json.dumps({"sets": {"default": bad_skills}}), encoding="utf-8")
        with pytest.raises(
            PromptCatalogError,
            match=(
                r"^Prompt 'judge_fluid_prose' declares skills \['cresmo-fluid-prose'\] "
                r"but neither '\{\{skill_block\}\}' nor skill-specific placeholders appear in templates\.$"
            ),
        ):
            load_prompt_catalog(manifest_file)

        # 2) {{skill_block}} present with empty skills -> error
        no_skills = {
            **default_manifest,
            "fluid_prose": {**default_manifest["fluid_prose"], "skills": []},
        }
        manifest_file.write_text(json.dumps({"sets": {"default": no_skills}}), encoding="utf-8")
        with pytest.raises(
            PromptCatalogError,
            match=(
                r"^Prompt 'fluid_prose' contains '\{\{skill_block\}\}' in templates "
                r"but declares empty skills list in prompts\.json\.$"
            ),
        ):
            load_prompt_catalog(manifest_file)

        # 3) {{skill_block}} only in user.md with empty skills -> error
        manifest_file.write_text(
            json.dumps({"sets": {"default": default_manifest}}), encoding="utf-8"
        )
        (tmp_path / "prompts" / "default" / "judge_fluid_prose" / "user.md").write_text(
            "User turn {{skill_block}}",
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=r"^Prompt 'judge_fluid_prose' contains '\{\{skill_block\}\}'",
        ):
            load_prompt_catalog(manifest_file)

    def test_sparse_overlay_inherits_omitted_turns_metadata_and_shares_default_identity(
        self, tmp_path: Path
    ) -> None:
        """Verify sparse overlay merges system-only / skills-only overrides and shares default specs."""
        manifest_file, _ = _write_default_bundle(
            tmp_path,
            extra_sets={
                "tech_ai": {
                    # Overrides ONLY system.md -> inherits user.md, description, skills from default
                    "gap_filler": {},
                    # Overrides ONLY description + clears skills on a prompt without {{skill_block}}
                    "judge_fluid_prose": {
                        "description": "Tech AI Judge Fluid Prose",
                        "skills": [],
                    },
                }
            },
        )
        overlay_gap_dir = tmp_path / "prompts" / "tech_ai" / "gap_filler"
        overlay_gap_dir.mkdir(parents=True, exist_ok=True)
        (overlay_gap_dir / "system.md").write_text(
            "Tech AI system {{description}}\n{{skill_block}}",
            encoding="utf-8",
        )

        catalog = load_prompt_catalog(manifest_file)
        tech_set = PromptSetId("tech_ai")
        assert catalog.has_prompt_set(tech_set) is True
        assert catalog.has_prompt_set("unknown_set") is False
        assert catalog.prompt_sets == (DEFAULT_PROMPT_SET_ID, tech_set)

        default_gap = catalog.resolve(PromptKey.GAP_FILLER, DEFAULT_PROMPT_SET_ID)
        tech_gap = catalog.resolve(PromptKey.GAP_FILLER, tech_set)
        assert tech_gap.prompt_set == tech_set
        assert tech_gap.langfuse_name == "tech_ai/cresmo-gap-filler"
        assert tech_gap.system_prompt == "Tech AI system {{description}}\n{{skill_block}}"
        # Inherited user_prompt, description, skills from default
        assert tech_gap.user_prompt == default_gap.user_prompt
        assert tech_gap.description == default_gap.description
        assert tech_gap.skills == default_gap.skills

        # Inherited untouched key shares exact PromptSpec object identity with default (Zero 404!)
        tech_fluid = catalog.resolve(PromptKey.FLUID_PROSE, tech_set)
        default_fluid = catalog.resolve(PromptKey.FLUID_PROSE, DEFAULT_PROMPT_SET_ID)
        assert tech_fluid is default_fluid
        assert tech_fluid.langfuse_name == "default/cresmo-fluid-prose"

        # Unknown set falls back cleanly to default
        assert catalog.resolve(PromptKey.GAP_FILLER, "unknown_set") is default_gap

        # iter_seedable_specs yields 20 default + 2 overridden tech_ai specs only
        all_seedable = catalog.iter_seedable_specs()
        assert len(all_seedable) == len(PromptKey) + 2
        tech_seedable = catalog.iter_seedable_specs(tech_set)
        assert {s.key for s in tech_seedable} == {
            PromptKey.GAP_FILLER,
            PromptKey.JUDGE_FLUID_PROSE,
        }

    def test_sparse_overlay_rejects_noop_override_and_post_merge_skill_mismatch(
        self, tmp_path: Path
    ) -> None:
        """Overlay entries must override at least one turn or metadata field and respect skills post-merge."""
        manifest_file, default_manifest = _write_default_bundle(
            tmp_path,
            extra_sets={"tech_ai": {"fluid_prose": {}}},
        )
        with pytest.raises(PromptCatalogError, match="no-op"):
            load_prompt_catalog(manifest_file)

        # Clearing skills on fluid_prose while inheriting system.md containing {{skill_block}} fails post-merge
        manifest_file.write_text(
            json.dumps(
                {
                    "sets": {
                        "default": default_manifest,
                        "tech_ai": {"fluid_prose": {"skills": []}},
                    }
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(PromptCatalogError, match="declares empty skills list"):
            load_prompt_catalog(manifest_file)

    def test_load_catalog_root_and_set_schema_diagnostics(self, tmp_path: Path) -> None:
        """Verify strict root, JSON, sets, set-id, and default-set validation errors."""
        missing_file = tmp_path / "missing.json"
        with pytest.raises(PromptCatalogError, match=r"^Failed to read prompt catalog resource:"):
            load_prompt_catalog(missing_file)

        bad_json = tmp_path / "bad.json"
        bad_json.write_text("{invalid json", encoding="utf-8")
        with pytest.raises(PromptCatalogError, match=r"^Invalid JSON in prompt manifest:"):
            load_prompt_catalog(bad_json)

        non_dict_root = tmp_path / "list_root.json"
        non_dict_root.write_text("[]", encoding="utf-8")
        with pytest.raises(
            PromptCatalogError,
            match=r"^Prompt manifest root must be a JSON object\.$",
        ):
            load_prompt_catalog(non_dict_root)

        manifest_file, default_manifest = _write_default_bundle(tmp_path)

        extra_root = tmp_path / "extra_root.json"
        extra_root.write_text(
            json.dumps({"sets": {"default": default_manifest}, "extra": 1}),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=r"^Prompt manifest root must contain strictly the 'sets' object mapping prompt_set -> entries\.$",
        ):
            load_prompt_catalog(extra_root)

        bad_sets_variants: list[object] = [[], {}]
        for bad_sets in bad_sets_variants:
            manifest_file.write_text(json.dumps({"sets": bad_sets}), encoding="utf-8")
            with pytest.raises(
                PromptCatalogError,
                match=r"^Prompt manifest 'sets' must define a 'default' prompt set\.$",
            ):
                load_prompt_catalog(manifest_file)

        manifest_file.write_text(
            json.dumps({"sets": {"default": default_manifest, "../bad": {"fluid_prose": {}}}}),
            encoding="utf-8",
        )
        with pytest.raises(PromptCatalogError, match=r"^Invalid prompt set identifier '\.\./bad':"):
            load_prompt_catalog(manifest_file)

        manifest_file.write_text(
            json.dumps({"sets": {"default": default_manifest, "Tech_AI": {"fluid_prose": {}}}}),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=r"^Prompt set key 'Tech_AI' must be canonical lowercase slug 'tech_ai'\.$",
        ):
            load_prompt_catalog(manifest_file)

        manifest_file.write_text(json.dumps({"sets": {"default": []}}), encoding="utf-8")
        with pytest.raises(
            PromptCatalogError,
            match=r"^Manifest 'sets\.default' must be a JSON object\.$",
        ):
            load_prompt_catalog(manifest_file)

        bad_entry_default = {**default_manifest, "fluid_prose": "not-an-object"}
        manifest_file.write_text(
            json.dumps({"sets": {"default": bad_entry_default}}),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=r"^Manifest entry for 'default\.fluid_prose' must be a JSON object\.$",
        ):
            load_prompt_catalog(manifest_file)

    def test_default_directory_and_turn_file_validation(self, tmp_path: Path) -> None:
        """Verify missing dirs, missing system.md, unexpected turn files/dirs, and __pycache__ ignore."""
        manifest_file, _ = _write_default_bundle(tmp_path)

        # __pycache__ inside a prompt key directory must be ignored cleanly
        pycache_dir = tmp_path / "prompts" / "default" / "fluid_prose" / "__pycache__"
        pycache_dir.mkdir()
        assert isinstance(load_prompt_catalog(manifest_file), PromptCatalog)

        # Unexpected file inside key directory
        extra_file = tmp_path / "prompts" / "default" / "fluid_prose" / "notes.txt"
        extra_file.write_text("stray", encoding="utf-8")
        with pytest.raises(
            PromptCatalogError,
            match=r"^Unexpected entries in prompt directory 'default/fluid_prose': \['notes\.txt'\]$",
        ):
            load_prompt_catalog(manifest_file)
        extra_file.unlink()

        # Unexpected subdirectory inside key directory
        extra_subdir = tmp_path / "prompts" / "default" / "fluid_prose" / "nested"
        extra_subdir.mkdir()
        with pytest.raises(
            PromptCatalogError,
            match=r"^Unexpected entries in prompt directory 'default/fluid_prose': \['nested'\]$",
        ):
            load_prompt_catalog(manifest_file)
        extra_subdir.rmdir()

        # Missing system.md in default
        sys_file = tmp_path / "prompts" / "default" / "fluid_prose" / "system.md"
        sys_backup = sys_file.read_text(encoding="utf-8")
        sys_file.unlink()
        with pytest.raises(
            PromptCatalogError,
            match=(
                r"^Missing required Markdown template 'default/fluid_prose/system\.md' "
                r"for prompt key 'fluid_prose'\.$"
            ),
        ):
            load_prompt_catalog(manifest_file)
        sys_file.write_text(sys_backup, encoding="utf-8")

        # Missing prompts/default directory
        default_dir = tmp_path / "prompts" / "default"
        moved_default = tmp_path / "prompts_default_backup"
        default_dir.rename(moved_default)
        with pytest.raises(PromptCatalogError, match=r"^Prompt key directory not found:"):
            load_prompt_catalog(manifest_file)
        moved_default.rename(default_dir)

        # Missing prompts root directory
        prompts_dir = tmp_path / "prompts"
        moved_prompts = tmp_path / "prompts_backup"
        prompts_dir.rename(moved_prompts)
        with pytest.raises(PromptCatalogError, match=r"^Prompt set directory not found:"):
            load_prompt_catalog(manifest_file)

    def test_catalog_lookup_membership_and_seedable_contracts(self, tmp_path: Path) -> None:
        """Verify PromptCatalog constructor guard, __contains__, string/langfuse resolve, and seedable specs."""
        with pytest.raises(
            PromptCatalogError,
            match=r"^PromptCatalog requires 'default' prompt set\.$",
        ):
            PromptCatalog({})

        minimal_spec = PromptSpec(
            key=PromptKey.FLUID_PROSE,
            description="Minimal",
            system_prompt="sys",
            user_prompt="usr",
        )
        minimal_catalog = PromptCatalog(
            {DEFAULT_PROMPT_SET_ID: {PromptKey.FLUID_PROSE: minimal_spec}}
        )
        with pytest.raises(KeyError, match=r"Unknown prompt key: 'gap_filler'"):
            _ = minimal_catalog[PromptKey.GAP_FILLER]

        manifest_file, _ = _write_default_bundle(
            tmp_path,
            extra_sets={
                "tech_ai": {
                    "gap_filler": {"langfuse_slug": "custom-tech-gap"},
                    "reconcile_mocs": {"description": "Tech AI Reconcile"},
                }
            },
        )
        overlay_gap_dir = tmp_path / "prompts" / "tech_ai" / "gap_filler"
        overlay_gap_dir.mkdir(parents=True, exist_ok=True)
        (overlay_gap_dir / "user.md").write_text("Tech AI user turn", encoding="utf-8")

        catalog = load_prompt_catalog(manifest_file)
        tech_set = PromptSetId("tech_ai")

        assert catalog.has_prompt_set("tech_ai") is True
        assert catalog.has_prompt_set("../bad") is False

        assert "gap_filler" in catalog
        assert "nonexistent" not in catalog
        assert "default/cresmo-mocs-reconciliation" in catalog
        assert "tech_ai/custom-tech-gap" in catalog
        assert catalog.__contains__(123) is False

        tech_gap = catalog.resolve(PromptKey.GAP_FILLER, "tech_ai")
        assert tech_gap.prompt_set == tech_set
        assert tech_gap.user_prompt == "Tech AI user turn"
        assert tech_gap.langfuse_slug == "custom-tech-gap"
        assert tech_gap.langfuse_name == "tech_ai/custom-tech-gap"
        assert catalog["tech_ai/custom-tech-gap"] is tech_gap
        assert catalog.resolve("default/cresmo-gap-filler", tech_set) is tech_gap

        tech_reconcile = catalog.resolve(PromptKey.RECONCILE_MOCS, tech_set)
        assert tech_reconcile.langfuse_slug == "cresmo-mocs-reconciliation"
        assert tech_reconcile.langfuse_name == "tech_ai/cresmo-mocs-reconciliation"

        all_seedable = catalog.iter_seedable_specs()
        assert len(all_seedable) == len(PromptKey) + 2
        assert all(isinstance(spec, PromptSpec) for spec in all_seedable)
        assert "tech_ai/custom-tech-gap" in {spec.langfuse_name for spec in all_seedable}

        with pytest.raises(KeyError, match=r"Unknown prompt set: 'missing_set'"):
            catalog.iter_seedable_specs("missing_set")

    def test_overlay_validation_errors_and_post_merge_user_skill_check(
        self, tmp_path: Path
    ) -> None:
        """Verify overlay error paths, diagnostics, and post-merge user.md skill validation."""
        manifest_file, default_manifest = _write_default_bundle(tmp_path)

        # 1) Empty dict and non-dict overlay rejected
        bad_overlays: list[object] = [{}, []]
        for bad_overlay in bad_overlays:
            manifest_file.write_text(
                json.dumps({"sets": {"default": default_manifest, "tech_ai": bad_overlay}}),
                encoding="utf-8",
            )
            with pytest.raises(
                PromptCatalogError,
                match=r"^Overlay prompt set 'tech_ai' must be a non-empty JSON object\.$",
            ):
                load_prompt_catalog(manifest_file)

        # 2) Unknown key in overlay rejected
        manifest_file.write_text(
            json.dumps({"sets": {"default": default_manifest, "tech_ai": {"bogus_key": {}}}}),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=r"^Unrecognized prompt keys in overlay 'tech_ai': \['bogus_key'\]$",
        ):
            load_prompt_catalog(manifest_file)

        # 3) Orphan directory inside overlay set rejected
        orphan_overlay_dir = tmp_path / "prompts" / "tech_ai" / "orphan_key"
        orphan_overlay_dir.mkdir(parents=True, exist_ok=True)
        manifest_file.write_text(
            json.dumps(
                {
                    "sets": {
                        "default": default_manifest,
                        "tech_ai": {"gap_filler": {"description": "Override"}},
                    }
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=r"^Orphan prompt overlay 'tech_ai' directories: \['orphan_key'\]$",
        ):
            load_prompt_catalog(manifest_file)
        orphan_overlay_dir.rmdir()

        # 4) Non-dict overlay entry rejected
        manifest_file.write_text(
            json.dumps({"sets": {"default": default_manifest, "tech_ai": {"gap_filler": "bad"}}}),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=r"^Manifest entry for 'tech_ai\.gap_filler' must be a JSON object\.$",
        ):
            load_prompt_catalog(manifest_file)

        # 5) Invalid overlay schema field rejected
        manifest_file.write_text(
            json.dumps(
                {
                    "sets": {
                        "default": default_manifest,
                        "tech_ai": {"gap_filler": {"unknown_field": 1}},
                    }
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=r"^Schema validation failed for overlay 'tech_ai\.gap_filler':",
        ):
            load_prompt_catalog(manifest_file)

        # 6) Unexpected file in overlay key directory rejected
        overlay_gap_dir = tmp_path / "prompts" / "tech_ai" / "gap_filler"
        overlay_gap_dir.mkdir(parents=True, exist_ok=True)
        extra_file = overlay_gap_dir / "extra.txt"
        extra_file.write_text("stray", encoding="utf-8")
        manifest_file.write_text(
            json.dumps(
                {
                    "sets": {
                        "default": default_manifest,
                        "tech_ai": {"gap_filler": {"description": "Override"}},
                    }
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=r"^Unexpected entries in prompt directory 'tech_ai/gap_filler': \['extra\.txt'\]$",
        ):
            load_prompt_catalog(manifest_file)
        extra_file.unlink()
        overlay_gap_dir.rmdir()

        # 7) Full no-op diagnostic string
        manifest_file.write_text(
            json.dumps({"sets": {"default": default_manifest, "tech_ai": {"fluid_prose": {}}}}),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=(
                r"^Overlay entry 'tech_ai\.fluid_prose' is a no-op: override at least one turn "
                r"\(system\.md/user\.md\) or manifest field \(description/skills/langfuse_slug\)\.$"
            ),
        ):
            load_prompt_catalog(manifest_file)

        # 8) Overlay user.md introducing {{skill_block}} with empty skills fails with scoped label
        overlay_judge_dir = tmp_path / "prompts" / "tech_ai" / "judge_fluid_prose"
        overlay_judge_dir.mkdir(parents=True, exist_ok=True)
        (overlay_judge_dir / "user.md").write_text("User {{skill_block}}", encoding="utf-8")
        manifest_file.write_text(
            json.dumps(
                {
                    "sets": {
                        "default": default_manifest,
                        "tech_ai": {"judge_fluid_prose": {"skills": []}},
                    }
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(
            PromptCatalogError,
            match=(
                r"^Prompt 'tech_ai\.judge_fluid_prose' contains '\{\{skill_block\}\}' in templates "
                r"but declares empty skills list in prompts\.json\.$"
            ),
        ):
            load_prompt_catalog(manifest_file)

    def test_load_prompt_catalog_forces_utf8_under_c_locale(self, tmp_path: Path) -> None:
        """Verify manifest and Markdown turn reads explicitly enforce UTF-8 even under C locale."""
        manifest_file, default_manifest = _write_default_bundle(
            tmp_path,
            extra_sets={"tech_ai": {"judge_fluid_prose": {"description": "Visão — café"}}},
        )
        default_dir = tmp_path / "prompts" / "default" / "judge_fluid_prose"
        (default_dir / "system.md").write_text("Visão padrão — café", encoding="utf-8")
        (default_dir / "user.md").write_text("Texto padrão — ação", encoding="utf-8")

        overlay_dir = tmp_path / "prompts" / "tech_ai" / "judge_fluid_prose"
        overlay_dir.mkdir(parents=True, exist_ok=True)
        (overlay_dir / "system.md").write_text("Visão overlay — café", encoding="utf-8")
        (overlay_dir / "user.md").write_text("Texto overlay — ação", encoding="utf-8")

        previous_locale = locale.setlocale(locale.LC_CTYPE)
        try:
            locale.setlocale(locale.LC_CTYPE, "C")
            bundled_catalog = load_prompt_catalog()
            custom_catalog = load_prompt_catalog(manifest_file)
        finally:
            locale.setlocale(locale.LC_CTYPE, previous_locale)

        assert isinstance(bundled_catalog, PromptCatalog)
        tech_spec = custom_catalog.resolve(PromptKey.JUDGE_FLUID_PROSE, "tech_ai")
        assert tech_spec.system_prompt == "Visão overlay — café"
        assert tech_spec.user_prompt == "Texto overlay — ação"
