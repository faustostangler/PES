# ADR-083: Gemini Web Angular v2 Clipboard-First Markdown Extraction & Conversation-Scoped Thread Cleanup

| Field | Value |
| :--- | :--- |
| **Status** | Accepted |
| **Date** | 2026-12-01 |
| **Authors** | Lead Architect (Fausto Stangler), Systems Architect (Doctor Stangler Committee) |
| **Scope** | Cresmo Bounded Context — Infrastructure `llm_synthesis/gemini_web_synthesis.py` |
| **Refines** | ADR-079, ADR-080, ADR-082 |
| **Aligns With** | ADR-001, ADR-010, ADR-016, ADR-065, ADR-070, ADR-076 |

---

## 1. Context & Root-Cause Audit

Live execution of `GeminiWebLlmSynthesisAdapter` (`src/cresmo/infrastructure/adapters/llm_synthesis/gemini_web_synthesis.py`) against Google Gemini Web (`https://gemini.google.com/app/<id>`) exposed five Playwright DOM Anti-Corruption Layer (ACL) defects caused by Angular Material / Lumi Symbols DOM evolution (`side-navigation-v2`, `model-response`, `response-container`, `message-actions`, `copy-button`):

1. **DOM Container Scope Mismatch (`message-content` vs. `model-response`):**
   - Gemini Web renders each assistant turn as `model-response > div > response-container > div`, placing rendered HTML prose inside `message-content` and the raw-Markdown action bar inside a sibling subtree `div[3] > message-actions > div > div > copy-button`.
   - `_RESPONSE_SELECTORS` used `.model-response` (CSS class) instead of `model-response` (Angular custom element tag) and matched `message-content`. Searching `response_element.locator(...)` inside `message-content` never matched sibling `copy-button`, forcing silent fallback to `inner_text()` (rendered HTML text stripped of `##` Markdown headings, `**` emphasis, and code fences, violating `ProseSyntaxGuard` invariants).
2. **Premature `code-block, pre, code` Extraction Hijack:**
   - `_extract_raw_response` prioritized `response_element.locator("code-block, pre, code").first` ahead of `copy-button`. Any long-form Markdown prose response containing a single inline `<code>` element longer than 10 characters truncated the entire multi-thousand-word synthesis output to that inline snippet.
3. **Lumi Symbols `copy-button` Selector Drift & Code-Block Copy Collision:**
   - Gemini Web migrated response copy controls to `<copy-button><gem-icon-button arialabel="Copy" gemtooltip="Copy response"><button aria-label="Copy"><gem-icon><mat-icon data-mat-icon-name="copy" fonticon="copy">`, replacing legacy `fonticon="content_copy"`.
   - Unscoped `button[aria-label*='Copy']` inside a turn container can collide with `<code-block>` internal `"Copy code"` buttons unless scoped to `message-actions` / `copy-button`.
4. **Stale Clipboard Contamination, Baseline Turn Count & Thinking-Stream Stabilization:**
   - Reading `navigator.clipboard.readText()` after a fixed `500ms` delay without clearing prior clipboard contents risks returning stale text from an earlier pipeline stage if a click fails, or racing large clipboard writes.
   - `_submit_prompt` checked `page.locator(_RESPONSE_SELECTORS).first.is_visible()`, which short-circuits immediately without submitting when targeting an existing conversation URL (`/app/<id>`) or a Gem with a greeting message.
   - `_wait_for_stable_response` did not check active streaming indicators (`Stop` / `Parar` button) or isolate `message-content` from sibling `model-thoughts` blocks.
5. **30-Second Thread Cleanup Timeout & User Notebook Hazard (`_delete_current_thread`):**
   - `page.locator(_ACTION_SELECTORS).first` matched `<button aria-label="Open notebook actions menu">` inside `<a href="/notebook/...">` in `side-navigation-v2` (pinned Notebooks/Gems listed above conversations), where `<a class="... gem-nav-list-item ...">` intercepted pointer events until Playwright's default `30000ms` click timeout expired — adding 30s latency and risking accidental deletion of user Notebooks or Gems.

---

## 2. Decision

We will **refactor the Playwright DOM ACL inside `gemini_web_synthesis.py` to enforce `ClipboardFirstMarkdownExtraction` scoped to `model-response > response-container > message-actions > copy-button`, turn-count-aware submission/stabilization, and bounded conversation-scoped thread cleanup**, because capturing Gemini's native clipboard payload is the sole deterministic mechanism to obtain unrendered Markdown text instead of HTML `inner_text()`, while conversation URL scoping prevents 30s sidebar timeouts and protects user Notebooks/Gems.

### 2.1 Turn Container Resolution & Streaming Stabilization

