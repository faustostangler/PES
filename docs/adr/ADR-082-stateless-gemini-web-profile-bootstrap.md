# ADR-082: OS-Agnostic Native Gemini Web Profile Bootstrap & Stateless Adapter Execution

| Field | Value |
| :--- | :--- |
| **Status** | Accepted |
| **Date** | 2026-11-30 |
| **Authors** | Lead Architect (Fausto Stangler), Systems Architect (Doctor Stangler Committee) |
| **Scope** | Cresmo Bounded Context — Application Ports & Preflight Service, Infrastructure `llm_providers`/`llm_synthesis`/`system`, Bootstrap, Presentation CLI |
| **Refines** | ADR-079, ADR-080, ADR-081 |
| **Aligns With** | ADR-001, ADR-002, ADR-010, ADR-014, ADR-055, ADR-070, ADR-076 |

---

## 1. Context & Architectural Audit

Following ADR-079 and ADR-081, `LlmSynthesisPort` exposes solely `synthesize(...)` without lifecycle teardown methods (`close()`, `__enter__()`, or `__exit__()`). Auditing `GeminiWebLlmSynthesisAdapter` (`src/cresmo/infrastructure/adapters/llm_synthesis/gemini_web_synthesis.py`) revealed four structural defects in its stateful `GeminiWebSessionProtocol` / `_PlaywrightGeminiWebSession` design:

1. **Leaked Browser Processes & Orphaned Profile Locks:** Because no Cresmo pipeline orchestrator or decorator (`CresmoPipeline`, `PipelineStageRunner`, `FallbackLlmSynthesisAdapter`, `MetricsLlmSynthesisDecorator`) calls `adapter.close()`, caching `self._session` left Playwright Node drivers, Chromium processes, and `SingletonLock` entries alive indefinitely until interpreter termination or worker restart.
2. **Playwright Sync Thread-Affinity Crashes:** `playwright.sync_api` binds its greenlet loop to the creating thread; holding a cached `_PlaywrightGeminiWebSession` across worker dispatches causes cross-thread errors.
3. **Poisoned Cached State:** A crashed tab or revoked session left `self._session` non-null and permanently broken for the lifetime of the adapter instance.
4. **Unreachable Interactive Authentication:** `_PlaywrightGeminiWebSession._initialize()` closed the browser immediately on unauthenticated profiles without providing a native CLI login command, while interactive Google logins inside an active Playwright/CDP browser context are frequently blocked by `accounts.google.com` anti-automation checks.
5. **OS Coupling:** Browser profile locking and cookie SQLite layouts differ across Linux, macOS, Windows, and Android (`SingletonLock` POSIX symlinks vs. Windows `lockfile` and `Default/Network/Cookies` vs. Android WebView sandboxes).

---

## 2. Decision

We will **remove the stateful `GeminiWebSessionProtocol` / `_PlaywrightGeminiWebSession` design completely (zero backward-compatibility shims per ADR-010 and ADR-076)** and replace it with an **OS-agnostic native browser profile bootstrap (`cresmo login-web`) and stateless per-turn scoped execution** in `GeminiWebLlmSynthesisAdapter`, because operational reliability, deterministic resource cleanup, and atomic cookie rotation flushes outweigh the ~0.8s–1.5s local cold-start overhead on multi-second web generations.

### 2.1 OS-Agnostic Profile Inspection & Native Bootstrap (`infrastructure/adapters/llm_providers/gemini_web_profile.py`)

