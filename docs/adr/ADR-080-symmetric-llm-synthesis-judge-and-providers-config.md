# ADR-080: Symmetric `LlmSynthesis` ↔ `LlmJudge` Architecture & `LlmProvidersSettings` Decoupling

| Field | Value |
| :--- | :--- |
| **Status** | Accepted |
| **Date** | 2026-11-28 |
| **Authors** | Lead Architect (Fausto Stangler), Systems Architect (Doctor Stangler Committee) |
| **Scope** | Cresmo Bounded Context — Application Ports & Pipeline, Infrastructure Config & Adapters, Bootstrap Factories, Presentation CLI, Evals, Packaging |
| **Refines** | ADR-074, ADR-076, ADR-077, ADR-079 |
| **Aligns With** | ADR-010, ADR-029, ADR-031, ADR-064, ADR-065, ADR-066, ADR-070 |

---

## 1. Context & Architectural Audit

While ADR-079 unified Cresmo's generative and evaluative LLM subsystems around two cognitive roles (`LlmSynthesisPort` and `LlmJudgePort`), an architectural symmetry and configuration audit revealed remaining structural coupling and naming asymmetry:

1. **Vendor Credential Coupling Inside `LlmSettings` & `JudgeSettings`:**
   - `settings.llm` (`LlmSettings`) mixed shared vendor connection/credential settings (`gemini.api_keys`, `gemini.fallback_model`, `gemini.max_output_tokens`, `gemini.timeout_seconds`, `ollama.base_url`, `ollama.timeout_seconds`, `ollama.warmup_timeout_seconds`, `ollama.keep_alive`, `geminiweb.*`) with synthesis-role decisions (`providers`, `gemini.model`, `gemini.thinking_level`, `ollama.model`, `ollama.num_predict`, `ollama.indexing_temperature`).
   - Consequently, `judge_factory.py` and `build_embedding_adapter` had to reach into `settings.llm.gemini` and `settings.llm.ollama`, creating hidden cross-role dependencies, while `typesafe.api_key` and `typesafe.base_url` lived inside `JudgeSettings` rather than a shared provider registry.
2. **Asymmetric Naming Across Ports, Metrics, Adapters, Factories, Parameters & CLI Flags:**
   - Port file `ports/synthesis.py` vs. `ports/llm_judge_port.py`.
   - Metric enums/series `LLM_REQUEST_DURATION` (`cresmo_llm_request_duration_seconds`) vs. `JUDGE_REQUEST_DURATION` (`cresmo_judge_request_duration_seconds`).
   - Adapter directories `adapters/llm/` vs. `adapters/judges/`, and concrete class names `GeminiLlmAdapter` / `GeminiJudgeAdapter`, `MechanicalPreflightJudgeDecorator` / `TelemetryJudgeDecorator`, `fallback_adapter.py` / `fallback_judge.py`.
   - Bootstrap factories `adapter_factory.py` (mixing synthesis with media/vault/embeddings) & `judge_factory.py`.
   - Application parameters `llm_port` / `llm_judge` vs. `llm_synthesis_port` / `llm_judge_port`, and CLI flags `--llm-provider` / `--judge-provider` vs. `--llm-synthesis-provider` / `--llm-judge-provider`.
3. **Duplicated Preflight Check:** `adapter_factory.build_preflight_checker` duplicated the `require_gemini_api_key` assignment.

---

## 2. Decision

We will decouple shared LLM provider connection/credential configuration into `LlmProvidersSettings` (`settings.llm_providers`) and enforce **1:1 structural and naming symmetry** between the two cognitive roles — **`LlmSynthesis`** (`settings.llm_synthesis`) and **`LlmJudge`** (`settings.llm_judge`) — across every layer with **zero legacy shims** (ADR-010 / ADR-076), because role-specific model/chain decisions must remain independent of shared vendor endpoints and credentials, and symmetric Ubiquitous Language eliminates cognitive drift across Bounded Context boundaries.

### 2.1 Three-Way Configuration Separation (`CresmoSettings`)

`CresmoSettings` replaces `llm: LlmSettings` and `judge: JudgeSettings` with three cohesive, `frozen=True`, `extra="forbid"` configuration sub-trees:

1. **`llm_providers: LlmProvidersSettings`** (`infrastructure/config/llm_providers.py`, env prefix `CRESMO_LLM_PROVIDERS__*`):
   - `gemini_api: GeminiApiProviderSettings` (`api_keys`, `fallback_model`, `max_output_tokens`, `timeout_seconds`, `primary_api_key()`)
   - `ollama: OllamaProviderSettings` (`base_url`, `timeout_seconds`, `warmup_timeout_seconds`, `keep_alive`)
   - `gemini_web: GeminiWebProviderSettings` (`url`, `user_data_dir`, `headless`, `timeout_seconds`, `keep_thread`, `browser_channel`)
   - `typesafe: TypeSafeProviderSettings` (`api_key`, `base_url`)
2. **`llm_synthesis: LlmSynthesisSettings`** (`infrastructure/config/llm_synthesis.py`, env prefix `CRESMO_LLM_SYNTHESIS__*`):
   - `providers: tuple[LlmSynthesisProviderName, ...]` (default `("gemini_api",)`)
   - `gemini_api: LlmSynthesisGeminiApiSettings` (`model`, `thinking_level`)
   - `ollama: LlmSynthesisOllamaSettings` (`model`, `num_predict`, `indexing_temperature`)
3. **`llm_judge: LlmJudgeSettings`** (`infrastructure/config/llm_judge.py`, env prefix `CRESMO_LLM_JUDGE__*`):
   - `providers: tuple[LlmJudgeProviderName, ...]` (default `("gemini_api", "ollama")`)
   - `gemini_api: LlmJudgeGeminiApiSettings` (`model`, `thinking_level`)
   - `ollama: LlmJudgeOllamaSettings` (`model`)
   - `typesafe: LlmJudgeTypeSafeSettings` (`model`)
   - `blocking`, `max_attempts`, `pass_threshold`, `benchmark_models`
4. **`embeddings: EmbeddingSettings`** remains decoupled under ISP (`TextEmbeddingPort`), consuming vendor credentials/endpoints strictly from `settings.llm_providers` rather than `settings.llm_synthesis`.

### 2.2 Complete 1:1 `LlmSynthesis` ↔ `LlmJudge` Mirroring Matrix