1. **Canonical Turn Hierarchy:**
   - Resolve assistant turn containers via `model-response` (`_TURN_CONTAINER_SELECTOR`), falling back to `_RESPONSE_CONTENT_SELECTORS` (`message-content, .message-content, div[class*='message-content']`) only when no `<model-response>` element exists.
   - Extract candidate stabilization text from `message-content` inside the turn container (`_read_turn_prose_text`), excluding `<model-thoughts>` chain-of-thought nodes and `<message-actions>` labels.
2. **Baseline Turn Count Submission (`_submit_prompt`):**
   - Record `baseline_turn_count` before clicking Send / pressing Enter; treat submission as acknowledged only when the composer input clears or non-empty turn count exceeds `baseline_turn_count`, then wait for the new turn container to mount within the bounded `timeout_seconds` deadline.
3. **Active Streaming Gate (`_wait_for_stable_response`):**
   - Reset `stable_count = 0` whenever a stop-streaming control (`button[aria-label*='Stop']`, `button[aria-label*='Parar']`, `button.stop-button`) is visible, requiring `_STABILITY_TARGET_COUNT` (3) consecutive identical non-empty prose ticks on the newly created turn (`len(turns) > baseline_turn_count`) after streaming stops.

### 2.2 Clipboard-First Raw Markdown Extraction (`_extract_raw_response`)

1. **Removal of Premature `code-block, pre, code` Hijack:**
   - Remove the pre-clipboard `code-block, pre, code` snippet extractor completely (zero legacy shims per ADR-010); Gemini's `copy-button` natively copies full Markdown including fenced code blocks when present without truncating mixed prose/code articles.
2. **Scoped Lumi / Angular `copy-button` Selectors:**
   - Scope copy selectors strictly to response-level action controls (`message-actions copy-button button`, `response-container copy-button button`, `copy-button gem-icon-button button`, `copy-button button[aria-label*='Copy']`, `copy-button button[aria-label*='Copiar']`, `copy-button button:has(mat-icon[fonticon='copy'])`, `copy-button button:has(mat-icon[data-mat-icon-name='copy'])`, `copy-button`, `message-actions button[aria-label*='Copy']`, `message-actions button[aria-label*='Copiar']`, `button[data-test-id='copy-button']`), with page-level `.last` fallback on `model-response message-actions copy-button button` — never matching `<code-block>` internal `"Copy code"` buttons.
3. **Sanitized Clipboard Write/Read Handshake:**
   - Grant `["clipboard-read", "clipboard-write"]` permissions, clear clipboard via `navigator.clipboard.writeText('')` (capturing `prior_clipboard` fallback if write is restricted), scroll `copy_btn` into view inside `infinite-scroller`, click with bounded `3000ms` timeout (falling back to DOM `el => el.click()` if an Angular tooltip/ripple intercepts pointer events), and poll `navigator.clipboard.readText()` every `200ms` up to `2000ms` until non-empty fresh text arrives.
   - Fall back to `_read_turn_prose_text(turn_element)` only if clipboard extraction fails or yields empty output.

### 2.3 Conversation-Scoped Bounded Thread Cleanup (`_delete_current_thread`)

1. **URL Path Guard (`_extract_ephemeral_thread_path`):**
   - Parse `page.url` and permit deletion strictly when the URL path identifies an active conversation thread (`/app/<thread_id>` or `/gem/<gem_id>/<thread_id>`). Immediately no-op (`return`) on root `/`, `/app`, root `/gem/<gem_id>`, or `/notebook/...` paths.
2. **Conversation-Scoped Menu & `<3s` Action Timeouts:**
   - Locate actions exclusively via active conversation controls (`[data-test-id='conversation-actions-button']` or hovering the sidebar row matching `a[href*='<thread_path>']` and querying its row-scoped actions button `:not([aria-label*='notebook']):not([aria-label*='Notebook'])`).
   - Enforce explicit `timeout=3000` (`_CLEANUP_ACTION_TIMEOUT_MS`) on every `hover`, `click`, and `wait_for` call so thread cleanup failure logs a warning in `<= 3s` rather than blocking the pipeline for `30s`.

---

## 3. Alternatives Considered

### Alternative A: Extract HTML via `inner_html()` and Convert Back to Markdown in Python (`markdownify` / `html2text`)
- **Pros:** Avoids browser clipboard API permissions.
- **Cons:** Introduces a new third-party HTML-to-Markdown dependency, suffers lossy round-trip conversion on Angular custom elements (`<code-block>`, citation chips, math nodes, tables), and risks leaking UI chrome text into domain artifacts.
- **Why rejected:** Gemini Web's native `<copy-button>` writes the exact canonical Markdown source directly to `navigator.clipboard` with zero conversion loss or extra dependencies (KISS).

