"""Strict SSOT Prompt Catalog backed by manifest JSON + Langfuse-mirrored Markdown turns.

Supports sparse hierarchical overlays keyed by ``PromptSetId`` with pre-merged in-memory
resolution and symmetric Langfuse v4 virtual folders (``<prompt_set>/<base_slug>``).

Conforms to:
    - ADR-010: Canonical Naming & Zero Legacy Shims
    - ADR-052: Langfuse Chat-Native Prompt Catalog & Local JSON Fallback
    - ADR-071: Langfuse-Mirrored Prompt Resources, Context Normalization Parity & Taxonomy Relocation
    - ADR-085: Taxonomy-Scoped Sparse Hierarchical Prompt Overlay
    - SPEC-071 & SPEC-085
"""

from __future__ import annotations

import importlib.resources
import json
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any, Final, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from cresmo.domain.exceptions import DomainValidationError
from cresmo.domain.value_objects import (
    DEFAULT_PROMPT_SET_ID,
    DEFAULT_PROMPT_SET_SLUG,
    PromptKey,
    PromptSetId,
)
from cresmo.infrastructure.config.catalog import (
    DEFAULT_PROMPTS_RESOURCE_NAME,
    DEFAULT_PROMPTS_RESOURCE_PACKAGE,
)

_LANGFUSE_NAME_PREFIX: Final[str] = "cresmo-"
_UTF8_ENCODING: Final[str] = "utf-8"
_PROMPTS_SUBDIR_NAME: Final[str] = "prompts"
_PYCACHE_DIR_NAME: Final[str] = "__pycache__"
_SYSTEM_TURN_FILENAME: Final[str] = "system.md"
_USER_TURN_FILENAME: Final[str] = "user.md"
_ALLOWED_TURN_FILENAMES: Final[frozenset[str]] = frozenset(
    {_SYSTEM_TURN_FILENAME, _USER_TURN_FILENAME}
)
_SKILL_BLOCK_PLACEHOLDER: Final[str] = "{{skill_block}}"
_KEY_SETS: Final[str] = "sets"


class PromptCatalogError(Exception):
    """Raised when prompt catalog fails schema validation, Markdown lookup, or bijection."""


class PromptManifestEntry(BaseModel):
    """Strict manifest schema for one entry in ``sets.default`` (bans inline prompt bodies)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    description: str
    type: Literal["chat"] = "chat"
    skills: list[str] = Field(default_factory=list)
    langfuse_slug: str | None = None


class OverlayPromptManifestEntry(BaseModel):
    """Strict sparse manifest schema for one entry in an overlay prompt set."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    description: str | None = None
    type: Literal["chat"] = "chat"
    skills: list[str] | None = None
    langfuse_slug: str | None = None


