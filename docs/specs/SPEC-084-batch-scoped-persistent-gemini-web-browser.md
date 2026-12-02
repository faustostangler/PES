# SPEC-084: Composition-Root Batch-Scoped Persistent Browser Session for Gemini Web

- **Linked ADR:** [ADR-084](../adr/ADR-084-batch-scoped-persistent-gemini-web-browser.md)
- **Status:** Accepted
- **Date:** 2026-12-01
- **Bounded Context:** `cresmo` (`infrastructure/adapters/llm_synthesis`, `bootstrap`, `presentation/commands`)

---

## 1. Overview & Objectives

Specify the contracts, invariants, failure recovery, and Composition Root lifecycle boundaries for `GeminiWebBrowserSession` and `bootstrap/composition.py` (`open_*` context managers), ensuring Playwright remains open across all active sources in a batch and closes deterministically on batch completion without leaking lifecycle concerns into `LlmSynthesisPort` or `Application`.

---

## 2. Bounded Context & Invariants

- **Hexagonal Purity Invariants:**
  - `LlmSynthesisPort` exposes solely `synthesize(...)` (no `close`, `__enter__`, `__exit__`, `warmup`).
  - `GeminiWebLlmSynthesisAdapter` exposes solely `config` and `synthesize(...)` (no `close`, `__enter__`, `__exit__`, `_session`).
  - `RunSynthesisUseCase`, `SyncBatchUseCase`, `SyncChannelUseCase`, `CresmoPipeline`, and `PipelineStageRunner` contain zero references to `GeminiWebBrowserSession` or browser teardown.
- **Value Object (`GeminiWebSessionKey` — `frozen=True, slots=True`):**
  - Canonical tuple/VO `(resolved_user_data_dir: Path, headless: bool, browser_channel: str | None)` governing warm `BrowserContext` reuse vs. clean context recycle.

---

## 3. Test Strategy Classification

- **Unit Tests (`tests/cresmo/unit/infrastructure/test_gemini_web_session.py`):**
  - Lazy no-op lifecycle, multi-turn single-launch reuse across `N` requests, cross-thread greenlet pinning (`CresmoGeminiWebBrowser` thread identity verification), `<5ms` profile pre-gate on cold start without self-lock failure on Turn 2+, crash/closed-target relaunch recovery, auth-expiry teardown, and idempotent `close()` on exceptions.
- **Composition Root Tests (`tests/cresmo/unit/bootstrap/test_composition.py` & `test_bootstrap_factories.py`):**
  - `open_pipeline`, `open_run_synthesis_use_case` (including CLI `RunSynthesisOverrides` enabling `gemini_web`), `open_sync_batch_use_case`, and `open_sync_channel_use_case` wire `GeminiWebBrowserSession.execute_turn` when `gemini_web` is in active synthesis providers (`enable_warmup=True` / non-dry-run) and guarantee `session.close()` on normal exit and raised exceptions.
- **Presentation CLI Tests (`tests/cresmo/unit/presentation/test_{run,sync,worker}_command.py`):**
  - Verify `handle_run`, `handle_sync`, and per-cycle `handle_worker` enter `open_*_use_case` context managers cleanly (also reconciling stale `overrides=RunSynthesisOverrides(...)` assertion in `test_run_command.py`).
- **Mutation Verification (`mutmut`):**
  - Target **0 surviving mutants** in `gemini_web_session.py` and `< 5%` across modified `bootstrap/` wiring.

---

## 4. Acceptance Criteria (`AC-01` .. `AC-08`)

### `AC-01` — Zero Lifecycle Leakage into Ports, Adapter, or Application
- **Given** `LlmSynthesisPort`, `GeminiWebLlmSynthesisAdapter`, `CresmoPipeline`, and `RunSynthesisUseCase`,
- **When** inspected at runtime,
- **Then** none expose `close`, `__enter__`, `__exit__`, or `_session`, and `application/` imports zero symbols from `gemini_web_session`.

### `AC-02` — Lazy Zero-Overhead Session When Batch Skips Synthesis
- **Given** an active `with GeminiWebBrowserSession() as session:` (or `with open_run_synthesis_use_case(...)`),
- **When** `0` turns execute (e.g., `--dry-run`, `empty_sources`, all items `SKIPPED_IDEMPOTENT`, or primary `gemini_api` succeeds without failover),
- **Then** `sync_playwright` is never imported or started, no worker thread is spawned, and exiting the `with` block completes cleanly as a no-op.

