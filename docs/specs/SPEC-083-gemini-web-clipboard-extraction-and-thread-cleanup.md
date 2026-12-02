# SPEC-083: Gemini Web Angular v2 Clipboard-First Markdown Extraction & Conversation-Scoped Thread Cleanup

- **Linked ADR:** [ADR-083](../adr/ADR-083-gemini-web-clipboard-extraction-and-thread-cleanup.md)
- **Status:** Accepted
- **Date:** 2026-12-01
- **Bounded Context:** `cresmo` (Infrastructure — `gemini_web_synthesis.py`)

---

## 1. Overview & Objectives

Specify deterministic Playwright DOM translation rules for `GeminiWebLlmSynthesisAdapter` so Gemini Web Angular v2 responses (`model-response > response-container > message-actions > copy-button`) are extracted as exact raw Markdown via clipboard rather than HTML `inner_text()` or truncated inline `<code>` tags, while bounding ephemeral conversation cleanup to `<3s` and protecting user Notebooks/Gems.

---

## 2. Bounded Context & Invariants

- **Value Object:** `GeminiWebPromptRequest` (`frozen=True, slots=True`, unchanged from `SPEC-082`):
  - `prompt_text.strip()` non-empty (`ValueError`).
  - `url.strip()` non-empty (`ValueError`).
  - `timeout_seconds >= 1.0` (`ValueError`).
- **ACL Helper Invariant (`_extract_ephemeral_thread_path`):**
  - Accepts URL strings; returns `/app/<thread_id>` or `/gem/<gem_id>/<thread_id>` iff a concrete conversation thread segment exists.
  - Rejects root `/`, `/app`, `/app/`, root `/gem/<gem_id>`, `/notebook/<id>`, and non-Gemini paths by returning `None`.

---

## 3. Test Strategy Classification

- **Unit & Regression Tests (`tests/cresmo/unit/infrastructure/test_gemini_web_adapter.py`):**
  - Pure, hermetic Playwright `MagicMock` DOM trees simulating Angular v2 `model-response` (`message-content`, `model-thoughts`, `code-block`, `message-actions > copy-button > gem-icon-button > button`), clipboard permissions/polling, existing-thread baseline counts, active `Stop` button streaming, and `side-navigation-v2` notebook vs. conversation rows.
- **Mutation Verification (`mutmut`):**
  - Target `< 5%` surviving mutants in `gemini_web_synthesis.py` (0 survivors on core extraction and thread-path guards).
- **LLM Evals:**
  - Governed by frozen rubrics in [EVAL-001](./EVAL-001-cresmo-synthesis.md) and [EVAL-002](./EVAL-002-hybrid-semantic-saturation.md).

---

## 4. Acceptance Criteria (`AC-01` .. `AC-06`)

### `AC-01` — Turn Container Scope & Thought Exclusion (`model-response` -> `message-content`)
- **Given** a Gemini Web page containing one or more `<model-response>` elements with nested `<model-thoughts>`, `<message-content>`, and sibling `<message-actions><copy-button>`,
- **When** `_wait_for_stable_response` polls for response completion,
- **Then** stabilization compares prose strictly from `<message-content>` (ignoring `<model-thoughts>` text), and passes the enclosing `<model-response>` element to `_extract_raw_response` so sibling `<message-actions><copy-button>` is reachable.

### `AC-02` — Clipboard-First Raw Markdown Extraction Without `code-block` Hijack
- **Given** a `<model-response>` whose prose contains inline `<code>` or `<code-block>` snippets alongside Markdown headings (`## Heading`) and a visible `message-actions copy-button button` (`fonticon="copy"` / `data-mat-icon-name="copy"` / `aria-label="Copy"` or `"Copiar"`),
- **When** `_extract_raw_response` executes,
- **Then** it grants `["clipboard-read", "clipboard-write"]`, clears prior clipboard state via `navigator.clipboard.writeText('')`, scrolls `copy-button` into view, clicks the response-level `copy-button` (never a `<code-block>` `"Copy code"` button, falling back to `evaluate("el => el.click()")` if pointer-intercepted), polls `navigator.clipboard.readText()`, and returns the full raw Markdown payload without truncating to `code-block, pre, code`.

### `AC-03` — Stale Clipboard Protection & Prose Fallback
- **Given** clipboard write-clear fails or `copy-button` click fails to populate new clipboard text within `2000ms` (or clipboard permissions raise an error),
- **When** `_extract_raw_response` exhausts clipboard polling,
- **Then** it never returns pre-existing stale desktop clipboard text and cleanly falls back to `_read_turn_prose_text(turn_element)` (`message-content` inner text).