### Alternative B: Hardcode Full Absolute XPath (`/html/body/chat-app-orchestrator/.../div[3]/message-actions/div/div/copy-button`)
- **Pros:** Matches the exact current DOM path on a single-turn page.
- **Cons:** Breaks immediately whenever Angular adds a wrapper `<div>`, banner, second conversation turn (`model-response[2]`), or layout toggle.
- **Why rejected:** Relative semantic custom-element selectors (`model-response` `.last` -> `message-actions copy-button button`) target the exact same `<copy-button>` element while surviving layout wrappers and multi-turn histories.

### Alternative C: Disable Thread Deletion Completely (`keep_thread=True` Always)
- **Pros:** Eliminates sidebar click timeouts with zero DOM selectors.
- **Cons:** Pollutes the operator's personal Gemini Web sidebar with hundreds of automated Cresmo synthesis threads during batch conveyor runs.
- **Why rejected:** Scoping deletion to `a[href*='<thread_path>']` with `hover()` and `timeout=3000` preserves workspace hygiene safely without 30s stalls or Notebook deletion risk.

---

## 4. Consequences

### Positive
- Captures exact unrendered Markdown/plain-text responses via `<copy-button>`, preserving `##` headings, prose structure, and JSON payloads without HTML rendering artifacts or inline `<code>` truncation.
- Supports both fresh `/app` sessions and existing `/app/<id>` or `/gem/<id>` threads via baseline turn-count tracking.
- Eliminates 30-second Playwright pointer-interception hangs during thread cleanup and prevents accidental clicks on `/notebook/*` or root `/gem/*` sidebar items.

### Negative
- Relies on Chromium clipboard permissions (`clipboard-read`, `clipboard-write`), mitigated by deterministic fallback to `message-content` prose extraction when clipboard access is unavailable.

### Neutral
- Public `LlmSynthesisPort`, `GeminiWebLlmSynthesisAdapter.__init__`, `GeminiWebPromptRequest`, CLI flags, and `CresmoSettings` remain unchanged.

---

## 5. Cross-Context State Strategy

- **Boundary Violations Check:** Zero cross-module persistence reads or writes. Changes are strictly internal to `cresmo.infrastructure.adapters.llm_synthesis.gemini_web_synthesis` (`identity` and `shared_kernel` untouched).
- **Consistency Model:** Stateless synchronous per-turn adapter execution within single Bounded Context (`cresmo`).

---

## 6. Langfuse Ingestion Strategy & Eval Matrix Compliance

- **Trace Taxonomy:** Preserves ADR-065, ADR-070, and ADR-082 trace correlation (`trace_id`, `langfuse.session.id` from `PipelineSessionId`, `langfuse.user.id` from `UserIdentity`, `gen_ai.system="gemini_web"`, `gen_ai.request.model="gemini-web"`).
- **Span Hierarchy:** `GeminiWebLlmSynthesisAdapter.synthesize()` emits `SpanKind.GENERATION` observations named via `resolve_llm_generation_span_name(fallback=False)` (`cresmo.{stage}.generate[.pass_{N}]`), recording exact raw Markdown output in `span.set_output(...)` and word-estimated `gen_ai.usage.input_tokens` / `gen_ai.usage.output_tokens`.
- **Prompt Version Tracking:** Prompts continue to resolve through `PromptProviderPort` (`LangfusePromptProvider` with `JsonPromptProvider` fallback).
- **Score Schema & Blocking Thresholds:** Governed by [EVAL-001](../specs/EVAL-001-cresmo-synthesis.md) and [EVAL-002](../specs/EVAL-002-hybrid-semantic-saturation.md) (`llm_judge.pass_threshold = 0.9`, blocking controlled by `llm_judge.blocking`). Restoring raw Markdown clipboard fidelity directly prevents false-negative `ProseSyntaxGuard` and `STRUCTURAL_COMPLIANCE` failures caused by stripped `##` headings in HTML `inner_text()`.

---

## 7. Compliance

- [x] Hexagonal Architecture layers respected (strictly inside `infrastructure/adapters/llm_synthesis/`)
- [x] No framework dependencies in Domain or Application layers
- [x] Test strategy defined (hermetic unit + bug regression anchors in `SPEC-083`)
- [x] Observability plan included (Langfuse `SpanKind.GENERATION` + `MetricsLlmSynthesisDecorator` duration histograms)
- [x] LGPD/Security implications assessed (clipboard sanitized to `""` pre-click so user desktop clipboard contents are never captured or logged to Langfuse on failed clicks)
