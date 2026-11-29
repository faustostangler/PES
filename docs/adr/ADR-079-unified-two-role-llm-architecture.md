# ADR-079: Unified Two-Role LLM Architecture, Configurable Provider Chains, Symmetric Decorators & Naming Hygiene

| Field | Value |
| :--- | :--- |
| **Status** | Accepted |
| **Date** | 2026-11-26 |
| **Authors** | Lead Architect (Fausto Stangler), Systems Architect (Doctor Stangler Committee) |
| **Scope** | Cresmo Bounded Context — Domain, Application, Infrastructure, Bootstrap, Presentation, Evals, Packaging |
| **Refines** | ADR-019, ADR-029, ADR-031, ADR-074, ADR-076, ADR-077 |
| **Aligns With** | ADR-010, ADR-061, ADR-064, ADR-065, ADR-066, ADR-070 |

---

## 1. Context & Architectural Audit

A full architectural audit of Cresmo's generative and evaluative LLM subsystems revealed structural drift, provider coupling, duplicated factories, asymmetric observability, and naming inconsistencies across layers:

1. **Fragmented Four-Role Illusion vs. Two True LLM Roles:** Although the codebase wired four separate factories/constructs (`build_gemini_synthesis_adapter`, `build_indexing_adapter`, inline `OllamaCritiqueAdapter`, and `build_llm_judge_adapter`), generative synthesis, raw conceptual indexing, and critique synthesis all share the identical text-to-text contract (`LlmSynthesisPort`, formerly `LLMTransformationPort`), while quality evaluation shares `LlmJudgePort`. (`TextEmbeddingPort` remains intentionally decoupled under Interface Segregation Principle for Tier 2 semantic saturation per ADR-066.)
2. **Hardcoded Provider Routing & Misleading Flags:**
   - `build_gemini_synthesis_adapter` hardcoded Google Gemini for main pipeline synthesis with zero configuration switch for local Ollama or browser-based Gemini Web.
   - `LlmSettings.indexing_provider` split conceptual indexing config from synthesis config, while `web_index: bool` meant *"use Gemini API instead of Ollama"* rather than web browser automation.
   - `PreflightHealthChecker` unconditionally required `GEMINI_API_KEY`, blocking pure Ollama or Gemini Web runs.
3. **Asymmetric Fallback Topology:** `ResilientCompositeJudgeAdapter` only supported a hardcoded 2-slot `(primary, fallback)` pair activated when `judge.provider != "ollama"`, whereas synthesis adapters had no provider-level failover chain at all.
4. **Provider-Coupled & Inconsistent Naming:**
   - Mixed casing and asymmetric role names: `LLMTransformationPort.transform(...)`, `GeminiLLMAdapter`, `OllamaLLMAdapter`, `MetricsLLMTransformationDecorator`, `MockLLMAdapter` vs. `LlmJudgePort.evaluate(...)`, `LlmSettings`.
   - `OllamaCritiqueAdapter` and `PromptKey.OLLAMA_CRITIQUE` encoded a concrete vendor in their names even though they accept any `LlmSynthesisPort`, and `composition.py` instantiated `OllamaCritiqueAdapter` inline without a factory.
   - Five inconsistent parameter/field names for the same port (`synthesis_adapter`, `llm_transformation_port`, `llm_synthesis_port`, `llm_indexing_port`, `llm_port`).
5. **Observability Asymmetry:** `LlmSynthesisPort` emitted Prometheus/OTLP latency via `MetricsLLMTransformationDecorator`, whereas `LlmJudgePort` had `TelemetryJudgeDecorator` (Langfuse scores) and `MechanicalPreflightJudgeDecorator` but no `MetricsLlmJudgeDecorator` / `MetricName.JUDGE_REQUEST_DURATION`.

---

## 2. Decision

We unify Cresmo's LLM architecture around **two canonical LLM roles** — **Synthesis** (`LlmSynthesisPort.synthesize(...)` in `ports/synthesis.py`) and **Judge** (`LlmJudgePort.evaluate(...)` in `ports/llm_judge_port.py`) — with ordered, configurable **provider chains** injected at each composition boundary, keeping `TextEmbeddingPort` decoupled for semantic saturation:

### 2.1 Two Canonical LLM Roles & Supported Providers
1. **Synthesis Role (`LlmSynthesisPort`):** Serves pipeline stage generation, raw transcript indexing, and critique synthesis via `synthesize(...)`.
   - Supported providers (`SynthesisProviderName`): `"gemini"`, `"ollama"`, `"geminiweb"`.
   - Any provider can serve as primary or fallback in any configured order via `LlmSettings.providers` (default: `("gemini",)`), and every factory/composition call site can inject an explicit `providers` override directly (eliminating `indexing_provider` and `web_index: bool`).