1. **Host Platform Strategy (`PlatformProfileStrategy`):**
   - `HostPlatform(StrEnum)`: `linux`, `macos`, `windows`, `android`, `unknown`.
   - **`LinuxProfileStrategy`**: Inspects POSIX `SingletonLock` dangling symlinks (`is_symlink() or exists()`), parses `<hostname>-<pid>`, checks PID liveness via `os.kill(pid, 0)`, cleans stale locks (`SingletonLock`, `SingletonCookie`, `SingletonSocket`), inspects `Default/Cookies`, resolves `google-chrome` / `chromium` binaries, and enforces `0o700` profile directory permissions.
   - **`MacOSProfileStrategy`**: Inspects POSIX `SingletonLock` symlinks, enforces `0o700` permissions, inspects `Default/Cookies`, and resolves macOS `.app` bundle or PATH Chrome/Chromium executables.
   - **`WindowsProfileStrategy`**: Probes Windows Chromium `lockfile` via non-blocking exclusive lock checks (with `SingletonLock` fallback), cleans stale locks, inspects `Default/Network/Cookies` and `Default/Cookies`, and resolves Chrome/Chromium from `PATH` or standard Windows installation directories (`Program Files`, `LocalAppData`).
   - **`AndroidProfileStrategy`**: Explicit architectural extension slot (`inspect_lock` returns unlocked state, `cleanup_stale_locks` returns `0`, `resolve_browser_binary` raises an actionable `LLMInfrastructureError` documenting Android WebView / ADB sandbox requirements per ADR-082).
   - **`UnknownProfileStrategy`**: Conservative fallback selected via Name-Based Fallback matching (`match`).
2. **Immutable Value Objects (Zero Primitive Obsession):**
   - `ProfileLockState` (`frozen=True, slots=True`): `is_locked`, `is_stale`, `holder_pid`, `lock_paths`.
   - `GeminiWebProfileStatus` (`frozen=True, slots=True`): `user_data_dir`, `exists`, `is_locked`, `has_auth_cookies`, `platform`, `holder_pid`, `has_stale_lock`, `is_ready` property, and `diagnostic_reason()`.
3. **Native Browser Bootstrap (`bootstrap_gemini_web_profile`):**
   - Launches the native OS browser binary directly via `subprocess.run` against `user_data_dir` **without** `--enable-automation` or `--remote-debugging-port`, allowing clean manual Google Account login (2FA/Passkey) and verifying post-exit auth cookies.

### 2.2 Stateless Scoped Turn Execution (`infrastructure/adapters/llm_synthesis/gemini_web_synthesis.py`)

1. **Zero-Shim Purge:** Delete `GeminiWebSessionProtocol`, `_PlaywrightGeminiWebSession`, `session`, `session_factory`, `_get_or_create_session`, `close`, `__enter__`, and `__exit__`.
2. **Validated Request VO & Injectable Transport:**
   - `GeminiWebPromptRequest` (`frozen=True, slots=True`) enforces non-empty `prompt_text`, non-empty `url`, and `timeout_seconds >= 1.0` at construction.
   - `GeminiWebTransportCallable: TypeAlias = Callable[[GeminiWebPromptRequest], str]` is the sole optional injection seam on `GeminiWebLlmSynthesisAdapter.__init__(..., transport=...)`.
3. **`<5ms` Pre-Gate + Scoped Persistent Context:**
   - Before importing or launching Playwright, `_execute_web_turn` inspects `request.user_data_dir` via `inspect_gemini_web_profile()`. If `is_locked` or `not has_auth_cookies`, it raises `LLMInfrastructureError` immediately so `FallbackLlmSynthesisAdapter` fails over in `<5ms`.
   - Stale crash locks are cleaned before launch; `with sync_playwright() as playwright:` launches `launch_persistent_context` and guarantees `context.close()` inside a `finally:` block on every exit path, serializing concurrent calls on an instance via `threading.Lock`.

### 2.3 Conditional Sole-Provider Preflight & Humble CLI (`cresmo login-web`, `check-config`)

1. **Preflight Policy (`PreflightProbePort.probe_gemini_web_profile`, `PreflightHealthChecker`, `build_preflight_checker`):**
   - Because `DEFAULT_LLM_SYNTHESIS_PROVIDERS` is `("gemini_web", "gemini_api", "ollama")`, `build_preflight_checker` sets `require_gemini_web_profile = (resolved.llm_synthesis.providers == (PROVIDER_GEMINI_WEB,))`.
   - **Sole-provider runs** (`providers=("gemini_web",)`): fail fast during preflight (`PreflightError` / exit code `2`) if the profile is locked or unauthenticated.
   - **Multi-provider failover chains** (`("gemini_web", "gemini_api", "ollama")`): pass preflight so headless/CI/Docker runs fall back smoothly to `gemini_api` or `ollama` at synthesis time.
