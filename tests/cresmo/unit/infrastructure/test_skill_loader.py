"""Hermetic unit tests for SkillDocumentLoader and YAML frontmatter stripping (ADR-071)."""

from __future__ import annotations

from pathlib import Path

from cresmo.infrastructure.adapters.prompts.skill_loader import (
    SkillDocumentLoader,
    strip_yaml_frontmatter,
)


class TestSkillDocumentLoader:
    """Unit tests covering SKILL.md resolution, frontmatter stripping, caching, and skill_block."""

    def test_strip_yaml_frontmatter_removes_leading_metadata_only(self) -> None:
        raw = "---\nname: demo-skill\ndescription: demo\n---\n\n# Body Heading\nContent."
        assert strip_yaml_frontmatter(raw) == "# Body Heading\nContent."
        plain = "# Plain Heading\n---\nHorizontal rule."
        assert strip_yaml_frontmatter(plain) == plain

    def test_read_skill_caches_and_handles_missing_skill(self, tmp_path: Path) -> None:
        skill_dir = tmp_path / "demo-skill"
        skill_dir.mkdir()
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text("---\nname: demo\n---\nFirst version.", encoding="utf-8")

        loader = SkillDocumentLoader(skills_dir=tmp_path)
        assert loader.skills_dir == tmp_path
        assert loader.read_skill("demo-skill") == "First version."

        # Modify on disk to verify in-memory cache hit
        skill_file.write_text("Second version.", encoding="utf-8")
        assert loader.read_skill("demo-skill") == "First version."
        assert loader.read_skill("nonexistent-skill") == ""

    def test_build_skill_replacements_separates_inline_and_skill_block(
        self, tmp_path: Path
    ) -> None:
        for name, body in (
            ("cresmo-style-guide", "# Style Guide"),
            ("cresmo-gap-filler", "# Gap Filler"),
        ):
            d = tmp_path / name
            d.mkdir()
            (d / "SKILL.md").write_text(f"---\nname: {name}\n---\n{body}", encoding="utf-8")

        loader = SkillDocumentLoader(skills_dir=tmp_path)
        replacements = loader.build_skill_replacements(
            skills=("cresmo-style-guide", "cresmo-gap-filler"),
            templates=("Guide: {{cresmo-style-guide}}\nOther: {{skill_block}}",),
        )
        assert replacements["cresmo-style-guide"] == "# Style Guide"
        assert replacements["cresmo-gap-filler"] == "# Gap Filler"
        assert "cresmo-gap-filler:\n# Gap Filler" in replacements["skill_block"]
        assert "cresmo-style-guide" not in replacements["skill_block"]

    def test_read_skill_resolves_gdocs_pointer_and_recursive_skill_dependency(
        self, tmp_path: Path
    ) -> None:
        from cresmo.infrastructure.adapters.prompts.gdoc_sync import GDocSyncCache

        class _FakeFetcher:
            def __init__(self) -> None:
                self.calls: list[tuple[str, str | None]] = []

            def fetch(self, doc_id: str, tab_id: str | None = None) -> str:
                self.calls.append((doc_id, tab_id))
                return "# Universal SSOT Rules\nZero em-dashes."

        univ_dir = tmp_path / "universal-antipattern-style-guide"
        univ_dir.mkdir()
        (univ_dir / "SKILL.md").write_text(
            "---\nname: universal-antipattern-style-guide\n---\n"
            "Run:\n```bash\ngdocs readonly read DOC_UNIV_123 --tab t.0\n```\n",
            encoding="utf-8",
        )

        cresmo_dir = tmp_path / "cresmo-style-guide"
        cresmo_dir.mkdir()
        (cresmo_dir / "SKILL.md").write_text(
            "---\nname: cresmo-style-guide\n---\n"
            "# Cresmo Style\n"
            "Depends on [universal](../universal-antipattern-style-guide/SKILL.md).\n",
            encoding="utf-8",
        )

        fetcher = _FakeFetcher()
        syncer = GDocSyncCache(cache_dir=tmp_path / "cache", fetcher=fetcher, ttl_seconds=300)
        loader = SkillDocumentLoader(skills_dir=tmp_path, doc_syncer=syncer)

        resolved = loader.read_skill("cresmo-style-guide")
        assert "# Cresmo Style" in resolved
        assert "# Universal SSOT Rules\nZero em-dashes." in resolved
        assert fetcher.calls == [("DOC_UNIV_123", "t.0")]

    def test_read_skill_guards_against_cyclic_dependencies(self, tmp_path: Path) -> None:
        for name, target in (("skill-a", "skill-b"), ("skill-b", "skill-a")):
            d = tmp_path / name
            d.mkdir()
            (d / "SKILL.md").write_text(
                f"---\nname: {name}\n---\n# {name}\nSee [dep](../{target}/SKILL.md).\n",
                encoding="utf-8",
            )

        loader = SkillDocumentLoader(skills_dir=tmp_path)
        resolved = loader.read_skill("skill-a")
        assert "# skill-a" in resolved
        assert "# skill-b" in resolved

    def test_read_skill_falls_back_to_local_pointer_when_gdoc_sync_fails_cold(
        self, tmp_path: Path
    ) -> None:
        from cresmo.infrastructure.adapters.prompts.gdoc_sync import (
            GDocSyncCache,
            RemoteDocFetchError,
        )

        class _FailingFetcher:
            def fetch(self, doc_id: str, tab_id: str | None = None) -> str:
                raise RemoteDocFetchError("offline")

        univ_dir = tmp_path / "universal-antipattern-style-guide"
        univ_dir.mkdir()
        (univ_dir / "SKILL.md").write_text(
            "---\nname: universal-antipattern-style-guide\n---\n"
            "# Local Pointer Fallback\ngdocs readonly read DOC_OFFLINE --tab t.0\n",
            encoding="utf-8",
        )

        syncer = GDocSyncCache(
            cache_dir=tmp_path / "cache",
            fetcher=_FailingFetcher(),
            ttl_seconds=300,
        )
        loader = SkillDocumentLoader(skills_dir=tmp_path, doc_syncer=syncer)
        resolved = loader.read_skill("universal-antipattern-style-guide")
        assert "# Local Pointer Fallback" in resolved
