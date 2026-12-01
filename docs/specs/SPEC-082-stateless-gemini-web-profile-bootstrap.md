# SPEC-082: OS-Agnostic Native Gemini Web Profile Bootstrap & Stateless Adapter

- **Related ADR:** [ADR-082](../adr/ADR-082-stateless-gemini-web-profile-bootstrap.md)
- **Status:** Accepted
- **Date:** 2026-11-30

---

## 1. Acceptance Criteria (`AC-01` .. `AC-11`)

1. **`AC-01` — Zero-Shim Removal of Stateful Session Contract (`gemini_web_synthesis.py`):**
   - `GeminiWebSessionProtocol` and `_PlaywrightGeminiWebSession` do NOT exist in `gemini_web_synthesis`.
   - `GeminiWebLlmSynthesisAdapter` rejects `session=` and `session_factory=` keyword arguments with `TypeError`, and exposes no `close`, `__enter__`, `__exit__`, or `_get_or_create_session` attributes.
   - `GeminiWebPromptRequest` validates invariants at construction: non-empty `prompt_text.strip()`, non-empty `url.strip()`, and `timeout_seconds >= 1.0`.
2. **`AC-02` — Read-Only SQLite Cookie Inspection (`gemini_web_profile.py`):**
   - `inspect_gemini_web_profile` checks `Default/Network/Cookies` (Windows Chromium) and `Default/Cookies` via immutable read-only SQLite URI (`?mode=ro&immutable=1`) without reading or logging cookie values.
   - Returns `has_auth_cookies=True` iff at least one cookie in `AUTH_COOKIE_NAMES` (`SID`, `SSID`, `HSID`, `SAPISID`, `APISID`, `__Secure-1PSID`, `__Secure-3PSID`, `__Secure-1PAPISID`, `__Secure-3PAPISID`) exists for a `*google.com` `host_key`.
   - Anonymous tracking cookies (`_ga`, `NID`, `COMPASS`) yield `has_auth_cookies=False` and `is_ready=False`.
3. **`AC-03` — OS-Agnostic Lock & Stale-Lock Detection (`gemini_web_profile.py`):**
   - POSIX (`LinuxProfileStrategy`, `MacOSProfileStrategy`): inspects `SingletonLock` via `is_symlink() or exists()`. A dangling symlink `<local_host>-<alive_pid>` reports `is_locked=True, holder_pid=alive_pid`; `<local_host>-<dead_pid>` (`ESRCH`) reports `is_locked=False, is_stale=True` and `cleanup_stale_profile_locks` removes `SingletonLock`, `SingletonCookie`, and `SingletonSocket`; foreign-host symlinks and regular files report conservatively `is_locked=True`.
   - Windows (`WindowsProfileStrategy`): probes `lockfile` exclusivity (plus `SingletonLock` fallback), reporting active lock vs. stale lock and cleaning stale locks safely.
4. **`AC-04` — Resilient Missing/Corrupted Profile Handling:**
   - Missing `user_data_dir`, missing cookie SQLite database, or truncated/corrupted SQLite files never raise unhandled exceptions in `inspect_gemini_web_profile`; they return `has_auth_cookies=False` and an actionable `diagnostic_reason()` mentioning `cresmo login-web`.
5. **`AC-05` — Native Browser Bootstrap (`bootstrap_gemini_web_profile`):**
   - Fails fast with `LLMInfrastructureError` if `is_locked=True` or no native browser binary is found.
   - Ensures `user_data_dir` exists with POSIX `0o700` permissions (on POSIX strategies), cleans stale locks, launches the native binary via `subprocess.run` **without** `--enable-automation` or `--remote-debugging-port`, and returns post-exit `GeminiWebProfileStatus`.
6. **`AC-06` — `<5ms` Local Profile Pre-Gate (`_execute_web_turn`):**
   - Raises `LLMInfrastructureError` **before** importing or starting Playwright whenever `status.is_locked` is `True` or `status.has_auth_cookies` is `False`, enabling instant failover in `FallbackLlmSynthesisAdapter`.
7. **`AC-07` — Scoped Playwright Lifecycle & Teardown Guarantee:**
   - Each valid turn executes inside `with sync_playwright() as playwright:`, cleans stale locks prior to launch, falls back from `browser_channel` to bundled Chromium if channel launch fails, and guarantees `context.close()` in `finally:` on happy path, server-side logged-out detection (`_is_logged_in(page) == False`), and DOM/timeout failures.
   - Missing `playwright` dependency raises `LLMInfrastructureError` mentioning `uv sync --extra web` when profile pre-gate passes.