2. **Humble CLI (`presentation/commands/login_web.py`, `cli.py`, `check_config.py`):**
   - Register `login-web` lazily in `_LAZY_COMMANDS` (`--user-data-dir`, `--url`, `--channel`, `--force`), re-exporting `inspect_gemini_web_profile` and `bootstrap_gemini_web_profile` from `bootstrap/composition.py` (symmetric with `export-cookies`).
   - `cresmo check-config` prints `- Gemini Web Profile: <resolved_path> (Authenticated)` or `(Not ready: <diagnostic_reason>)` whenever `"gemini_web"` is in `settings.llm_synthesis.providers`.

### 2.4 Langfuse Ingestion Strategy & Eval Matrix Compliance

1. **Trace Taxonomy & Spans:** Unchanged per ADR-065, ADR-070, and ADR-080. `GeminiWebLlmSynthesisAdapter.synthesize()` emits `SpanKind.GENERATION` spans (`cresmo.{stage}.generate[.pass_{N}]` / `generate_fallback`) carrying `gen_ai.system="gemini_web"`, `gen_ai.request.model="gemini-web"`, `trace_id`, `session_id`, `user_id`, and prompt/candidate word token estimates.
2. **Prompt Versioning & OTLP Metrics:** `PromptProviderPort` (`LangfusePromptProvider` with `JsonPromptProvider` fallback) and `MetricsLlmSynthesisDecorator` (`cresmo_llm_synthesis_request_duration_seconds`) remain intact.
3. **Eval Matrix:** Governed by `docs/specs/EVAL-001-cresmo-synthesis.md` (`llm_judge.pass_threshold = 0.9`, blocking controlled by `llm_judge.blocking`).

### 2.5 Bounded Context & LGPD / Security Compliance

- **Bounded Context:** Strictly internal to the `cresmo` Bounded Context (`application/ports`, `application/services`, `infrastructure/`, `bootstrap/`, `presentation/`). Zero cross-context persistence access (`identity` and `shared_kernel` untouched).
- **LGPD & Secret Safety:** SQLite cookie inspection opens `<profile>/Default/[Network/]Cookies` in immutable read-only mode (`?mode=ro&immutable=1`) and queries only `host_key` and `name` metadata — never reading, decrypting, or logging cookie `value` or `encrypted_value` payloads. Dedicated POSIX profiles enforce `0o700` permissions.

---

## 3. Alternatives Considered

1. **Keep stateful `GeminiWebSessionProtocol` and add `close()` to `LlmSynthesisPort`:** Rejected; re-introduces infrastructure lifecycle pollution removed from `LlmSynthesisPort` in ADR-081 and fails to solve Playwright thread-affinity or Google CDP login blocks.
2. **External Chrome sidecar with `connect_over_cdp`:** Rejected; forces users and `cresmo worker` daemons to manage out-of-band Chrome processes and debugging ports (violates KISS).
3. **Interactive stdin pause inside `_PlaywrightGeminiWebSession._initialize()`:** Rejected; blocks `FallbackLlmSynthesisAdapter` failover and headless workers, and triggers Google anti-automation blocks during CDP login.
4. **Static cookie extraction into `storage_state` JSON:** Rejected; Gemini Web rotates `__Secure-1PSIDTS`/`SIDCC` tokens frequently and binds state to Chrome storage/DBSC inside the persistent profile.

---

## 4. Consequences

- **Positive:** Eliminates leaked Chrome processes and `SingletonLock` hangs, guarantees atomic SQLite cookie rotation flush per call, bypasses Google login blocks via native binary bootstrap, keeps `<5ms` failover in multi-provider chains, and abstracts OS-specific locking/paths cleanly behind `PlatformProfileStrategy`.
- **Negative / Breaking:** Removes `GeminiWebSessionProtocol`, `_PlaywrightGeminiWebSession`, `session`, `session_factory`, `close`, `__enter__`, and `__exit__` with zero backward compatibility; adds ~0.8s–1.5s local browser launch latency per synthesis call in favor of deterministic reliability.
