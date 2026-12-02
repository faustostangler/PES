# ADR-084: Composition-Root Batch-Scoped Persistent Browser Session for Gemini Web

| Field | Value |
| :--- | :--- |
| **Status** | Proposed |
| **Date** | 2026-12-01 |
| **Authors** | Lead Architect (Fausto Stangler), Systems Architect (Doctor Stangler Committee) |
| **Scope** | Cresmo Bounded Context — Infrastructure `llm_synthesis/gemini_web_session.py`, Bootstrap `composition.py` / `factories/`, Presentation `commands/{run,sync,worker}.py` |
| **Refines** | ADR-079, ADR-080, ADR-081, ADR-082, ADR-083 |
| **Aligns With** | ADR-001, ADR-002, ADR-009, ADR-010, ADR-020, ADR-026, ADR-055, ADR-076 |

---

## 1. Context & Architectural Forces

Under `ADR-082`, `GeminiWebLlmSynthesisAdapter` eliminated leaked browser processes and `LlmSynthesisPort.close()` interface pollution by launching and closing `sync_playwright` + `launch_persistent_context` on every `synthesize(...)` call (`execute_web_turn`).

In multi-pass conveyor synthesis (`fluid_prose -> gap_filler -> long_expander -> wide_expander` plus directed critique/retries), a single media item triggers **15–25+ consecutive `synthesize(...)` calls**, and a batch of `N` sources triggers **`20N+` calls**:

1. **Severe Cold-Start & Desktop UX Thrashing:** Spawning and tearing down Chromium 20+ times per video adds ~2–4s cold boot + V8 Angular bundle parsing per pass and repeatedly flashes/steals window focus when `headless=False`.
2. **Hexagonal Purity Constraint (ADR-081):** Neither `LlmSynthesisPort` nor Application Use Cases (`RunSynthesisUseCase`, `SyncBatchUseCase`, `SyncChannelUseCase`, `CresmoPipeline`, `PipelineStageRunner`) may know about browser sessions, `close()`, or context managers.
3. **Playwright Sync Thread-Affinity & Crash Recovery (ADR-082 §1):** Holding a raw Playwright sync handle directly on an adapter without thread pinning or crash recovery risks greenlet cross-thread errors, self-lock false positives (`SingletonLock` held by our own Chromium PID on Turn 2+), and poisoned tabs if Chromium crashes mid-batch.

---

## 2. Decision

We will **introduce an infrastructure-only `GeminiWebBrowserSession` pinned to a single worker thread and managed exclusively by RAII context managers (`open_*`) in the Composition Root (`src/cresmo/bootstrap/composition.py`), injected into `GeminiWebLlmSynthesisAdapter` through its existing `transport: GeminiWebTransportCallable` seam**, because this keeps Playwright open across all active sources in a batch while preserving 100% purity in `LlmSynthesisPort` and `Application` (SOLID, SOTA-KISS, YAGNI, DRY).

### 2.1 Infrastructure `GeminiWebBrowserSession` (`infrastructure/adapters/llm_synthesis/gemini_web_session.py`)

1. **Pure Transport Seam Compatibility (Zero Adapter/Port Pollution):**
   - `GeminiWebBrowserSession.execute_turn(request: GeminiWebPromptRequest) -> str` satisfies `GeminiWebTransportCallable` directly.
   - `GeminiWebLlmSynthesisAdapter` (`gemini_web_synthesis.py`), `FallbackLlmSynthesisAdapter`, `MetricsLlmSynthesisDecorator`, `LlmSynthesisPort`, and all `application/` modules remain **completely unchanged** (zero `close()`, `__enter__`, `__exit__`, or `_session` attributes on `GeminiWebLlmSynthesisAdapter`).
   - Standalone `GeminiWebLlmSynthesisAdapter()` instances outside a `bootstrap` batch scope retain `transport=execute_web_turn` (per-turn open/close fallback), guaranteeing zero leaked processes in unscoped callers.
2. **Lazy Activation (`0ms` Overhead When Idle):**
   - Instantiating `GeminiWebBrowserSession()` spawns zero threads and zero browser processes.
   - Playwright and Chromium launch lazily on the **first actual `execute_turn` call** — so `--dry-run`, `empty_sources`, 100% `SKIPPED_IDEMPOTENT` batches, or fallback chains where primary `gemini_api` succeeds incur zero browser startup cost.
3. **Single-Thread Greenlet Pinning (`ThreadHierarchyObservability` per ADR-009 / ADR-020):**
   - Lazily allocates `ThreadPoolExecutor(max_workers=1, thread_name_prefix="CresmoGeminiWebBrowser")`.
   - Every Playwright call (`sync_playwright().start()`, `launch_persistent_context`, `run_browser_turn`, `context.close()`, `playwright.stop()`) executes on that single pinned OS thread, eliminating greenlet thread-affinity crashes across threads and serializing turns deterministically.
