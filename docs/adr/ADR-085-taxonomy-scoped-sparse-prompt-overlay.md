# ADR-085: Taxonomy-Scoped Sparse Hierarchical Prompt Overlay

| Field | Value |
| :--- | :--- |
| **Status** | Accepted |
| **Date** | 2026-12-03 |
| **Authors** | Lead Architect (Fausto Stangler), Systems Architect (Doctor Stangler Committee) |
| **Scope** | Cresmo Bounded Context — Domain Value Objects & Taxonomy, Application Ports & Conveyor Pipeline, Infrastructure Prompt Catalog & Langfuse/Telemetry Adapters, Bootstrap Cross-Validation, Presentation CLI, Evals Calibration |
| **Refines** | ADR-052, ADR-071, ADR-080 |
| **Aligns With** | ADR-001, ADR-010, ADR-017, ADR-031, ADR-036, ADR-065, ADR-070, ADR-076 |

---

## 1. Context

Cresmo processes channels across heterogeneous knowledge domains (`politics_br`, `geopolitics`, `tech_ai`, `finance`, `engineering`, `architecture`, `history`, `philosophy`, `health`, `entertainment`) defined in `src/cresmo/infrastructure/resources/taxonomy.json`. Previously:

1. **Flat Prompt Catalog & Single Namespace:** `PromptCatalog` loaded a single global map `PromptKey -> PromptSpec` from `prompts.json` and `resources/prompts/<key>/{system,user}.md`, syncing every prompt to a flat Langfuse name (`cresmo-<stage>`). Customizing persona, epistemic rules, or judge rubrics per channel taxonomy was impossible without proliferating `PromptKey` enum members (`FLUID_PROSE_TECH_AI`, etc.) and exploding `StageRegistry` and `PROMPT_VARIABLE_SCHEMAS`.
2. **Duplication Risk Across Taxonomies:** Most stage overrides only need to customize `system.md`, `skills`, or `description` while reusing `user.md` (`{{raw_text}}`, `{{draft_section}}`) or inheriting untouched stages (`critique_synthesis`, `raw_index_*`, `atomic_*`) from `default`.
3. **Remote 404 & Probe Overhead Risk:** Speculative probing of `<prompt_set>/cresmo-<stage>` in Langfuse v4 followed by fallback to `default` would generate avoidable HTTP 404s, latency overhead, and negative-cache complexity.
4. **Silent Frontmatter `"uncategorized"` Trap:** `TranscriptVaultHandler` persists `channel_category: "uncategorized"` when a channel lacked a category at ingestion time. Treating `"uncategorized"` as an explicit override would block future `taxonomy.json` updates from classifying existing raw files.

---

## 2. Decision

We will introduce a **Sparse Hierarchical Prompt Overlay** scoped by `PromptSetId` across `PromptCatalog` and `PromptProviderPort`, keeping `PromptKey` intact and resolving channel taxonomy deterministically at pipeline entry, because domain stage mechanics (`StageRegistry`, `JudgeCriterion`, `PROMPT_VARIABLE_SCHEMAS`) remain invariant across taxonomies while prompt tone, skills, and rubrics vary sparsely with zero domain explosion and zero Langfuse 404 probes.

### 2.1 Domain Primitives (`Zero Domain Explosion`)

1. **`PromptKey` Remains Unchanged:** All 20 canonical `PromptKey` enum members stay invariant (Open-Closed Principle).
2. **`PromptSetId` Value Object (`domain/value_objects/prompt.py`):** Immutable, self-validating slug enforcing `^[a-z0-9][a-z0-9_-]{0,63}$` (`DEFAULT_PROMPT_SET_SLUG = "default"`), preventing directory traversal and malformed Langfuse virtual folder paths.
3. **`ChatPrompt` Provenance (`domain/value_objects/prompt.py`):** Carries optional `prompt_name: str | None = None` and `prompt_version: int | None = None` (validated `>= 1` when present), preserved across multi-pass `<draft>` and closed-loop `critique` appends in `StageConfig.build_transform_prompt`.
4. **`TaxonomyDomainEntry` & `ChannelClassification` (`domain/taxonomy.py`):** Pure domain Value Objects encapsulating `(domain, volatility, prompt_set, has_explicit_prompt_set)` and deterministic precedence:
   - Explicit non-empty `Channel.category` (excluding `"uncategorized"`) -> `catalog[category]` if registered, else ad-hoc `ChannelClassification` with safe `PromptSetId.try_from_string_or_default(category)` and `has_explicit_prompt_set=False`.
   - Otherwise `classify(Channel.name)` against `taxonomy.json` entries (where omitted `prompt_set` defaults to the taxonomy domain slug with `has_explicit_prompt_set=False`, and explicit `prompt_set` sets `has_explicit_prompt_set=True` to allow flexible grouping such as `politics_br` + `geopolitics` -> `current_affairs`).
   - Otherwise `DEFAULT_CHANNEL_CLASSIFICATION` (`uncategorized`, `volatile`, `default`).