2. **Judge Role (`LlmJudgePort`):** Serves automated stage and calibration quality gates via `evaluate(...)`.
   - Supported providers (`JudgeProviderName`): `"gemini"`, `"ollama"`, `"typesafe"`.
   - Any provider can serve as primary or fallback in any configured order via `JudgeSettings.providers` (default: `("gemini", "ollama")`), overridable per injection via `providers`.
3. **Embeddings Role (`TextEmbeddingPort`, Unchanged):** Remains segregated for Tier 2 cosine similarity in `HybridEpistemicSaturationService` (`"gemini"`, `"ollama"`, `"tfidf"`).

### 2.2 Universal Chain Failover & Optional Playwright Adapter
1. **`FallbackLlmSynthesisAdapter` (`adapters/llm/fallback_adapter.py`):** Iterates an ordered non-empty sequence of `LlmSynthesisPort` adapters, failing over on any exception and re-raising the final error if all providers fail. `warmup()` warms only the primary provider (`providers[0]`).
2. **`FallbackLlmJudgeAdapter` (`adapters/judges/fallback_judge.py`):** Replaces `ResilientCompositeJudgeAdapter` (deleted per ADR-010), supporting N-provider ordered failover across any combination of `gemini`, `ollama`, and `typesafe`.
3. **`GeminiWebLlmAdapter` (`adapters/llm/gemini_web_adapter.py`) & `GeminiWebSettings`:** Implements `LlmSynthesisPort` using a `GeminiWebSessionProtocol` backed by lazy-imported `playwright.sync_api` persistent Chromium/Chrome contexts (`headless`, `user_data_dir`, `url`, `timeout_seconds`, `keep_thread`, `browser_channel`) and `TelemetryPort` generation spans. `playwright` is isolated under `[project.optional-dependencies] web` in `pyproject.toml`; missing installation raises an actionable `LLMInfrastructureError`.

### 2.3 Symmetric Observability & Conditional Preflight
1. **Concrete Adapter Telemetry Preservation:** `GeminiLlmAdapter`, `OllamaLlmAdapter`, and `GeminiWebLlmAdapter` retain direct `TelemetryPort` generation spans so real provider token counts (`prompt_token_count`, `candidates_token_count`, `thoughts_token_count`, `prompt_eval_count`, `eval_count`) and internal model-failover span names (`fallback=True/False`) remain intact per ADR-063/064/065/070.
2. **Symmetric OTLP Metrics Decorators:**
   - `MetricsLlmSynthesisDecorator` records `MetricName.LLM_REQUEST_DURATION` around each synthesis provider.
   - `MetricsLlmJudgeDecorator` (`adapters/judges/metrics_decorator.py`) records `MetricName.JUDGE_REQUEST_DURATION` (`cresmo_judge_request_duration_seconds`) around each judge provider.
   - `build_judge_adapter` stacks `TelemetryJudgeDecorator -> MechanicalPreflightJudgeDecorator -> FallbackLlmJudgeAdapter/single -> MetricsLlmJudgeDecorator(provider)`.
3. **Conditional Gemini Preflight:** `PreflightHealthChecker` accepts `require_gemini_api_key: bool = True`, which `build_preflight_checker` computes as `("gemini" in resolved.llm.providers) or ("gemini" in resolved.judge.providers)` so pure Ollama or Gemini Web runs pass preflight without a Gemini API key.

### 2.4 Canonical Naming Hygiene & Zero Legacy Shims (ADR-010)
1. **Uniform `Llm` Casing & `Synthesis` Role Symmetry:** Rename `LLMTransformationPort` (`ports/transformation.py`) -> `LlmSynthesisPort` (`ports/synthesis.py`), method `.transform(...)` -> `.synthesize(...)` (1:1 symmetry with `LlmJudgePort.evaluate(...)`), `GeminiLLMAdapter` -> `GeminiLlmAdapter`, `OllamaLLMAdapter` -> `OllamaLlmAdapter`, `MetricsLLMTransformationDecorator` -> `MetricsLlmSynthesisDecorator`, `FallbackLlmTransformationAdapter` -> `FallbackLlmSynthesisAdapter`, `MockLLMAdapter` -> `MockLlmAdapter`. Zero legacy shims or aliases retained per ADR-010.
2. **Provider-Agnostic Factories, Critique & Prompts:**
   - Replace `build_gemini_synthesis_adapter` and `build_indexing_adapter` with unified `build_synthesis_adapter`; rename `build_llm_judge_adapter` -> `build_judge_adapter`; extract `build_critique_adapter`.
   - Replace `OllamaCritiqueAdapter` (`ollama_critique_adapter.py`) with `LlmCritiqueAdapter` (`critique_adapter.py`) and rename `PromptKey.OLLAMA_CRITIQUE` -> `PromptKey.CRITIQUE_SYNTHESIS` across `PromptKey`, `prompts.json`, `prompts/critique_synthesis/`, `NoOpPromptProviderPort`, and `context_normalizer.py`.