8. **`AC-08` — Thread-Safe Serialization & Telemetry Parity:**
   - `GeminiWebLlmSynthesisAdapter.synthesize()` serializes concurrent calls on the same adapter instance via `threading.Lock`, delegates formatted prompts via `GeminiWebPromptRequest` to `transport`, wraps non-`LLMInfrastructureError` exceptions in chained `LLMInfrastructureError`, and emits `SpanKind.GENERATION` attributes (`gen_ai.system="gemini_web"`, `gen_ai.request.model="gemini-web"`, `trace_id`, `session_id`, `user_id`, token word counts).
9. **`AC-09` — Conditional Sole-Provider Preflight Policy (`preflight.py`, `adapter_factory.py`):**
   - `PreflightProbePort.probe_gemini_web_profile(user_data_dir) -> str | None` delegates to `inspect_gemini_web_profile(user_data_dir).diagnostic_reason()` in `PreflightProbeAdapter`.
   - `build_preflight_checker` sets `require_gemini_web_profile = (resolved.llm_synthesis.providers == ("gemini_web",))`.
   - Sole `gemini_web` runs fail preflight (`PreflightResult.is_healthy=False`) when unauthenticated or locked, and pass when authenticated; multi-provider chains (such as default `("gemini_web", "gemini_api", "ollama")`) skip the blocking preflight profile failure so fast-failover works in headless/CI environments.
10. **`AC-10` — Humble CLI `cresmo login-web` & `cresmo check-config`:**
    - `login-web` is registered in `_LAZY_COMMANDS` (`cresmo --help` lists it without importing `playwright` or `composition`).
    - Returns `EXIT_SUCCESS (0)` without launching a browser when already authenticated and `--force` is `False`; re-authenticates when `--force` is `True` or profile is unauthenticated; returns `EXIT_CONFIG_OR_USAGE_ERROR (2)` when the user closes the browser without signing in, the profile is locked, or the browser binary is missing.
    - `cresmo check-config` prints `- Gemini Web Profile: <resolved_path> (Authenticated)` or `(Not ready: <reason>)` whenever `"gemini_web"` is in `settings.llm_synthesis.providers`.
11. **`AC-11` — OS-Agnostic Strategy Selection (`detect_host_platform`, `get_platform_profile_strategy`):**
    - Maps `linux` -> `LinuxProfileStrategy`, `darwin` -> `MacOSProfileStrategy`, `win32` -> `WindowsProfileStrategy`, `android` (or `ANDROID_ROOT`/`ANDROID_DATA` env markers) -> `AndroidProfileStrategy`, and unknown systems -> `UnknownProfileStrategy` with Name-Based Fallback matching.
    - `AndroidProfileStrategy` provides safe non-crashing `inspect_lock`/`cleanup_stale_locks` and raises an actionable `LLMInfrastructureError` explaining Android WebView/ADB sandbox constraints and referencing `ADR-082` on `resolve_browser_binary`.

---

## 2. Test Classification & Boundaries

| Layer | Suite | Boundary / Doubles |
| :--- | :--- | :--- |
| **Infrastructure (Profile)** | `tests/cresmo/unit/infrastructure/test_gemini_web_profile.py` | Real `tmp_path` SQLite DBs & symlinks; mocked `subprocess.run`, `shutil.which`, `os.kill`, `platform`/`env` |
| **Infrastructure (Adapter)** | `tests/cresmo/unit/infrastructure/test_gemini_web_adapter.py` | `InMemoryTelemetryPort`, injected `GeminiWebTransportCallable`, mocked Playwright context/page |
| **Application (Preflight)** | `tests/cresmo/unit/application/test_preflight_checker.py` | `FakePreflightProbe` + `PreflightProbeAdapter` with real `tmp_path` profile |
| **Bootstrap (Wiring)** | `tests/cresmo/unit/bootstrap/test_bootstrap_factories.py` | Real `CresmoSettings` + `tmp_path` storage & SQLite profile |
| **Presentation (CLI)** | `tests/cresmo/unit/presentation/test_login_web.py`, `test_cli.py`, `test_cli_lazy.py` | Patched lazy `composition` helpers + isolated subprocess import checks |