### `AC-03` — Single Browser Launch Reused Across Multi-Pass / Multi-Source Batch
- **Given** an active `GeminiWebBrowserSession` and `M >= 3` sequential `GeminiWebPromptRequest` turns across multiple sources/stages,
- **When** `session.execute_turn(req)` is called `M` times inside the batch scope,
- **Then** `sync_playwright().start()` and `launch_persistent_context(...)` are called **exactly once**, `inspect_gemini_web_profile` runs **only** before the cold launch (never failing Turn `2..M` due to the session's own `SingletonLock`), `run_browser_turn` executes `M` times against the same `BrowserContext`, and `context.close()` + `playwright.stop()` run **exactly once** when the `with` scope exits.

### `AC-04` — Single-Thread Greenlet Pinning (`CresmoGeminiWebBrowser`)
- **Given** `session.execute_turn` is invoked from multiple distinct caller threads (`Thread-A`, `Thread-B`) and `session.close()` is invoked from the main thread,
- **When** Playwright `start()`, `launch_persistent_context()`, `run_browser_turn()`, `context.close()`, and `playwright.stop()` run,
- **Then** every Playwright call executes on the exact same OS thread (`threading.current_thread().name.startswith("CresmoGeminiWebBrowser")`), preventing Playwright greenlet thread-affinity errors.

### `AC-05` — Self-Healing Recovery on Closed Browser & Eviction on Expired Auth
- **Given** an already-open `GeminiWebBrowserSession`:
  1. **When** `run_browser_turn` fails because the browser/context was closed mid-batch (`Target page, context or browser has been closed`), **then** the session tears down the dead context, re-verifies profile readiness, relaunches `launch_persistent_context` once, and retries the turn cleanly.
  2. **When** `run_browser_turn` raises `LLMInfrastructureError` for expired Google login (`not is_logged_in`), **then** the session closes/evicts the active context immediately and re-raises `LLMInfrastructureError` without retrying.
  3. **When** a closed session (`session.close()` already called) receives `execute_turn`, **then** it raises `LLMInfrastructureError("GeminiWebBrowserSession is already closed.")`.

### `AC-06` — Composition Root `open_*` Context Managers & Override Resolution
- **Given** `open_run_synthesis_use_case`, `open_sync_batch_use_case`, `open_sync_channel_use_case`, and `open_pipeline` in `bootstrap/composition.py`,
- **When** `"gemini_web"` is present in effective `llm_synthesis.providers` (including via CLI `RunSynthesisOverrides(llm_synthesis_providers=("gemini_web",))`) and `enable_warmup=True` (non-dry-run),
- **Then** `GeminiWebLlmSynthesisAdapter` receives `session.execute_turn` as its `transport`, and exiting the `with` block (normally or via exception/`KeyboardInterrupt`) guarantees `session.close()` is called once. When `"gemini_web"` is absent or `enable_warmup=False` (`--dry-run`), no `GeminiWebBrowserSession` is opened.

### `AC-07` — Worker Daemon Per-Cycle Scope Release
- **Given** `cresmo worker` polling in `presentation/commands/worker.py`,
- **When** a polling cycle finishes processing its discovered videos and enters `time.sleep(poll_interval)`,
- **Then** the cycle's `open_sync_channel_use_case` scope has already exited (releasing Chromium RAM and `SingletonLock` during idle sleep), while `enable_warmup` runs `True` on cycle 1 and `False` on subsequent cycles.

### `AC-08` — Unscoped Fallback Safety
- **Given** `build_pipeline()` or `GeminiWebLlmSynthesisAdapter()` called directly outside `open_*` without `gemini_web_session`,
- **When** `synthesize()` runs,
- **Then** it uses stateless per-turn `execute_web_turn`, closing Chromium immediately after that single call with zero leaked processes.

---

## 5. Boundary Conditions & Exception Mapping

| Condition | Expected Outcome |
| :--- | :--- |
| Unauthenticated/externally locked profile on Turn 1 | `<5ms` pre-gate raises `LLMInfrastructureError` before starting Playwright |
| Missing `playwright` package on Turn 1 | Raises `LLMInfrastructureError` mentioning `uv sync --extra web` |
| Unhandled exception mid-batch inside `with open_run_synthesis_use_case(...)` | `GeminiWebBrowserSession.close()` executes in `finally:`; original exception propagates |
| `context.close()` or `playwright.stop()` raises during teardown | Logged via `logger.warning`, executor still shuts down cleanly, never masks batch outcome/exception |
| Calling `session.close()` multiple times | Idempotent; second and subsequent calls are no-ops |