| Layer | `LlmSynthesis` | `LlmJudge` | Replaced Legacy Symbol |
| :--- | :--- | :--- | :--- |
| **Port File** | `application/ports/llm_synthesis_port.py` | `application/ports/llm_judge_port.py` | `ports/synthesis.py` |
| **Port Class** | `LlmSynthesisPort` | `LlmJudgePort` | — |
| **Metric Enum** | `MetricName.LLM_SYNTHESIS_REQUEST_DURATION` | `MetricName.LLM_JUDGE_REQUEST_DURATION` | `LLM_REQUEST_DURATION`, `JUDGE_REQUEST_DURATION` |
| **Prometheus Series** | `cresmo_llm_synthesis_request_duration_seconds` | `cresmo_llm_judge_request_duration_seconds` | `cresmo_llm_request_duration_seconds`, `cresmo_judge_request_duration_seconds` |
| **Config Module** | `infrastructure/config/llm_synthesis.py` | `infrastructure/config/llm_judge.py` | `config/llm.py`, `config/judge.py` |
| **Config Root** | `settings.llm_synthesis` (`LlmSynthesisSettings`) | `settings.llm_judge` (`LlmJudgeSettings`) | `settings.llm`, `settings.judge` |
| **Shared Config** | `infrastructure/config/llm_providers.py` (`settings.llm_providers`) | *(shared)* | Mixed into `config/llm.py` & `config/judge.py` |
| **Provider Type** | `LlmSynthesisProviderName` | `LlmJudgeProviderName` | `SynthesisProviderName`, `JudgeProviderName` |
| **Adapter Package** | `infrastructure/adapters/llm_synthesis/` | `infrastructure/adapters/llm_judge/` | `adapters/llm/`, `adapters/judges/` |
| **Shared Adapters** | `infrastructure/adapters/llm_providers/` (`gemini_pool.py`, `gemini_common.py`) | *(shared)* | Mixed into `adapters/llm/` |
| **Concrete Adapters** | `GeminiLlmSynthesisAdapter`, `OllamaLlmSynthesisAdapter`, `GeminiWebLlmSynthesisAdapter` | `GeminiLlmJudgeAdapter`, `OllamaLlmJudgeAdapter`, `TypeSafeLlmJudgeAdapter` | `GeminiLlmAdapter`, `OllamaLlmAdapter`, `GeminiWebLlmAdapter`, `GeminiJudgeAdapter`, `OllamaJudgeAdapter`, `TypeSafeJudgeAdapter` |
| **Fallback Adapter** | `FallbackLlmSynthesisAdapter` (`fallback_synthesis.py`) | `FallbackLlmJudgeAdapter` (`fallback_judge.py`) | `fallback_adapter.py` |
| **Metrics Decorator** | `MetricsLlmSynthesisDecorator` (`metrics_decorator.py`) | `MetricsLlmJudgeDecorator` (`metrics_decorator.py`) | — |
| **Role Decorators** | `LlmCritiqueAdapter` (`critique_adapter.py`) | `MechanicalPreflightLlmJudgeDecorator` (`preflight_decorator.py`), `TelemetryLlmJudgeDecorator` (`telemetry_decorator.py`) | `MechanicalPreflightJudgeDecorator`, `TelemetryJudgeDecorator` |
| **Factory Module** | `bootstrap/factories/llm_synthesis_factory.py` | `bootstrap/factories/llm_judge_factory.py` | `adapter_factory.py` (synthesis), `judge_factory.py` |
| **Factory Functions** | `build_llm_synthesis_adapter`, `build_critique_adapter` | `build_llm_judge_adapter` | `build_synthesis_adapter`, `build_judge_adapter` |
| **App Parameter** | `llm_synthesis_port` | `llm_judge_port` | `llm_port`, `llm_judge` |
| **Bootstrap Override** | `llm_synthesis_providers` | `llm_judge_providers` | `synthesis_providers`, `judge_providers`, `providers` |
| **CLI Flags (`run`)** | `--llm-synthesis-provider` | `--llm-judge-provider` | `--llm-provider`, `--judge-provider` |
| **Test Doubles** | `MockLlmSynthesisAdapter`, `SmartMockLlmSynthesisAdapter` | *(mocks of `LlmJudgePort`)* | `MockLlmAdapter`, `SmartMockLlmAdapter` |

### 2.3 Langfuse Ingestion Strategy & Observability Preservation

1. **Trace Taxonomy & Spans:** Root `cresmo.pipeline` trace and child `cresmo.{stage_name}` spans propagate `trace_id`, `session_id`, and `user_id` via `contextvars` through `TelemetryPort` (ADR-065 / ADR-070).
2. **Concrete Synthesis Token Telemetry:** `GeminiLlmSynthesisAdapter`, `OllamaLlmSynthesisAdapter`, and `GeminiWebLlmSynthesisAdapter` retain direct `TelemetryPort` `GENERATION` spans (`cresmo.{stage}.generate[.pass_{N}]` / `generate_fallback`) preserving exact token counts and thinking metadata.
3. **Judge Score Telemetry:** `TelemetryLlmJudgeDecorator` wraps the judge chain in `build_llm_judge_adapter` to emit stage-namespaced criterion scores (`{stage_name}.{criterion}`) to Langfuse via `TelemetryPort.record_score`.
4. **Prompt Version Tracking:** `PromptProviderPort` (`LangfusePromptProvider` with `JsonPromptProvider` fallback) continues tracking `prompt_name` and `prompt_version` / label (`production`).
5. **Symmetric OTLP Latency Histograms:** `MetricsLlmSynthesisDecorator` records `MetricName.LLM_SYNTHESIS_REQUEST_DURATION` (`cresmo_llm_synthesis_request_duration_seconds`) and `MetricsLlmJudgeDecorator` records `MetricName.LLM_JUDGE_REQUEST_DURATION` (`cresmo_llm_judge_request_duration_seconds`).

