# SPEC-085: Taxonomy-Scoped Sparse Hierarchical Prompt Overlay

- **Related ADR:** [ADR-085](../adr/ADR-085-taxonomy-scoped-sparse-prompt-overlay.md)
- **Status:** Accepted
- **Date:** 2026-12-03

---

## 1. Acceptance Criteria

- **`AC-01` (`PromptSetId` Invariants):** `PromptSetId` normalizes surrounding whitespace and case to lowercase and accepts only slugs matching `^[a-z0-9][a-z0-9_-]{0,63}$`. Empty strings, spaces, slashes (`/`, `\`), `..`, or characters outside `[a-z0-9_-]` raise `DomainValidationError`. `PromptSetId.from_string(None)` returns `DEFAULT_PROMPT_SET_ID` (`"default"`).
- **`AC-02` (`PromptKey` Invariance):** `PromptKey` retains its exact 20 canonical enum members without taxonomy-suffixed variants.
- **`AC-03` (`ChatPrompt` Provenance Preservation):** `ChatPrompt` stores optional `prompt_name: str | None` and `prompt_version: int | None` (rejecting booleans or integers `< 1` with `DomainValidationError`), and `StageConfig.build_transform_prompt` preserves both attributes when appending `<draft>` or `critique` feedback.
- **`AC-04` (Taxonomy Precedence & `"uncategorized"` Fallthrough):** `resolve_channel_classification(channel_name, catalog, category_override=...)` prioritizes non-empty `category_override` except `"uncategorized"`, then falls back to `channel_name` candidate matching against `catalog`, and finally to `DEFAULT_CHANNEL_CLASSIFICATION` (`uncategorized`, `volatile`, `default`).
- **`AC-05` (Explicit vs Implicit `prompt_set` in `taxonomy.json`):** Omitting `prompt_set` in a `taxonomy.json` domain entry defaults `prompt_set` to the domain slug with `has_explicit_prompt_set=False` (falling back silently to `"default"` if no overlay exists). Declaring `"prompt_set"` explicitly sets `has_explicit_prompt_set=True`, enabling many-to-one taxonomy grouping and triggering fail-fast `TaxonomyCatalogError` via `validate_taxonomy_prompt_sets` at boot / `check-config` if missing from `PromptCatalog`.
- **`AC-06` (Mirrored Layout & Sparse Inheritance):** `prompts.json` uses `{"sets": {"default": {...}, ...}}` and `prompts/<prompt_set>/<key>/{system,user}.md`. Overlay entries allow omitting `system.md`, `user.md`, `description`, `skills`, and `langfuse_slug`, inheriting omitted fields from `default`; explicit `skills: []` clears inherited skills, whereas omitted `skills` (`null`) inherits `default`'s list.
- **`AC-07` (Anti-Orphan, Anti-No-Op & Post-Merge Skill Validation):** `load_prompt_catalog` fails fast with `PromptCatalogError` if `sets.default` is not bijective with `PromptKey`, if orphan directories/unknown files exist under `prompts/`, if an overlay entry overrides neither a `.md` turn nor manifest metadata, or if merged `(system_prompt, user_prompt, skills)` violates `{{skill_block}}` / `{{<skill>}}` consistency.
- **`AC-08` (Zero-404 Identity Sharing & Symmetric Virtual Folders):** `PromptSpec.langfuse_name` resolves to `f"{prompt_set.value}/{base_slug}"` (where `base_slug = langfuse_slug or f"cresmo-{key.value.replace('_', '-')}"`). Keys omitted by an overlay bind to the exact `default` `PromptSpec` object in `PromptCatalog`, so `LangfusePromptProvider.get_prompt` issues exactly 1 remote `get_prompt(spec.langfuse_name)` call with zero 404 probes, falling back to `JsonPromptProvider` with the same `prompt_set` when offline or on error.
- **`AC-09` (Conveyor Symmetry — Synthesis, Judge & Critique):** `CresmoPipeline.execute` resolves `effective_prompt_set` onto `PipelineExecutionContext.prompt_set` and propagates it symmetrically to `StageConfig.build_transform_prompt`, `EvaluationContext.prompt_set` -> `evaluate_prompt_judge`, and `LlmCritiqueSynthesisPort.synthesize` -> `LlmCritiqueAdapter`.
- **`AC-10` (OTel & Langfuse Telemetry Linking):** `SessionTelemetrySpec.prompt_set` emits `cresmo.pipeline.prompt_set`, trace tag `prompt_set:<slug>`, and propagated metadata `prompt_set`; stage spans emit `cresmo.stage.prompt_set` (zero Prometheus label cardinality expansion); generation spans emit `langfuse.observation.prompt.name` and `langfuse.observation.prompt.version` when present.
- **`AC-11` (`cresmo seed-prompts` Scope):** `seed-prompts` seeds `catalog.iter_seedable_specs(prompt_set=...)` (20 `default` prompts + explicitly overridden overlay specs only) with tag `set:<prompt_set>` and config `prompt_set`.
- **`AC-12` (`calibrate_judges.py --prompt-set` Isolation):** `run_calibration_suite` / `run_stage_calibration` / `calibrate_judges.py` accept `prompt_set`, hashing `prompt_lookup` per `prompt_set` and propagating `EvaluationContext.prompt_set`.

---

## 2. Boundary Conditions & Test Strategy

- **Unit Tests (`tests/cresmo/unit/`):**
  - Domain: `PromptSetId` valid/invalid slugs, case/whitespace normalization, `ChatPrompt` provenance validation, `resolve_channel_classification` precedence (`category_override`, `"uncategorized"`, URL/handle lookup, unknown fallback).
  - Infrastructure: `PromptCatalog` sparse turn/metadata inheritance, `skills: []` vs `skills: None`, identity check `catalog.resolve(k, overlay) is catalog.resolve(k, default)` for inherited keys, orphan/no-op/skill errors, `JsonPromptProvider`, `LangfusePromptProvider` single-fetch zero-404 & version capture, `JsonTaxonomyCatalogAdapter`.
  - Application & Bootstrap: `CresmoPipeline` taxonomy-to-`prompt_set` wiring, `PipelineStageRunner` synthesis+judge+critique symmetry, `validate_taxonomy_prompt_sets` fail-fast vs implicit fallback, `build_genai_attributes` / `session_mapper` prompt attributes.
  - Presentation & Evals: `seed_prompts --prompt-set`, `check_config` explicit taxonomy validation, `calibrate_judges` `--prompt-set` `config_hash` isolation.
- **Quality Gates:** `ruff check .`, `ruff format --check .`, `mypy src tests evals` (`--strict`), full `pytest`, and `mutmut` (**0 surviving mutants** in modified domain/catalog modules).
