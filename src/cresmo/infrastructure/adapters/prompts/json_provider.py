"""Local JSON manifest + Markdown Chat-Native PromptProviderPort adapter.

Conforms to:
    - ADR-010: Canonical Naming & Zero Legacy Shims
    - ADR-052: Langfuse Chat-Native Prompt Catalog & Local JSON Fallback
    - ADR-071: Langfuse-Mirrored Prompt Resources, Context Normalization Parity & Taxonomy Relocation
    - ADR-085: Taxonomy-Scoped Sparse Hierarchical Prompt Overlay
    - SPEC-071 & SPEC-085
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

from cresmo.application.ports import PromptProviderPort
from cresmo.domain.value_objects import (
    DEFAULT_PROMPT_SET_ID,
    PromptKey,
    PromptSetId,
)
from cresmo.domain.value_objects.prompt import ChatPrompt
from cresmo.infrastructure.adapters.prompts.catalog import (
    PromptCatalog,
    PromptSpec,
    load_prompt_catalog,
)
from cresmo.infrastructure.adapters.prompts.context_normalizer import (
    DEFAULT_LANGUAGE,
    normalize_prompt_context,
)
from cresmo.infrastructure.adapters.prompts.skill_loader import SkillDocumentLoader
from cresmo.infrastructure.adapters.prompts.template_renderer import TemplateRenderer

_KEY_DESCRIPTION: Final[str] = "description"
_KEY_LANGUAGE: Final[str] = "language"


class JsonPromptProvider(PromptProviderPort):
    """Local prompt provider backed by ``prompts.json`` manifest + Markdown chat turns."""

    def __init__(
        self,
        prompts_path: Path | None = None,
        skills_dir: Path | None = None,
        language: str | None = None,
        *,
        default_language: str = DEFAULT_LANGUAGE,
        skill_loader: SkillDocumentLoader | None = None,
        template_renderer: TemplateRenderer | None = None,
    ) -> None:
        resolved_lang = (
            language if isinstance(language, str) and language.strip() else default_language
        )

        self.prompts_path = prompts_path
        self.skills_dir = skills_dir
        self.default_language = resolved_lang
        self._skill_loader = skill_loader or SkillDocumentLoader(skills_dir=skills_dir)
        self._renderer = template_renderer or TemplateRenderer()
        self._catalog: PromptCatalog | None = None
        self._ensure_loaded()

    def _ensure_loaded(self) -> None:
        if self._catalog is None:
            self._catalog = load_prompt_catalog(path=self.prompts_path)

    @property
    def catalog(self) -> PromptCatalog:
        """Validated immutable prompt catalog."""
        self._ensure_loaded()
        if self._catalog is None:
            raise RuntimeError("Prompt catalog failed to initialize.")
        return self._catalog

    def resolve_prompt_set(self, prompt_set: PromptSetId) -> PromptSetId:
        """Return ``prompt_set`` if registered in catalog, else ``DEFAULT_PROMPT_SET_ID``."""
        return prompt_set if self.catalog.has_prompt_set(prompt_set) else DEFAULT_PROMPT_SET_ID

    def _resolve_spec(
        self,
        key: str | PromptKey,
        prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID,
    ) -> PromptSpec:
        return self.catalog.resolve(key, prompt_set)

    def _build_static_replacements(self, spec: PromptSpec) -> dict[str, str]:
        replacements = self._skill_loader.build_skill_replacements(
            skills=spec.skills,
            templates=(spec.system_prompt, spec.user_prompt),
        )
        replacements[_KEY_DESCRIPTION] = spec.description
        replacements[_KEY_LANGUAGE] = self.default_language
        return replacements

    def get_chat_prompt_template(
        self,
        key: str | PromptKey,
        *,
        prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID,
    ) -> tuple[str, str]:
        """Return ``(system_template, user_template)`` with skills resolved and runtime Mustache intact.

        Used by ``cresmo seed-prompts`` to upload Langfuse Chat-Native prompts while keeping
        runtime placeholders (``{{raw_text}}``, ``{{draft_section}}``, etc.) uncompiled.
        """
        spec = self._resolve_spec(key, prompt_set)
        static_vars = self._build_static_replacements(spec)
        system_tpl = self._renderer.render(spec.system_prompt, static_vars)
        user_tpl = self._renderer.render(spec.user_prompt, static_vars)
        return system_tpl, user_tpl

    def get_prompt(
        self,
        key: PromptKey,
        *,
        prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID,
        **context: Any,
    ) -> ChatPrompt:
        """Render a complete local ChatPrompt with shared normalization and Mustache rendering.

        Args:
            key: Canonical PromptKey enum member.
            prompt_set: Scoped PromptSetId resolving sparse taxonomy overlays.
            **context: Runtime template variables (including optional Domain VOs).

        Returns:
            Rendered ``ChatPrompt`` with system turn, user turn, and ``prompt_name``.
        """
        spec = self._resolve_spec(key, prompt_set)
        variables = self._build_static_replacements(spec)
        variables.update(
            normalize_prompt_context(
                key,
                context,
                default_language=self.default_language,
            )
        )
        system_rendered = self._renderer.render(spec.system_prompt, variables, strict=True)
        user_rendered = self._renderer.render(spec.user_prompt, variables, strict=True)
        return ChatPrompt.single_turn(
            user_prompt=user_rendered,
            system_prompt=system_rendered,
            prompt_name=spec.langfuse_name,
        )