### 2.4 Eval Matrix Compatibility

| Dimension / Harness | Method | Threshold / Metric | Dataset Source | Blocking Policy |
| :--- | :--- | :--- | :--- | :--- |
| **Stage Quality Gates (`fluid_prose`, `gap_filler`, `long_expander`, `wide_expander`)** | `LlmJudgePort` (`GeminiLlmJudgeAdapter` / `OllamaLlmJudgeAdapter` / `TypeSafeLlmJudgeAdapter`) + `MechanicalPreflightLlmJudgeDecorator` | `llm_judge.pass_threshold` (`0.9` default) | `evals/datasets/*_golden_set.json` & `seeds/` | Controlled by `llm_judge.blocking` (`False` warns & logs; `True` quarantines via `StageQuarantinedError`) |
| **Judge Calibration (`evals/calibrate_judges.py`)** | Zero-fallback isolated `build_llm_judge_adapter(..., enable_fallback=False)` | Accuracy, d', F1, False Accept Rate (`CalibrationThresholds`) | `evals/datasets/` | Exits non-zero if `outcome.has_errors` |
| **Generator Benchmark (`evals/benchmark_fluid_prose.py`)** | `GeminiLlmSynthesisAdapter` / `OllamaLlmSynthesisAdapter` evaluated by `build_llm_judge_adapter` | Per-criterion & overall pass rate | `evals/datasets/samples/` & `fluid_prose_golden_set.json` | Offline benchmark report generation |

---

## 3. Bounded Context & Domain Integrity Compliance

- **Bounded Context:** `cresmo` (Config, Ports, Application Pipeline/Use Cases, Infrastructure Adapters, Bootstrap, Presentation, Evals). Zero cross-context persistence violations (`identity` and `shared_kernel` untouched).
- **Hexagonal Purity:** Application layer (`ports/llm_synthesis_port.py`, `ports/llm_judge_port.py`, `pipeline/`, `use_cases/`) has zero infrastructure or vendor SDK imports.
- **Value Objects & Immutability:** All config models enforce `ConfigDict(frozen=True, extra="forbid")`; `StageExecutionPolicy` remains a pure domain Value Object translated from `CresmoSettings.to_stage_execution_policy()`.
- **LGPD / Security:** `api_keys` and `api_key` use Pydantic `SecretStr` and OTel span masking continues via `AnonymizerPort`.

---

## 4. Alternatives Considered

1. **Keep credentials inside `LlmSettings` and expose getter helpers to `judge_factory`:** Rejected; perpetuates cross-role coupling (`judge` depending on `llm` config) and fails to isolate shared TypeSafe credentials.
2. **Retain deprecated property aliases (`settings.llm`, `settings.judge`, `--llm-provider`, `MockLlmAdapter`) for one release:** Rejected; directly violates ADR-010 and ADR-076 zero-legacy-shim governance.
3. **Keep Prometheus series names `cresmo_llm_request_duration_seconds` / `cresmo_judge_request_duration_seconds` while renaming only Python enum members:** Rejected; asymmetric metric names break 1:1 Ubiquitous Language parity between `llm_synthesis` and `llm_judge`.

---

## 5. Consequences

- **Positive:** Complete separation of shared vendor connection/credentials (`llm_providers`) from role-specific provider chains and models (`llm_synthesis`, `llm_judge`); strict 1:1 structural symmetry across all layers; decoupled `embeddings` credential access; clean removal of duplicated preflight logic.
- **Breaking / Trade-offs:** Environment variables `CRESMO_LLM__*` and `CRESMO_JUDGE__*`, CLI flags `--llm-provider` and `--judge-provider`, and Prometheus metric series `cresmo_llm_request_duration_seconds` / `cresmo_judge_request_duration_seconds` are removed and replaced by `CRESMO_LLM_PROVIDERS__*`, `CRESMO_LLM_SYNTHESIS__*`, `CRESMO_LLM_JUDGE__*`, `--llm-synthesis-provider`, `--llm-judge-provider`, `cresmo_llm_synthesis_request_duration_seconds`, and `cresmo_llm_judge_request_duration_seconds`.