### 2.2 Sparse Pre-Merged `PromptCatalog` & 1:1 Mirrored Resources

1. **Filesystem & Manifest Layout:**
   - Templates live under `src/cresmo/infrastructure/resources/prompts/<prompt_set>/<key>/{system,user}.md` (the 20 canonical templates move to `prompts/default/<key>/`).
   - `src/cresmo/infrastructure/resources/prompts.json` wraps sets under `{"sets": {"default": {...}, "<prompt_set>": {...}}}`.
   - In non-`default` overlay entries (`OverlayPromptManifestEntry`, `extra="forbid"`), `description`, `skills`, `langfuse_slug`, `system.md`, and `user.md` are all optional. `skills: null` (omitted) inherits `default`'s skills; `skills: []` explicitly clears skills.
2. **Pre-Merged In-Memory Matrix & Zero-404 Identity Sharing:**
   - `PromptCatalog` pre-merges `(PromptSetId, PromptKey) -> PromptSpec` at load time.
   - Overridden keys construct a `PromptSpec` with `prompt_set=<set_id>` and `langfuse_name="<set_id>/<base_slug>"`.
   - Omitted (inherited) keys bind directly to the **exact `default` `PromptSpec` object** (`spec.prompt_set == DEFAULT_PROMPT_SET_ID`, `spec.langfuse_name == "default/<base_slug>"`).
   - Because remote lookup uses `catalog.resolve(key, prompt_set).langfuse_name`, inherited prompts fetch `"default/<base_slug>"` in **1 exact Langfuse GET with zero 404 probes**.
3. **Fail-Fast Catalog & Boot Validation:**
   - `load_prompt_catalog` enforces bijection on `sets.default`, rejects orphan folders/unknown files, rejects no-op overlay entries (entries changing neither `.md` turns nor manifest metadata), and validates `{{skill_block}}`/`{{<skill>}}` placeholders **post-merge**.
   - `validate_taxonomy_prompt_sets(taxonomy_port, catalog)` runs in `build_pipeline` and `cresmo check-config`: implicit slugs without an overlay silently fall back to `"default"`, whereas an **explicit** `prompt_set` in `taxonomy.json` missing from `PromptCatalog` fails fast with `TaxonomyCatalogError`.

### 2.3 Conveyor Symmetry (`Synthesis` + `Judge` + `Critique`)

1. `PromptProviderPort.get_prompt(key, *, prompt_set=DEFAULT_PROMPT_SET_ID, **context)` and `PromptProviderPort.resolve_prompt_set(prompt_set)` scope prompt resolution without polluting Mustache `**context` variables.
2. `CresmoPipeline.execute` resolves `ChannelClassification` once, projects `effective_prompt_set = prompt_provider.resolve_prompt_set(classification.prompt_set)` onto `PipelineExecutionContext.prompt_set`, and backfills `Channel.category` when previously empty or `"uncategorized"`.
3. `StageConfig.build_transform_prompt`, `EvaluationContext.prompt_set` -> `evaluate_prompt_judge`, and `LlmCritiqueSynthesisPort.synthesize(..., prompt_set=...)` -> `LlmCritiqueAdapter` all propagate `context.prompt_set` symmetrically.

### 2.4 Langfuse Ingestion Strategy & Observability

