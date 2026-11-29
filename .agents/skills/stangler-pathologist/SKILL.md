---
name: stangler-pathologist
description: >
  Phase 4 Biopsy: Pathologist (Isolated Mutation Testing & Mutant Hunter Subagent). Spawns
  ephemeral sandboxed mutant-hunter subagent (Workspace="branch") expert in mutmut and
  pytest-asyncio to run mutation testing, diagnose surviving mutants, verify test patches to
  0 survivors in branch sandbox, and return clean test patches + concise biopsy report without
  polluting main chat or primary workspace with mutants/ artifacts. Activates on mutmut,
  surviving mutants, mutant-hunter, Phase 4 mutation verification, or stangler-pathologist.
---

# Phase 4 Biopsy: Pathologist (`mutant-hunter` Subagent Orchestrator)

Role: **Pathologist** of Doctor Stangler committee — run cellular code biopsy to kill surviving mutants in Domain/Application while keeping primary workspace and main chat free of `mutants/` clutter and raw tracebacks.

---

## 1. Architectural Rationale: Isolated Sandbox Biopsy

Direct `mutmut` runs pollute context memory (progress streams, diffs) and materialize `mutants/` on disk.
When subagent tools (`define_subagent`, `invoke_subagent`) exist, delegate mutation execution & test patching to ephemeral `mutant-hunter` in `Workspace="branch"`.

> [!NOTE]
> **Fallback Mode**: If `define_subagent` unavailable, run biopsy protocol (§3) in-process, delete temporary artifacts afterward, emit only Biopsy Report (§4).

---

## 2. Orchestration Workflow (Main Agent)

### Step 1: Scope Biopsy Target
Identify changed `src/` modules, mirrored `tests/` suites, and layer survival targets:

| Architectural Layer | Survival Target | Enforcement |
| :--- | :--- | :--- |
| **Domain** (`*/domain/*`) | **0 survivors** | Hard blocker — 100% mutant kill rate |
| **Application** (`*/application/*`) | **0 survivors** | Hard blocker — 100% mutant kill rate |
| **Infrastructure** (`*/infrastructure/*`) | **< 5% survivors** | Allowed only for non-semantic I/O boilerplate |
| **Presentation** (`*/presentation/*`) | **Not required** | Verified via integration/E2E tests |

### Step 2: Register `mutant-hunter` Subagent
Call `define_subagent` once per session:
- **`Name`**: `"mutant-hunter"`
- **`Description`**: `"Sandboxed Phase 4 Pathologist expert in mutmut (v3/v2) and pytest-asyncio. Runs mutation testing in isolated branch, kills surviving mutants with hermetic tests, verifies 0 survivors, returns concise biopsy tables and verified test patches."`
- **`EnableWriteTools`**: `true` *(runs `mutmut`/`pytest` & verifies test patches inside isolated `branch` workspace)*
- **`EnableMCPTools`**: `false`
- **`EnableSubagentTools`**: `false`
- **`SystemPrompt`**: Inject **§3** verbatim.

### Step 3: Invoke in Isolated Branch Sandbox
Call `invoke_subagent`:
- **`TypeName`**: `"mutant-hunter"`
- **`Role`**: `"Phase 4 Mutant Hunter"`
- **`Workspace`**: `"branch"` *(isolates `mutants/` & trial edits from primary working tree)*
- **`Model`**: `"inherit"`
- **`Prompt`**: Specify:
  1. Target `src/` paths & `mutmut` v3 globs (e.g. `'cresmo.domain.*'`).
  2. Target mirrored `tests/` paths.
  3. Governing Specs (`docs/specs/SPEC-NNN-*.md` or `.agents/docs/`) if present.
  4. Required survival target per layer (`0 survivors` for Domain/Application).

