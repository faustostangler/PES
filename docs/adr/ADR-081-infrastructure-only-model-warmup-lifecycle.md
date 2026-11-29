# ADR-081: Infrastructure-Only Model Warmup Lifecycle (`Warmable` Protocol)

| Field | Value |
| :--- | :--- |
| **Status** | Accepted |
| **Date** | 2026-11-29 |
| **Authors** | Lead Architect (Fausto Stangler), Systems Architect (Doctor Stangler Committee) |
| **Scope** | Cresmo Bounded Context — Application Ports & Pipeline/Use Cases, Infrastructure `llm_providers`/`llm_synthesis`/`llm_judge`, Bootstrap Composition, Presentation Commands |
| **Refines** | ADR-079, ADR-080 |
| **Aligns With** | ADR-001, ADR-010, ADR-029, ADR-031, ADR-074, ADR-076 |

---

## 1. Context & Architectural Problem

An audit of `LlmSynthesisPort` (`application/ports/llm_synthesis_port.py`) and `LlmJudgePort` (`application/ports/llm_judge_port.py`) identified an infrastructure leaky abstraction:

1. **VRAM Preloading Leaked into Business Ports:** `LlmSynthesisPort` exposed `warmup(self) -> None`, solely to allow `OllamaLlmSynthesisAdapter` to dispatch a background HTTP preload against `/api/generate` while media/transcript preparation proceeded concurrently. Cloud providers (`GeminiLlmSynthesisAdapter`, `GeminiWebLlmSynthesisAdapter`) and mocks implemented it as a silent no-op.
2. **Boilerplate Propagation Across 8+ Modules:** Having `warmup()` on `LlmSynthesisPort` forced `LlmCritiqueSynthesisPort`, `FallbackLlmSynthesisAdapter`, `MetricsLlmSynthesisDecorator`, `LlmCritiqueAdapter`, `PipelineStageRunner`, `CresmoPipeline`, `RunSynthesisUseCase`, and `SyncChannelUseCase` to carry forwarding/lifecycle plumbing that belongs strictly to infrastructure runtime optimization.
3. **Asymmetry Across Roles:** `LlmJudgePort` intentionally lacked `warmup()` because quality judgment should stay pure (`evaluate(context) -> JudgeEvaluation`). Replicating `warmup()` onto `LlmJudgePort` would duplicate the leak across 5+ judge decorators/adapters, whereas removing it from business ports keeps both ports pure while enabling primary-only preloading for `OllamaLlmJudgeAdapter` when configured as primary (`CRESMO_LLM_JUDGE__PROVIDERS="ollama,gemini"`).

---

## 2. Decision

We will **remove `warmup()` from all Application Ports, decorators, and Application Use Cases/Orchestrators** and manage local model preloading strictly as an **infrastructure lifecycle concern**:

1. **Pure Business Ports (Zero Warmup Leak):**
   - `LlmSynthesisPort` exposes solely `synthesize(...)`.
   - `LlmJudgePort` exposes solely `evaluate(context)`.
   - `LlmCritiqueSynthesisPort` exposes solely `synthesize(evaluation, stage_name)`.
   - `FallbackLlmSynthesisAdapter`, `MetricsLlmSynthesisDecorator`, `LlmCritiqueAdapter`, `PipelineStageRunner`, `CresmoPipeline`, `RunSynthesisUseCase`, and `SyncChannelUseCase` carry zero `warmup()` methods or dispatch hooks.
2. **Infrastructure `Warmable` Protocol (`infrastructure/adapters/llm_providers/warmup.py`):**
   - Define `@runtime_checkable class Warmable(Protocol)` with `def warmup(self) -> None: ...`.
   - Define `unwrap_primary_adapter(adapter: object) -> object` inspecting composite fallback chains (`providers[0]`) and decorator wrappers (`_inner`, `_inner_judge`) with cycle protection.
   - Define `warmup_primary_adapter(adapter: object) -> bool` triggering `.warmup()` **exclusively on the unwrapped primary provider (`[0]`)** when `isinstance(primary, Warmable)`, never warming fallback providers (`[1..]`).