4. **Lock-Aware Reuse & Self-Healing Mid-Batch:**
   - **Cold start (Turn 1):** Runs `<5ms` `inspect_gemini_web_profile(request.user_data_dir)` pre-gate prior to importing/starting Playwright (preserving instant failover in `FallbackLlmSynthesisAdapter` when unauthenticated or externally locked) and cleans stale locks via `cleanup_stale_profile_locks`.
   - **Warm reuse (Turns `2..N`):** Reuses the live `BrowserContext` across all passes, stages, and batch sources without re-triggering external `SingletonLock` rejection against its own Chromium child PID (restarting cleanly only if `(resolved_user_data_dir, headless, browser_channel)` changes).
   - **Crash & Auth-Expiry Recovery:** If `run_browser_turn` raises `LLMInfrastructureError` due to expired login (`not is_logged_in`), evicts and closes the context immediately before propagating. If Playwright reports a dead/closed browser or context mid-batch, resets dead handles once, re-checks profile readiness, and relaunches a fresh context.
5. **Deterministic Idempotent Teardown (`close()` / `__exit__`):**
   - Flushes SQLite rotated cookies via `context.close()`, stops `playwright.stop()` on the pinned thread, and shuts down the 1-worker executor (`wait=True`). Calling `close()` on an unused or already-closed session is a safe `<1µs` no-op.

### 2.2 Composition Root Ownership (`bootstrap/factories/llm_wiring.py`, `llm_synthesis_factory.py`, `composition.py`)

1. **`LlmWiringContext` Extension:**
   - Add `gemini_web_session: GeminiWebBrowserSession | None = None` (under `TYPE_CHECKING` to preserve `ADR-055` zero import latency).
   - In `llm_synthesis_factory._build_provider_adapter`, bind `transport = resolved_wiring.gemini_web_session.execute_turn if resolved_wiring.gemini_web_session is not None else None`.
2. **DRY Scoped Composition Context Managers (`composition.py`):**
   - Single private `@contextmanager def _managed_gemini_web_session(settings: CresmoSettings, *, enabled: bool = True) -> Iterator[GeminiWebBrowserSession | None]:` enters `GeminiWebBrowserSession()` iff `enabled and PROVIDER_GEMINI_WEB in settings.llm_synthesis.providers` (resolved **after** applying CLI `RunSynthesisOverrides`).
   - Expose RAII context managers wrapping existing `build_*` builders without duplicating wiring logic:
     - `open_pipeline(settings=None, *, enable_warmup=False) -> Iterator[CresmoPipeline]`
     - `open_run_synthesis_use_case(settings=None, *, overrides=None, check_ffmpeg=True, enable_warmup=False) -> Iterator[RunSynthesisUseCase]`
     - `open_sync_batch_use_case(settings=None, *, check_ffmpeg=True, enable_warmup=False) -> Iterator[SyncBatchUseCase]`
     - `open_sync_channel_use_case(settings=None, check_ffmpeg=True, *, enable_warmup=False) -> Iterator[SyncChannelUseCase]`

### 2.3 Humble Presentation Consumption (`presentation/commands/{run,sync,worker}.py`)

1. **`cresmo run` (`run.py`):** Enters `with open_run_synthesis_use_case(..., enable_warmup=not request.dry_run) as use_case:` around `use_case.execute(...)`. Browser opens lazily on the first non-skipped source and closes once after all sources complete (or on `Ctrl+C` / exception).
2. **`cresmo sync` (`sync.py`):** Enters `with open_sync_batch_use_case(..., enable_warmup=not request.dry_run) as use_case:` around `use_case.execute(...)`.
3. **`cresmo worker` (`worker.py`):** Enters `with open_sync_channel_use_case(settings=settings, enable_warmup=first_cycle) as use_case:` around each polling cycle (`use_case.execute(query=query)`), keeping Chromium open while processing discovered videos in that cycle and closing it deterministically before `time.sleep(poll_interval)` so idle daemon sleep holds zero browser RAM or `SingletonLock`.

---

## 3. Alternatives Considered

### Alternative A: Add `close()` / `__enter__` / `__exit__` to `LlmSynthesisPort` and `CresmoPipeline`
- **Pros:** Direct teardown calls from `RunSynthesisUseCase`.
- **Cons:** Re-introduces the exact infrastructure lifecycle pollution purged in `ADR-081` and `ADR-082`, forcing every port, decorator (`FallbackLlmSynthesisAdapter`, `MetricsLlmSynthesisDecorator`, `LlmCritiqueAdapter`), fake, and Application Use Case to carry browser lifecycle methods.
- **Why rejected:** Violates Interface Segregation Principle (ISP) and Hexagonal Architecture.

