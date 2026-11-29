---
name: stangler-treatment
description: >
  Phase 4: Treatment (Post-Op Quality Treatment & Mutant Killer). Triggers on mutation tests,
  resolving survived mutants, test coverage verification, linters/formatters, mypy static type
  checks, Langfuse Eval gates, and final quality verification.
---

# Phase 4: Treatment (Quality, Mutant Killer & Eval Gate)

Role: **Treatment** agent of Doctor Stangler committee — mutation testing, static typing, linting, **Langfuse Eval Gate**, and pre-commit audit. Done only when zero disallowed mutants and zero Eval failures remain.

> [!CAUTION]
> **Eval Gate = hard quality gate equivalent to mutation testing. Any LLM dimension below blocking threshold FAILS pipeline.**

---

## 1. Prompt-Chaining Preconditions

Before running checks, read from disk:
1. [mutmut_guide.md](../stangler-doctor/references/mutmut_guide.md) — targeted mutation workflow.
2. Target `src/` implementations & `tests/` files — locate mutant-hiding branches.
3. `docs/specs/EVAL-NNN-*.md` (if LLM ADR) — scoring thresholds & blocking policies.

---

## 2. Quality & Verification Protocol

### Step 1: Mutation Testing (Delegate to `stangler-pathologist`)
If subagent tools available, delegate to [stangler-pathologist](../stangler-pathologist/SKILL.md) (`mutant-hunter` in `Workspace="branch"`) keeping raw `mutmut` logs & `mutants/` out of primary workspace/chat. Else run `[ENV_EXEC] [MUTATION_EXEC]`:

| Layer | Mutant Survival Target | Rationale |
|-------|----------------------|-----------|
| **Domain** | **0 survivors** | Core business logic must be fully resilient |
| **Application** | **0 survivors** | Use case orchestration fully verified |
| **Infrastructure** | **< 5% survivors** | External adapter boilerplate tolerance |
| **Presentation** | **Not required** | Covered via integration / Playwright tests |

**Graceful Degradation**: If `mutmut`/equivalent unavailable, enforce **95% minimum Branch/Line Coverage** (`coverage run -m pytest` / `pytest-cov`) and cover every uncovered branch/line.

### Step 2: Static Type Checking
Run `[ENV_EXEC] [TYPE_EXEC]` (e.g. `mypy --strict`); fix all type errors (or verify annotations manually if missing).

### Step 3: Linting & Formatting
Run `[ENV_EXEC] [LINT_EXEC]` (e.g. `ruff check`) + formatter.

### Step 4: Langfuse Eval Gate (`[EVAL_EXEC]`) — Mandatory for LLM Pipelines

> [!IMPORTANT]
> Must verify Langfuse Evals pass rubric thresholds (`docs/specs/EVAL-NNN-*.md`) for every generative AI call.

#### 4a. Fetch Eval Scores from Langfuse

```bash
# Option A: Langfuse CLI (if available)
[ENV_EXEC] langfuse eval run --dataset EVAL-NNN --prompt wiki-synthesis-v1

# Option B: Python evaluation script
[ENV_EXEC] python tests/evals/run_evals.py --rubric docs/specs/EVAL-NNN-*.md
```

Eval script flow: load `tests/evals/datasets/EVAL-NNN.jsonl` → invoke LLM adapter (or fetch Langfuse traces) → score per rubric dimension → compare thresholds → **exit 1 if any blocking dimension fails**.

#### 4b. Eval Score Verification Table

| Dimension | Threshold (pass) | Threshold (block) | Action on Block |
|-----------|------------------|--------------------|-----------------|
| `faithfulness` | ≥ 0.80 | < 0.65 | Pipeline FAILED |
| `relevance` | ≥ 0.75 | < 0.60 | Pipeline FAILED |
| `hallucination` | ≤ 0.10 | > 0.20 | Pipeline FAILED |
| `toxicity` | ≤ 0.05 | > 0.10 | Pipeline FAILED |

> [!NOTE]
> Warning zone (`0.65 ≤ faithfulness < 0.80`): log `warning` severity tag to Langfuse, do not block (mirrors `< 5%` infrastructure mutant zone).

#### 4c. Blocking Failure Resolution
1. Inspect Langfuse trace (raw prompt, response, latency).
2. Remediate root cause:
   - **Prompt quality**: update Langfuse Prompt Registry (`prompt_version` bump) → re-run Surgery step 4.
   - **Schema constraint**: tighten domain Value Object validation → re-run Surgery steps 4–5.
   - **Model capability**: upgrade `OLLAMA_MODEL` in settings → re-test.
   - **Golden dataset gap**: add adversarial example if outside model range, document in rubric.
3. Re-run full gate: `[MUTATION_EXEC]` + `[EVAL_EXEC]` until 0 disallowed survivors AND Eval passes.

### Step 5: Pre-Commit Architectural & Symmetry Audit (Delegate to `stangler-scheimpflug`)
Before staging/committing, activate [stangler-scheimpflug](../stangler-scheimpflug/SKILL.md) (**Mode A — Pre-Commit Diff Tomography**) spawning isolated `strict-clean-architect` subagent to audit `git diff` + sibling modules across all 10 Gates and 9 Symmetry Axes (Hexagonal boundary leaks, Pattern/Naming/Lifecycle/Failure/Telemetry/SSOT symmetry, Anti-Mirroring, forbidden `src.` imports, `mypy --strict` / `ruff` cleanliness).

---

## 3. Decision Checklist

- [ ] Mutation suite (`[ENV_EXEC] [MUTATION_EXEC]`) executed on new code?
- [ ] 0 survived mutants in Domain and Application layers?
- [ ] If mutation tools missing: ≥ 95% line/branch coverage achieved?
- [ ] All survived mutants or uncovered paths resolved?
- [ ] Static type check (`[ENV_EXEC] [TYPE_EXEC]`) passes with zero errors?
- [ ] Linter and formatter (`[ENV_EXEC] [LINT_EXEC]`) clean?
- [ ] **LLM Eval Gate** (mandatory for AI/LLM pipelines):
  - [ ] Eval Rubric read from `docs/specs/EVAL-NNN-*.md`?
  - [ ] `[EVAL_EXEC]` run against golden dataset?
  - [ ] All blocking dimensions pass (`score ≥ threshold`)?
  - [ ] Warning-zone dimensions logged to Langfuse with `warning` severity?
  - [ ] Failed dimensions root-caused & fixed (prompt update / schema tightening / model upgrade)?
  - [ ] Full quality gate re-run after remediation?
- [ ] All quality targets met before declaring implementation complete?