3. **Symmetric Ollama Preload (`OllamaLlmSynthesisAdapter` & `OllamaLlmJudgeAdapter`):**
   - Both `OllamaLlmSynthesisAdapter` and `OllamaLlmJudgeAdapter` satisfy `Warmable` via `warmup()`, spawning an idempotent background daemon thread posting `{"model": ..., "keep_alive": ...}` to `/api/generate`.
   - `build_llm_judge_adapter` wires `keep_alive` and `warmup_timeout_seconds` from `settings.llm_providers.ollama` into `OllamaLlmJudgeAdapter`.
4. **Bootstrap Lifecycle Trigger:**
   - `build_pipeline(..., enable_warmup: bool = False)` (plus `build_run_synthesis_use_case`, `build_sync_channel_use_case`, `build_sync_batch_use_case`) keeps `enable_warmup=False` by default so unit tests and dry runs remain side-effect free.
   - Presentation commands (`run`, `sync` when `not dry_run`; `worker` always) pass `enable_warmup=True` to bootstrap builders, warming primary synthesis and primary judge adapters when `Warmable`.
5. **Zero Legacy Shims (ADR-010 / ADR-076):** Removed `warmup()` methods on ports, decorators, and pipeline orchestrators are deleted outright with no compatibility shims.

---

## 3. Observability, Security & Test Strategy

- **Observability / Langfuse / Evals:** No changes to Langfuse trace taxonomy (`trace_id`, `session_id`, `user_id`), OTLP metric series, prompt tracking, or eval matrices (`evals/`). Background judge warmup logs failures cleanly via `structlog` warnings and stays non-fatal unless actual inference later fails.
- **LGPD / Security:** `/api/generate` preload payloads carry only `model` and `keep_alive` settings (zero transcripts, prompts, or PII).
- **Test & Mutation Strategy:**
  - Verify hexagonal purity invariants (zero `warmup` attributes on Application Ports, decorators, `PipelineStageRunner`, `CresmoPipeline`).
  - Verify `unwrap_primary_adapter`, `warmup_primary_adapter` (primary-only, non-`Warmable`, multi-layer decorator unwrapping, cycle guard), `OllamaLlmJudgeAdapter.warmup()` thread idempotency and error resilience, and `build_pipeline(enable_warmup=True/False)` with `mutmut` targeting **0 surviving mutants** on `warmup.py` and `ollama_judge.py`.

---

## 4. Alternatives Considered

1. **Add `warmup()` symmetrically to `LlmJudgePort` and all judge decorators:** Rejected; propagates an Ollama-specific runtime concern across pure Application Ports, decorators, and orchestrators.
2. **Auto-dispatch warmup inside `Ollama*Adapter.__init__`:** Rejected; violates lazy/side-effect-free construction invariants in `build_pipeline()` for dry-run inspection, tests, and fallback-only instances (`providers=("gemini", "ollama")`).
3. **Introduce a separate `WarmupPort` ABC in `application/ports/`:** Rejected; Application Use Cases have no domain reason to orchestrate GPU/VRAM preloading when Bootstrap already knows whether a live non-dry-run pipeline is being constructed.

---

## 5. Consequences

- **Positive:** Pure Interface Segregation on `LlmSynthesisPort`, `LlmJudgePort`, and `LlmCritiqueSynthesisPort`; removal of forwarding boilerplate across 9 files; automatic primary-only warmup support for both `OllamaLlmSynthesisAdapter` and `OllamaLlmJudgeAdapter`.
- **Trade-offs / Breaking:** Callers expecting `pipeline.warmup()`, `stage_runner.warmup()`, or `llm_synthesis_port.warmup()` are removed per ADR-010; non-dry-run production entrypoints opt into `enable_warmup=True` at bootstrap wiring time.