3. **Standardized Port Parameter & CLI Flags:**
   - Standardize single-port constructor/field names across Application (`PipelineDependencies`, `PipelineStageRunner`, `IndexRawTranscriptsUseCase`, `LLMTranscriptDistiller`, `DiscoverAtomicInventoryUseCase`, `SynthesizeAtomicBatchUseCase`, `ReconcileMocsUseCase`) to `llm_port`.
   - Remove `--web-index` / `web_index: bool` across CLI, `RunSynthesisRequest`, `composition.py`, and `use_case_factory.py`, replacing it with explicit `--llm-provider` (`synthesis_providers`) and `--judge-provider` (`judge_providers`) overrides.

---

## 3. ADR Lineage Review

- **Refines `ADR-019`:** Normalizes role/acronym casing (`LlmSynthesisPort.synthesize(...)`) and unifies `llm_port` parameter naming across use cases.
- **Refines `ADR-029`:** Replaces singular `judge.provider` and 2-slot `ResilientCompositeJudgeAdapter` with ordered `judge.providers` chain, `FallbackLlmJudgeAdapter`, and `MetricsLlmJudgeDecorator`.
- **Refines `ADR-031`:** Replaces provider-coupled `OllamaCritiqueAdapter` / `PromptKey.OLLAMA_CRITIQUE` with `LlmCritiqueAdapter` / `PromptKey.CRITIQUE_SYNTHESIS` wired via `build_critique_adapter`.
- **Refines `ADR-074`:** Removes `LlmSettings.indexing_provider` and `JudgeSettings.provider`; adds `LlmSettings.providers`, `LlmSettings.geminiweb`, `JudgeSettings.providers`, and `JudgeOllamaSettings` (`judge.ollama.model`, mirroring `JudgeGeminiSettings` so Ollama synthesis and Ollama judge models can differ independently while sharing `llm.ollama.base_url` and `llm.ollama.timeout_seconds`).
- **Aligns with `ADR-010`, `ADR-076`, `ADR-077`:** Enforces zero transitional shims or deprecated aliases (`LLMTransformationPort`, `LlmTransformationPort`, `.transform()`).

---

## 4. Alternatives Considered

1. **Keep `indexing_providers` separate from `synthesis_providers` in `LlmSettings`:** Rejected; both roles consume the exact same `LlmSynthesisPort`, and callers needing a distinct provider inject `providers=(...)` directly into `build_synthesis_adapter` or `build_index_raw_use_case`.
2. **Move `TelemetryPort` spans out of concrete LLM adapters into a generic decorator:** Rejected; would lose real provider token usage metadata and internal model-failover span differentiation (`cresmo.{stage}.generate` vs. `generate_fallback`).
3. **Add `playwright` to base `[project].dependencies`:** Rejected; browser binaries and Playwright runtime are optional and must not bloat core API/worker/Docker images.

---

## 5. Consequences

- **Positive:** Complete decoupling of Synthesis and Judge roles from specific vendors; any provider (`gemini`, `ollama`, `geminiweb`, `typesafe`) can be primary or fallback; symmetric OTLP metrics; pure local/web runs without Gemini API keys; clean, consistent Ubiquitous Language.
- **Neutral / Trade-offs:** Environment variables `CRESMO_LLM__INDEXING_PROVIDER` and `CRESMO_JUDGE__PROVIDER` and CLI flag `--web-index` are removed in favor of `CRESMO_LLM__PROVIDERS`, `CRESMO_JUDGE__PROVIDERS`, `--llm-provider`, and `--judge-provider`. Remote Langfuse prompt `cresmo-ollama-critique` should be seeded as `cresmo-critique-synthesis` via `cresmo seed-prompts`.