### `AC-04` — Baseline Turn-Count Submission on Existing Threads & Gems
- **Given** `request.url` points to an existing conversation (`https://gemini.google.com/app/d1c10a1c172d9e7d`) or Gem already displaying `N >= 1` prior `<model-response>` elements,
- **When** `_submit_prompt` and `_wait_for_stable_response` run,
- **Then** `_submit_prompt` still clicks Send / presses Enter (instead of returning early because `.first.is_visible()` is `True`) and `_wait_for_stable_response` waits specifically for turn `N + 1` (`len(turns) > baseline_turn_count`).

### `AC-05` — Active Streaming (`Stop` Button) Stabilization Guard
- **Given** Gemini Web pauses token emission across 3 consecutive poll ticks while the streaming Stop button (`button[aria-label*='Stop']` / `button[aria-label*='Parar']` / `button.stop-button`) remains visible,
- **When** `_wait_for_stable_response` polls,
- **Then** `stable_count` remains `0` until the Stop button disappears and `<message-content>` stabilizes for 3 consecutive post-stream ticks.

### `AC-06` — Conversation-Scoped Thread Cleanup & Notebook/Gem Protection (`<= 3s` Timeout)
- **Given** `keep_thread=False` after capturing a response,
- **When** `_delete_current_thread(page)` runs:
  1. If `page.url` is `/notebook/...`, root `/gem/<gem_id>`, `/app`, or `/` (no conversation thread slug), it returns immediately without clicking any sidebar or menu element.
  2. If `page.url` is `/app/<thread_id>` (or `/gem/<gem_id>/<thread_id>`), it hovers the matching `a[href*='<thread_path>']` conversation item (or uses active `conversation-actions`), never clicks any `button[aria-label*='notebook']`, and passes explicit `timeout=3000` on every `hover`/`click`/`wait_for` call so any DOM mismatch logs a warning within `3s` instead of `30s`.

---

## 5. Boundary Conditions & Exception Mapping

| Scenario | Input / DOM State | Expected Behavior / Exception |
| :--- | :--- | :--- |
| Short valid clipboard output | Clipboard updated from `""` to `"## Sim"` (6 chars) | Returned verbatim from clipboard (no arbitrary `> 10` char rejection) |
| Stale clipboard on failed click | `writeText('')` blocked, prior clipboard `"old"`, post-click `"old"` | Rejected as stale; falls back to `_read_turn_prose_text` |
| Empty response after timeout | `0` new turns or empty `message-content` across `timeout_seconds` | Raises `LLMInfrastructureError("Failed to capture response from Gemini Web.")` |
| Notebook sidebar item present | First sidebar button has `aria-label="Open notebook actions menu"` | Ignored completely; never clicked |
| Pointer-intercepted cleanup | Conversation delete button obstructed | Fails within `timeout=3000`, logs `logger.warning`, still returns synthesized text |

---

## 6. Regression Anchors

1. **Regression Anchor 1 (Inline `<code>` Truncation + Sibling `<copy-button>` Miss):**
   - Reproduce a `<model-response>` containing `message-content` (`"Rendered Heading\nParagraph with identifier_alpha_123 inline code"`) where `<code>identifier_alpha_123</code>` is visible (`> 10` chars) and sibling `message-actions > copy-button > gem-icon-button > button[aria-label='Copy']` copies `"## Rendered Heading\n\nParagraph with `identifier_alpha_123` inline code"`. Assert full Markdown with `## Rendered Heading` is returned instead of `"identifier_alpha_123"` or `"Rendered Heading..."`.
2. **Regression Anchor 2 (`Open notebook actions menu` 30s Pointer-Interception Hang):**
   - Reproduce `side-navigation-v2` with `<a href="/notebook/40388fa4-764e-49b7-9452-5439947f89c4">` + `<button aria-label="Open notebook actions menu">` listed before `<a href="/app/d1c10a1c172d9e7d">`. Assert `_delete_current_thread` never clicks the notebook button, hovers `a[href*='/app/d1c10a1c172d9e7d']`, and passes `timeout=3000` on all clicks.

---

## 7. Observability & Telemetry Assertions

- `GeminiWebLlmSynthesisAdapter.synthesize()` continues emitting `SpanKind.GENERATION` spans via `TelemetryPort` with `gen_ai.system="gemini_web"`, `gen_ai.request.model="gemini-web"`, and exact clipboard-extracted Markdown recorded in `span.set_output(...)`.
- `MetricsLlmSynthesisDecorator` records `MetricName.LLM_SYNTHESIS_REQUEST_DURATION` without 30-second phantom tail latency from failed sidebar clicks.