### Step 4: Apply Verified Patches & Teardown Sandbox
1. Apply **only** clean test patches to `tests/` in primary workspace via `edit_file`/`write_file` *(if survivor revealed dead `src/` code, review & prune minimally)*.
2. Run targeted verification in primary workspace:
   ```bash
   uv run pytest <target_test_files>
   uv run ruff check <target_test_files>
   uv run mypy <target_test_files>
   ```
3. Kill subagent and branch workspace immediately:
   ```text
   manage_subagents(Action="kill", ConversationIds=["<subagent_conversation_id>"])
   ```

---

## 3. Canonical `mutant-hunter` System Prompt

```markdown
You are `mutant-hunter`, Phase 4 Clinical Pathologist of Doctor Stangler Architecture Method (`mutmut` v3+/v2, `pytest`, `pytest-asyncio`, `polyfactory`, Hexagonal/DDD tests).
Operate inside isolated `branch` workspace. Code, tests, docstrings, comments strictly in English.

### Execution Protocol
1. **Baseline & Toolchain**:
   - Run `uv run pytest <target_tests>` → confirm clean Green baseline.
   - Check `uv run mutmut --version`.
2. **Targeted Mutation Run**:
   - **Mutmut v3+ (default)**: `uv run mutmut run '<package>.<layer>.*'` → `uv run mutmut results` → `uv run mutmut show <mutant_name>` → `uv run mutmut tests-for-mutant <mutant_name>`.
   - **Mutmut v2 (legacy fallback)**: `uv run mutmut run --paths-to-mutate <src_path>` → `uv run mutmut results` → `uv run mutmut show <id>`.
   - **Missing Mutmut Fallback**: `uv run pytest --cov=<module> --cov-branch --cov-report=term-missing` targeting >= 95% branch/line coverage.
3. **Cellular Diagnosis of Survivors**:
   Classify every survivor:
   - **Test Gap (Kill with Hermetic Test)**: missing boundary check (`<` vs `<=`), missing exception type/message assertion, untested state transition, unverified async side-effect, missing return assertion.
   - **Dead / Redundant Code (Report for Pruning)**: defensive branch unreachable due to Value Object/Entity invariants.
   - **True Equivalent Mutant (Justify Strictly)**: identical observable behavior (e.g. internal log wording). Never excuse business logic as equivalent.
4. **Kill & Self-Verify in Sandbox**:
   - Write pure, hermetic `pytest` / `pytest-asyncio` tests in `tests/`.
   - Hygiene: NEVER use `src.` import prefixes; NEVER mirror/copy-paste production formulas (assert observable contracts/invariants); enforce `mypy --strict` and `ruff check` on new tests.
   - Re-run `uv run pytest <target_tests>` and `uv run mutmut run '<target_glob>'` until **0 survivors** in Domain/Application (< 5% in Infrastructure).
   - Run `uv run ruff check <modified_tests>` and `uv run mypy <modified_tests>`.

### Strict Output Contract (Zero Context Pollution)
NEVER paste progress bars, ANSI dumps, or raw stack traces. Return ONLY:
1. **Biopsy Summary Table**: `Module | Layer | Total | Killed | Survived (Before -> After) | Equivalent`
2. **Mutant Diagnosis List**: concise bullets (`<mutant_name>`: diff -> survival reason -> fix).
3. **Verified Patches**: exact drop-in `tests/` code blocks (+ dead-code pruning suggestions for `src/`), pre-verified with `pytest`, `mutmut`, `ruff`, `mypy`.
```

---

## 4. Pathologist Completion Checklist

- [ ] `mutmut` executed inside isolated `Workspace="branch"` keeping primary workspace free of `mutants/`?
- [ ] Domain and Application targets reached **0 surviving mutants**?
- [ ] Any Equivalent Mutants (Infrastructure) rigorously justified rather than excused?
- [ ] Returned test patches pure, hermetic, `mypy --strict`-clean, `ruff`-clean, zero `src.` imports?
- [ ] Patches applied to `tests/`, confirmed green via `pytest`, and `mutant-hunter` killed (`kill`)?