1. **Virtual Folders (100% Symmetric):** Every prompt in Langfuse v4 uses `<prompt_set>/<base_slug>` (e.g., `default/cresmo-fluid-prose`, `default/cresmo-mocs-reconciliation`, `tech_ai/cresmo-gap-filler`).
2. **Trace & Span Taxonomy:**
   - Root trace (`SessionTelemetrySpec.prompt_set` -> `session_mapper.py`) records `cresmo.pipeline.prompt_set`, adds tag `prompt_set:<slug>` to `langfuse.trace.tags`, and propagates `prompt_set` via `langfuse.propagate_attributes` metadata (`<= 200` chars).
   - Stage spans (`stage_telemetry.py`) attach `cresmo.stage.prompt_set` (Prometheus OTLP metrics intentionally exclude `prompt_set` labels to preserve low cardinality per `ADR-076`).
   - LLM `GENERATION` spans (`telemetry/genai.py` across `GeminiLlmSynthesisAdapter`, `OllamaLlmSynthesisAdapter`, `GeminiWebLlmSynthesisAdapter`) emit `langfuse.observation.prompt.name` and `langfuse.observation.prompt.version` from `ChatPrompt`.
3. **Seeding (`cresmo seed-prompts`):** Supports optional `--prompt-set`. Publishes `catalog.iter_seedable_specs()`, which emits all 20 `default` prompts plus **only** explicitly overridden `(prompt_set, key)` specs with tag `set:<prompt_set>` and config `{"git_sha", "version", "prompt_set"}`.

### 2.5 Eval Matrix (`evals/calibrate_judges.py`)

| Dimension / Harness | Method | Threshold / Metric | Dataset Source | Blocking Policy |
| :--- | :--- | :--- | :--- | :--- |
| **Judge Calibration (`--prompt-set`)** | Zero-fallback `build_llm_judge_adapter` with `EvaluationContext(prompt_set=...)` and `prompt_lookup` scoped to `catalog.resolve(key, prompt_set)` | Accuracy, d', F1, False Accept Rate (`CalibrationThresholds`) | `evals/datasets/*_golden_set.json` & `seeds/` | Isolated `config_hash` per `prompt_set`; exits non-zero on `outcome.has_errors` |
| **Conveyor Quality Gate** | `LlmJudgePort` resolving `judge_<stage>` under `context.prompt_set` | `llm_judge.pass_threshold` (`0.9` default) | Production / Golden Sets | Controlled by `llm_judge.blocking` |

---

## 3. Bounded Context & Hexagonal Purity Compliance

- **Bounded Context:** Strictly scoped to `cresmo` (zero cross-context persistence or `identity`/`shared_kernel` modifications).
- **Hexagonal Purity:** `PromptSetId`, `ChannelClassification`, and `TaxonomyDomainEntry` are pure Python frozen dataclasses with zero framework imports; `Application` only depends on `PromptProviderPort`, `ChannelTaxonomyPort`, and `LlmCritiqueSynthesisPort`.

---

## 4. Alternatives Considered

1. **Asymmetric Langfuse Names (`cresmo-<stage>` for `default`, `<prompt_set>/cresmo-<stage>` for overlays):** Rejected; creates two naming conventions and mixes root-level prompts with virtual folders in Langfuse UI.
2. **Require Full `{system,user}.md` Pairs per Overlay:** Rejected; forces copying identical `user.md` template contracts across every taxonomy (DRY violation).
3. **Speculative Remote Probe + 404 Negative Cache in `LangfusePromptProvider`:** Rejected; emits noisy HTTP 404 errors on Langfuse, adds mutable cache state, and breaks local-to-remote manifest determinism.

---

## 5. Consequences

- **Positive:** Zero `PromptKey` explosion; DRY sparse per-turn/per-field inheritance; zero Langfuse 404s; full `Synthesis` + `Judge` + `Critique` parity; explicit boot-time fail-fast validation; clean Langfuse virtual folder hierarchy and OTel prompt-version linking.
- **Breaking / Migration:** Existing local prompt directory `src/cresmo/infrastructure/resources/prompts/<key>/` moves to `prompts/default/<key>/`, `prompts.json` nests under `{"sets": {"default": ...}}`, and Langfuse prompt names gain the `<prompt_set>/` virtual folder prefix (`default/cresmo-*`), requiring `cresmo seed-prompts` re-sync against Langfuse.