class PromptSpec(BaseModel):
    """Immutable specification and linkage for a registered chat prompt template."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    key: PromptKey
    description: str
    prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID
    prompt_type: Literal["chat"] = "chat"
    system_prompt: str = ""
    user_prompt: str = ""
    skills: list[str] = Field(default_factory=list)
    langfuse_slug: str | None = None

    @property
    def base_slug(self) -> str:
        """Unprefixed Langfuse prompt slug (e.g. PromptKey.FLUID_PROSE -> cresmo-fluid-prose)."""
        return self.langfuse_slug or f"{_LANGFUSE_NAME_PREFIX}{self.key.value.replace('_', '-')}"

    @property
    def langfuse_name(self) -> str:
        """Symmetric virtual-folder Langfuse identifier (e.g. default/cresmo-fluid-prose)."""
        return f"{self.prompt_set.value}/{self.base_slug}"


class PromptCatalog(Mapping[PromptKey, PromptSpec]):
    """Immutable, bijectively validated catalog of prompt templates with sparse overlays."""

    def __init__(
        self,
        merged_by_set: Mapping[PromptSetId, Mapping[PromptKey, PromptSpec]],
    ) -> None:
        """Initialize pre-merged catalog indexed by PromptSetId and PromptKey."""
        if DEFAULT_PROMPT_SET_ID not in merged_by_set:
            raise PromptCatalogError("PromptCatalog requires 'default' prompt set.")

        self._merged: dict[PromptSetId, dict[PromptKey, PromptSpec]] = {
            set_id: dict(specs) for set_id, specs in merged_by_set.items()
        }
        self._specs: dict[PromptKey, PromptSpec] = self._merged[DEFAULT_PROMPT_SET_ID]
        self._by_langfuse_name: dict[str, PromptSpec] = {}
        for set_id, specs in self._merged.items():
            for spec in specs.values():
                if spec.prompt_set == set_id:
                    self._by_langfuse_name[spec.langfuse_name] = spec

    @property
    def prompt_sets(self) -> tuple[PromptSetId, ...]:
        """Return registered PromptSetId values in catalog load order."""
        return tuple(self._merged.keys())

    def has_prompt_set(self, prompt_set: PromptSetId | str) -> bool:
        """Check whether ``prompt_set`` is explicitly registered in the catalog."""
        if isinstance(prompt_set, PromptSetId):
            return prompt_set in self._merged
        try:
            resolved = PromptSetId.from_string(prompt_set)
        except DomainValidationError:
            return False
        return resolved in self._merged

    def _resolve_key(self, key: PromptKey | str) -> PromptKey:
        if isinstance(key, PromptKey):
            if key in self._specs:
                return key
            raise KeyError(f"Unknown prompt key: '{key}'")
        try:
            enum_key = PromptKey(key)
            if enum_key in self._specs:
                return enum_key
        except ValueError:
            pass
        if key in self._by_langfuse_name:
            return self._by_langfuse_name[key].key
        raise KeyError(f"Unknown prompt key: '{key}'")

    def resolve(
        self,
        key: PromptKey | str,
        prompt_set: PromptSetId | str = DEFAULT_PROMPT_SET_ID,
    ) -> PromptSpec:
        """Resolve PromptSpec for ``(prompt_set, key)``, falling back to ``default`` set."""
        if (
            isinstance(key, str)
            and key in self._by_langfuse_name
            and prompt_set == DEFAULT_PROMPT_SET_ID
        ):
            return self._by_langfuse_name[key]
        enum_key = self._resolve_key(key)
        resolved_set = (
            prompt_set
            if isinstance(prompt_set, PromptSetId)
            else PromptSetId.try_from_string_or_default(prompt_set)
        )
        target_map = self._merged.get(resolved_set, self._specs)
        return target_map[enum_key]

    def iter_seedable_specs(
        self,
        prompt_set: PromptSetId | str | None = None,
    ) -> tuple[PromptSpec, ...]:
        """Yield unique PromptSpecs owned by each set (all defaults + explicit overrides only)."""
        if prompt_set is not None:
            resolved_set = PromptSetId.from_string(prompt_set)
            if resolved_set not in self._merged:
                raise KeyError(f"Unknown prompt set: '{resolved_set.value}'")
            return tuple(
                spec
                for spec in self._merged[resolved_set].values()
                if spec.prompt_set == resolved_set
            )
        seedable: list[PromptSpec] = []
        for set_id, specs in self._merged.items():
            for spec in specs.values():
                if spec.prompt_set == set_id:
                    seedable.append(spec)
        return tuple(seedable)

    def __getitem__(self, key: PromptKey | str) -> PromptSpec:
        """Retrieve default PromptSpec by PromptKey enum, key string, or langfuse_name."""
        return self.resolve(key, DEFAULT_PROMPT_SET_ID)

    def __iter__(self) -> Iterator[PromptKey]:
        """Iterate over canonical PromptKey members in default catalog."""
        return iter(self._specs)

    def __len__(self) -> int:
        """Return total count of canonical PromptKey entries."""
        return len(self._specs)

    def __contains__(self, key: object) -> bool:
        """Check if PromptKey enum, string key, or langfuse_name exists in catalog."""
        if isinstance(key, PromptKey):
            return key in self._specs
        if isinstance(key, str):
            try:
                enum_key = PromptKey(key)
                return enum_key in self._specs
            except ValueError:
                return key in self._by_langfuse_name
        return False


def _validate_turn_directory_files(key_dir: Any, label: str) -> None:
    """Reject unknown files or subdirectories inside a prompt key directory."""
    if not key_dir.is_dir():
        return
    unexpected = [
        child.name
        for child in key_dir.iterdir()
        if child.name != _PYCACHE_DIR_NAME
        and (child.is_dir() or child.name not in _ALLOWED_TURN_FILENAMES)
    ]
    if unexpected:
        raise PromptCatalogError(
            f"Unexpected entries in prompt directory '{label}': {sorted(unexpected)}"
        )


def _read_required_markdown_turn(set_root: Any, set_name: str, key_name: str, filename: str) -> str:
    """Read required ``{system,user}.md`` turn for the ``default`` prompt set."""
    key_dir = set_root.joinpath(key_name)
    turn_file = key_dir.joinpath(filename)
    if not turn_file.is_file():
        raise PromptCatalogError(
            f"Missing required Markdown template '{set_name}/{key_name}/{filename}' "
            f"for prompt key '{key_name}'."
        )
    return str(turn_file.read_text(encoding=_UTF8_ENCODING))


def _read_optional_markdown_turn(set_root: Any, key_name: str, filename: str) -> str | None:
    """Read optional ``{system,user}.md`` turn for a sparse overlay set."""
    key_dir = set_root.joinpath(key_name)
    if not key_dir.is_dir():
        return None
    turn_file = key_dir.joinpath(filename)
    if not turn_file.is_file():
        return None
    return str(turn_file.read_text(encoding=_UTF8_ENCODING))


def _validate_no_orphan_dirs(root: Any, valid_names: set[str], kind: str) -> None:
    """Fail fast if any subdirectory under ``root`` is not in ``valid_names``."""
    if not root.is_dir():
        raise PromptCatalogError(f"Prompt {kind} directory not found: {root}")
    orphans = [
        child.name
        for child in root.iterdir()
        if child.is_dir() and child.name != _PYCACHE_DIR_NAME and child.name not in valid_names
    ]
    if orphans:
        raise PromptCatalogError(f"Orphan prompt {kind} directories: {sorted(orphans)}")


def _validate_skill_placeholders(
    key_name: str,
    *,
    system_prompt: str,
    user_prompt: str,
    skills: list[str],
) -> None:
    """Enforce bijective consistency between declared skills and template placeholders."""
    combined_templates = f"{system_prompt}\n{user_prompt}"
    has_skill_placeholder = _SKILL_BLOCK_PLACEHOLDER in combined_templates or any(
        f"{{{{{skill}}}}}" in combined_templates for skill in skills
    )
    if skills and not has_skill_placeholder:
        raise PromptCatalogError(
            f"Prompt '{key_name}' declares skills {skills} "
            "but neither '{{skill_block}}' nor skill-specific placeholders appear in templates."
        )
    if _SKILL_BLOCK_PLACEHOLDER in combined_templates and not skills:
        raise PromptCatalogError(
            f"Prompt '{key_name}' contains '{{{{skill_block}}}}' in templates "
            "but declares empty skills list in prompts.json."
        )


def _load_default_set(
    raw_default: Any,
    prompts_root: Any,
    valid_set_names: set[str],
) -> dict[PromptKey, PromptSpec]:
    """Validate and load the canonical ``default`` prompt set."""
    if not isinstance(raw_default, dict):
        raise PromptCatalogError("Manifest 'sets.default' must be a JSON object.")

    valid_key_names = {member.value for member in PromptKey}
    raw_keys = set(raw_default.keys())

    unknown_keys = sorted(raw_keys - valid_key_names)
    if unknown_keys:
        raise PromptCatalogError(f"Unrecognized prompt keys not in PromptKey enum: {unknown_keys}")

    missing_keys = sorted(valid_key_names - raw_keys)
    if missing_keys:
        raise PromptCatalogError(f"Missing canonical PromptKey entries in manifest: {missing_keys}")

    default_root = prompts_root.joinpath(DEFAULT_PROMPT_SET_SLUG)
    _validate_no_orphan_dirs(prompts_root, valid_set_names, "set")
    _validate_no_orphan_dirs(default_root, valid_key_names, "key")

    specs: dict[PromptKey, PromptSpec] = {}
    for key_member in PromptKey:
        entry_raw = raw_default[key_member.value]
        if not isinstance(entry_raw, dict):
            raise PromptCatalogError(
                f"Manifest entry for '{DEFAULT_PROMPT_SET_SLUG}.{key_member.value}' must be a JSON object."
            )
        try:
            manifest_entry = PromptManifestEntry.model_validate(entry_raw)
        except ValidationError as exc:
            raise PromptCatalogError(
                f"Schema validation failed for manifest entry '{key_member.value}': {exc}"
            ) from exc

        _validate_turn_directory_files(
            default_root.joinpath(key_member.value),
            f"{DEFAULT_PROMPT_SET_SLUG}/{key_member.value}",
        )
        system_prompt = _read_required_markdown_turn(
            default_root, DEFAULT_PROMPT_SET_SLUG, key_member.value, _SYSTEM_TURN_FILENAME
        )
        user_prompt = _read_required_markdown_turn(
            default_root, DEFAULT_PROMPT_SET_SLUG, key_member.value, _USER_TURN_FILENAME
        )
        _validate_skill_placeholders(
            key_member.value,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            skills=list(manifest_entry.skills),
        )

        specs[key_member] = PromptSpec(
            key=key_member,
            description=manifest_entry.description,
            prompt_set=DEFAULT_PROMPT_SET_ID,
            prompt_type=manifest_entry.type,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            skills=list(manifest_entry.skills),
            langfuse_slug=manifest_entry.langfuse_slug,
        )
    return specs


def _load_overlay_set(
    set_id: PromptSetId,
    raw_overlay: Any,
    prompts_root: Any,
    default_specs: Mapping[PromptKey, PromptSpec],
) -> dict[PromptKey, PromptSpec]:
    """Validate and pre-merge one sparse overlay set onto ``default_specs``."""
    if not isinstance(raw_overlay, dict) or not raw_overlay:
        raise PromptCatalogError(
            f"Overlay prompt set '{set_id.value}' must be a non-empty JSON object."
        )

    valid_key_names = {member.value for member in PromptKey}
    unknown_keys = sorted(set(raw_overlay.keys()) - valid_key_names)
    if unknown_keys:
        raise PromptCatalogError(
            f"Unrecognized prompt keys in overlay '{set_id.value}': {unknown_keys}"
        )

    overlay_root = prompts_root.joinpath(set_id.value)
    if overlay_root.is_dir():
        _validate_no_orphan_dirs(overlay_root, set(raw_overlay.keys()), f"overlay '{set_id.value}'")

    merged: dict[PromptKey, PromptSpec] = dict(default_specs)
    for key_str, entry_raw in raw_overlay.items():
        key_member = PromptKey(key_str)
        if not isinstance(entry_raw, dict):
            raise PromptCatalogError(
                f"Manifest entry for '{set_id.value}.{key_str}' must be a JSON object."
            )
        try:
            overlay_entry = OverlayPromptManifestEntry.model_validate(entry_raw)
        except ValidationError as exc:
            raise PromptCatalogError(
                f"Schema validation failed for overlay '{set_id.value}.{key_str}': {exc}"
            ) from exc

        _validate_turn_directory_files(
            overlay_root.joinpath(key_str),
            f"{set_id.value}/{key_str}",
        )
        overlay_system = _read_optional_markdown_turn(overlay_root, key_str, _SYSTEM_TURN_FILENAME)
        overlay_user = _read_optional_markdown_turn(overlay_root, key_str, _USER_TURN_FILENAME)

        if (
            overlay_system is None
            and overlay_user is None
            and overlay_entry.description is None
            and overlay_entry.skills is None
            and overlay_entry.langfuse_slug is None
        ):
            raise PromptCatalogError(
                f"Overlay entry '{set_id.value}.{key_str}' is a no-op: override at least one turn "
                "(system.md/user.md) or manifest field (description/skills/langfuse_slug)."
            )

        base = default_specs[key_member]
        merged_system = overlay_system if overlay_system is not None else base.system_prompt
        merged_user = overlay_user if overlay_user is not None else base.user_prompt
        merged_desc = (
            overlay_entry.description if overlay_entry.description is not None else base.description
        )
        merged_skills = (
            list(overlay_entry.skills) if overlay_entry.skills is not None else list(base.skills)
        )
        merged_slug = (
            overlay_entry.langfuse_slug
            if overlay_entry.langfuse_slug is not None
            else base.langfuse_slug
        )

        _validate_skill_placeholders(
            f"{set_id.value}.{key_str}",
            system_prompt=merged_system,
            user_prompt=merged_user,
            skills=merged_skills,
        )

        merged[key_member] = PromptSpec(
            key=key_member,
            description=merged_desc,
            prompt_set=set_id,
            prompt_type=overlay_entry.type,
            system_prompt=merged_system,
            user_prompt=merged_user,
            skills=merged_skills,
            langfuse_slug=merged_slug,
        )

    return merged


def load_prompt_catalog(path: Path | None = None) -> PromptCatalog:
    """Load and strictly validate the prompt catalog from manifest JSON and Markdown turns.

    Args:
        path: Optional explicit path to a manifest JSON file (whose sibling ``prompts/``
            directory contains ``<prompt_set>/<key>/{system,user}.md``). Defaults to bundled resources.

    Returns:
        Validated immutable ``PromptCatalog`` covering ``default`` and all sparse overlays.

    Raises:
        PromptCatalogError: If JSON is invalid, manifest schema fails, Markdown turns are
            missing, orphan directories exist, overlays are no-ops, or keys fail bijection.
    """
    try:
        if path is not None:
            raw_text = path.read_text(encoding=_UTF8_ENCODING)
            prompts_root: Any = path.parent / _PROMPTS_SUBDIR_NAME
        else:
            res_root = importlib.resources.files(DEFAULT_PROMPTS_RESOURCE_PACKAGE)
            raw_text = res_root.joinpath(DEFAULT_PROMPTS_RESOURCE_NAME).read_text(
                encoding=_UTF8_ENCODING
            )
            prompts_root = res_root.joinpath(_PROMPTS_SUBDIR_NAME)
    except Exception as exc:
        raise PromptCatalogError(f"Failed to read prompt catalog resource: {exc}") from exc

    try:
        raw_data: Any = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise PromptCatalogError(f"Invalid JSON in prompt manifest: {exc}") from exc

    if not isinstance(raw_data, dict):
        raise PromptCatalogError("Prompt manifest root must be a JSON object.")

    extra_root_keys = sorted(set(raw_data.keys()) - {_KEY_SETS})
    if _KEY_SETS not in raw_data or extra_root_keys:
        raise PromptCatalogError(
            "Prompt manifest root must contain strictly the 'sets' object mapping prompt_set -> entries."
        )

    raw_sets = raw_data[_KEY_SETS]
    if not isinstance(raw_sets, dict) or DEFAULT_PROMPT_SET_SLUG not in raw_sets:
        raise PromptCatalogError("Prompt manifest 'sets' must define a 'default' prompt set.")

    parsed_set_ids: dict[str, PromptSetId] = {}
    for set_name in raw_sets:
        try:
            set_id = PromptSetId.from_string(set_name)
        except DomainValidationError as exc:
            raise PromptCatalogError(f"Invalid prompt set identifier '{set_name}': {exc}") from exc
        if set_id.value != set_name:
            raise PromptCatalogError(
                f"Prompt set key '{set_name}' must be canonical lowercase slug '{set_id.value}'."
            )
        parsed_set_ids[set_name] = set_id

    default_specs = _load_default_set(
        raw_sets[DEFAULT_PROMPT_SET_SLUG],
        prompts_root,
        set(parsed_set_ids.keys()),
    )
    merged_by_set: dict[PromptSetId, dict[PromptKey, PromptSpec]] = {
        DEFAULT_PROMPT_SET_ID: default_specs,
    }

    for set_name, raw_overlay in raw_sets.items():
        if set_name == DEFAULT_PROMPT_SET_SLUG:
            continue
        set_id = parsed_set_ids[set_name]
        merged_by_set[set_id] = _load_overlay_set(set_id, raw_overlay, prompts_root, default_specs)

    return PromptCatalog(merged_by_set)