### Alternative B: Process-Global Singleton Browser via `atexit.register`
- **Pros:** Zero changes in `composition.py` or CLI commands.
- **Cons:** Hidden global mutable state; holds `SingletonLock` and ~600MB RAM indefinitely during `cresmo worker` `time.sleep(300)` intervals; `atexit` hooks execute late during interpreter shutdown when daemon threads and greenlets are fragile; untestable in parallel/hermetic unit suites.
- **Why rejected:** Violates Dependency Injection, explicit lifecycle boundaries, and `worker` idle hygiene.

### Alternative C: Expose `GeminiWebBrowserSession` Directly in Presentation Commands (`run.py`, `sync.py`, `worker.py`)
- **Pros:** Explicit `with GeminiWebBrowserSession()` in CLI handlers.
- **Cons:** Leaks vendor-specific `"gemini_web"` infrastructure types into Humble Object CLI modules (`ADR-002`, `ADR-067`), violating Open/Closed Principle if future providers add batch-scoped pools.
- **Why rejected:** Keeping `ExitStack` / `_managed_gemini_web_session` inside `bootstrap/composition.py` (`open_*_use_case`) keeps Presentation 100% provider-agnostic.

---

## 4. Consequences

### Positive
- Eliminates 20x–200x repeated Chromium cold-starts and desktop window focus-stealing across multi-pass and multi-video batches.
- Zero changes to `domain/`, `application/`, `LlmSynthesisPort`, or `GeminiWebLlmSynthesisAdapter`.
- Zero browser launch when batches are empty, `--dry-run`, idempotently skipped, or satisfied by primary cloud/local providers ahead of `gemini_web`.
- Eliminates Playwright greenlet thread-affinity crashes via pinned `CresmoGeminiWebBrowser` single-thread executor and releases browser RAM/locks between `worker` polling sleeps.

### Negative
- Holds ~300–600MB Chromium RSS in memory for the duration of an active batch containing `gemini_web` synthesis calls (released immediately when batch scope exits).

### Neutral
- Standalone `build_pipeline()` / `GeminiWebLlmSynthesisAdapter()` calls outside `open_*` continue working safely via stateless per-turn `execute_web_turn`.

---

## 5. Cross-Context State Strategy

- **Boundary Violations Check:** Strictly internal to the `cresmo` Bounded Context (`infrastructure/`, `bootstrap/`, `presentation/`). Zero cross-context persistence reads or writes (`identity` and `shared_kernel` untouched).
- **Consistency Model:** In-memory process-local RAII resource scope (`ExitStack`) per batch execution.

---

## 6. Langfuse Ingestion Strategy & Eval Matrix Compliance

- **Trace Taxonomy & Spans:** Unchanged per `ADR-065`, `ADR-070`, `ADR-082`, and `ADR-083`. Each `GeminiWebLlmSynthesisAdapter.synthesize()` call continues emitting an isolated per-pass/per-stage `SpanKind.GENERATION` observation (`cresmo.{stage}.generate[.pass_{N}]`) correlated via `trace_id`, `PipelineSessionId`, and `UserIdentity`, while reusing the underlying warm browser transport.
- **Prompt Versioning & OTLP Metrics:** `PromptProviderPort` and `MetricsLlmSynthesisDecorator` (`cresmo_llm_synthesis_request_duration_seconds`) remain unchanged — histogram p50/p95 latencies directly reflect reduced per-turn overhead after Turn 1.
- **Score Schema & Eval Matrix:** Governed by [EVAL-001](../specs/EVAL-001-cresmo-synthesis.md) and [EVAL-002](../specs/EVAL-002-hybrid-semantic-saturation.md).

---

## 7. Compliance

- [x] Hexagonal Architecture layers respected (`LlmSynthesisPort` and `application/` untouched; lifecycle strictly in `bootstrap/`)
- [x] No framework dependencies in Domain or Application layers
- [x] Test strategy defined (`SPEC-084`: unit, concurrency/thread-affinity, crash recovery, composition `ExitStack`, CLI delegation, and `mutmut`)
- [x] Observability plan included (`ThreadHierarchyObservability` `CresmoGeminiWebBrowser` prefix + `structlog` lifecycle debug/warning events)
- [x] LGPD/Security implications assessed (deterministic `context.close()` flushes SQLite cookies and releases `0o700` profile locks on normal exit, `KeyboardInterrupt`, and exceptions)
