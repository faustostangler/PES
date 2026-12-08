"""Skill document resolution, YAML frontmatter stripping, Google Docs SSOT sync, and caching.

Conforms to:
    - ADR-052: Langfuse Chat-Native Prompt Catalog & Local JSON Fallback
    - ADR-071: Langfuse-Mirrored Prompt Resources, Context Normalization Parity & Taxonomy Relocation
    - ADR-086: Automatic Google Docs SSOT Sync & Recursive Dependency Resolution
    - SPEC-071 & SPEC-086
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from cresmo.infrastructure.adapters.prompts.gdoc_sync import GDocSyncCache
from cresmo.infrastructure.paths import find_workspace_root

_YAML_FRONTMATTER_RE = re.compile(r"\A---\s*\r?\n.*?\r?\n---\s*(?:\r?\n)?", re.DOTALL)
_GDOCS_READ_RE = re.compile(
    r"gdocs\s+readonly\s+read\s+([A-Za-z0-9_-]+)(?:\s+--tab\s+([A-Za-z0-9._-]+))?"
)
_RELATIVE_SKILL_RE = re.compile(r"\.\./([a-z0-9][a-z0-9_-]*)/SKILL\.md")
_YAML_FRONTMATTER_FENCE: Final[str] = "---"
_CRLF_CHARS: Final[str] = "\r\n"
_SKILLS_DOT_DIR: Final[str] = ".agents"
_SKILLS_SUBDIR_NAME: Final[str] = "skills"
_SKILL_MARKDOWN_FILENAME: Final[str] = "SKILL.md"
_UTF8_ENCODING: Final[str] = "utf-8"
_KEY_SKILL_BLOCK: Final[str] = "skill_block"
_LINES_SEPARATOR: Final[str] = "\n"
_BLOCK_SEPARATOR: Final[str] = "\n\n"
_DEFAULT_GDOCS_CACHE_PARTS: Final[tuple[str, str, str]] = ("data", "cache", "gdocs")


def strip_yaml_frontmatter(text: str) -> str:
    """Remove leading YAML frontmatter block (`--- ... ---`) from Markdown text.

    Args:
        text: Raw Markdown skill document contents.

    Returns:
        Markdown text without leading YAML frontmatter, stripped of leading whitespace.
    """
    if not text.startswith(_YAML_FRONTMATTER_FENCE):
        return text
    match = _YAML_FRONTMATTER_RE.match(text)
    if match is None:
        return text
    return text[match.end() :].lstrip(_CRLF_CHARS)


class SkillDocumentLoader:
    """Resolve, strip frontmatter from, sync remote SSOT docs for, and cache skills."""

    def __init__(
        self,
        skills_dir: Path | None = None,
        *,
        doc_syncer: GDocSyncCache | None = None,
    ) -> None:
        self._custom_skills_dir = skills_dir
        self._resolved_dir: Path | None = None
        self._doc_syncer: GDocSyncCache | None = doc_syncer
        self._cache: dict[str, str] = {}

    def _get_doc_syncer(self) -> GDocSyncCache:
        if self._doc_syncer is None:
            cache_dir = find_workspace_root().joinpath(*_DEFAULT_GDOCS_CACHE_PARTS)
            self._doc_syncer = GDocSyncCache(cache_dir=cache_dir)
        return self._doc_syncer

    @property
    def skills_dir(self) -> Path:
        """Resolved root directory containing `<skill-name>/SKILL.md` folders."""
        if self._resolved_dir is None:
            if self._custom_skills_dir is not None:
                self._resolved_dir = self._custom_skills_dir
            else:
                self._resolved_dir = find_workspace_root() / _SKILLS_DOT_DIR / _SKILLS_SUBDIR_NAME
        return self._resolved_dir

    def _resolve_gdoc_directives(self, cleaned: str) -> str:
        matches = _GDOCS_READ_RE.findall(cleaned)
        if not matches:
            return cleaned

        seen: set[tuple[str, str | None]] = set()
        remote_blocks: list[str] = []
        syncer = self._get_doc_syncer()

        for raw_doc_id, raw_tab_id in matches:
            tab_id = raw_tab_id or None
            key = (raw_doc_id, tab_id)
            if key in seen:
                continue
            seen.add(key)
            content = syncer.resolve(raw_doc_id, tab_id=tab_id)
            if content:
                remote_blocks.append(content)

        return _BLOCK_SEPARATOR.join(remote_blocks) if remote_blocks else cleaned

    def _read_skill_recursive(self, skill_name: str, visited: frozenset[str]) -> str:
        if skill_name in visited:
            return ""
        if skill_name in self._cache:
            return self._cache[skill_name]

        skill_path = self.skills_dir / skill_name / _SKILL_MARKDOWN_FILENAME
        if not skill_path.is_file():
            if not visited:
                self._cache[skill_name] = ""
            return ""

        raw = skill_path.read_text(encoding=_UTF8_ENCODING)
        cleaned = strip_yaml_frontmatter(raw).strip()

        base_body = self._resolve_gdoc_directives(cleaned)

        next_visited = visited | {skill_name}
        dep_blocks: list[str] = []
        seen_deps: set[str] = set()
        for dep_name in _RELATIVE_SKILL_RE.findall(cleaned):
            if dep_name in seen_deps or dep_name in next_visited:
                continue
            seen_deps.add(dep_name)
            dep_content = self._read_skill_recursive(dep_name, next_visited)
            if dep_content:
                dep_blocks.append(dep_content)

        resolved = (
            _BLOCK_SEPARATOR.join([base_body, *dep_blocks]) if dep_blocks else base_body
        )
        if not visited:
            self._cache[skill_name] = resolved
        return resolved

    def read_skill(self, skill_name: str) -> str:
        """Read, resolve remote SSOT/dependencies, and cache one skill document.

        Args:
            skill_name: Skill directory name under ``skills_dir``.

        Returns:
            Clean Markdown body of ``SKILL.md`` (with resolved SSOT/dependencies),
            or empty string if missing.
        """
        return self._read_skill_recursive(skill_name, frozenset())

    def build_skill_replacements(
        self,
        skills: Sequence[str],
        templates: Sequence[str],
    ) -> dict[str, str]:
        """Build inline `{{<skill-name>}}` and aggregate `{{skill_block}}` replacements.

        Skills explicitly referenced inline via `{{<skill-name>}}` in any template are
        excluded from `skill_block` to prevent duplicate prompt injection.

        Args:
            skills: Ordered sequence of skill names declared for the prompt.
            templates: Prompt template texts (typically system and user turns).

        Returns:
            Replacement mapping keyed by each skill name plus ``"skill_block"``.
        """
        combined = _LINES_SEPARATOR.join(templates)
        replacements: dict[str, str] = {}
        block_sections: list[str] = []

        for skill_name in skills:
            content = self.read_skill(skill_name)
            replacements[skill_name] = content
            inline_pattern = re.compile(rf"\{{\{{\s*{re.escape(skill_name)}\s*\}}\}}")
            if content and not inline_pattern.search(combined):
                block_sections.append(f"{skill_name}:\n{content}")

        replacements[_KEY_SKILL_BLOCK] = _BLOCK_SEPARATOR.join(block_sections)
        return replacements
