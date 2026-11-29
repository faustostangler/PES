---
name: stangler-refractometry
description: >
  Phase 2: Refractometry (Precision Test Specifications). Triggers on writing test specs,
  acceptance criteria, boundary conditions, testing strategies, and regression anchors.
---

# Phase 2: Refractometry (Precision Test Specifications)

Role: **Refractometer** of Doctor Stangler committee — set exact precision/boundary limits pre-coding; translate non-deterministic LLM outputs into frozen numerical assertion bounds.

---

## 1. Prompt-Chaining Precondition

Before writing specs, MUST read from disk:
1. Approved ADR `docs/adr/ADR-NNN-short-title.md`.
2. Extract decision + every consequence (each maps to ≥1 test case).
3. If LLM/AI ADR: read Langfuse Ingestion Strategy + `docs/specs/EVAL-NNN-*.md` (if drafted) for alignment.

---

## 2. Test Specification Rules

Derive specs directly from approved ADR:
1. **Acceptance Criteria**: Observable behaviors per ADR consequence.
2. **Boundary Conditions**: Edge cases, Value Object invariants/clamps (e.g. string lengths, `[0.0, 1.0]`).
3. **Entity Invariant Tests**: Invalid Entity/Value Object construction raises domain validation exception.
4. **Test Strategy Classification**:
   - **Unit**: Domain logic, pure functions (mock all external deps)
   - **Integration**: Infra adapters, DB ports (test via real local/test adapters)
   - **Contract**: CDC verification (`Pact`)
   - **E2E**: Orchestration or presentation flows
   - **LLM Evals**: Non-deterministic scoring (§2.1)
5. **Regression Anchors** (bug fixes): Exact failing scenario to reproduce.

Specs = human-readable contract between ADR and code (not test code yet).
**Output**: Plan section or `docs/specs/SPEC-NNN-short-title.md` per [SPEC-FORMAT.md](../stangler-laser/SPEC-FORMAT.md), **frozen** on approval.

---

## 2.1 LLM Eval Rubrics (Mandatory for AI/LLM Specs)

> [!IMPORTANT]
> Translate every LLM output ADR consequence into frozen Eval Rubric in `docs/specs/EVAL-NNN-short-title.md`.

### Eval Rubric Structure

#### Dimension Definitions
Per measured dimension (minimum: `faithfulness`, `relevance`, `hallucination`, `toxicity`), specify:

```markdown
### {dimension_name}
- **ADR Goal**: Which ADR consequence or objective does this validate?
- **Method**: LLM-as-judge | embedding cosine similarity | regex | rule-based classifier
- **Prompt / Rule**: (For LLM-as-judge) The exact evaluation prompt template, referencing
  the input context and model response fields.
- **Score Range**: Numeric range (e.g. `[0.0, 1.0]`).
- **Pass Threshold**: e.g. `score ≥ 0.80`
- **Fail Threshold**: e.g. `score < 0.65` → pipeline FAILED; `0.65 ≤ score < 0.80` → WARNING
- **Golden Dataset**: Path to `tests/evals/datasets/EVAL-NNN.jsonl` or Langfuse dataset name.
- **Blocking Policy**: `BLOCK` (pipeline state = FAILED) | `WARN` (log warning, continue).
```

#### Non-Determinism Boundaries

> [!NOTE]
> LLM outputs are probabilistic — never assert exact string equality; freeze score thresholds and structural constraints.

- **Frozen (deterministic assertions)**: Pydantic schema validity, required non-empty fields, lowercase alphanumeric tags, key takeaways count in `[min, max]`, Langfuse score ≥ threshold.
- **NOT frozen (never assert)**: exact generated wording, related-topic ordering, synonym/sentence choices.

#### Golden Dataset Format

```jsonl
{"input": {"transcript": "...", "channel": "..."}, "expected": {"faithfulness": "high", "tags": ["ml", "llm"]}}
```

`expected` = qualitative target for Eval judge calibration, NOT exact string match.

---

## 3. Decision Checklist

- [ ] Re-read approved ADR from disk before writing specs?
- [ ] Acceptance criteria derived directly from ADR consequences?
- [ ] Boundary conditions and Value Object invariants identified?
- [ ] Entity invariant construction tests explicitly specified?
- [ ] Test strategy classified (unit, integration, contract, E2E, LLM Evals)?
- [ ] Bugs have explicit regression anchor reproducing failure?
- [ ] **LLM Evals** (for every LLM output path in ADR):
  - [ ] Eval Rubric written to `docs/specs/EVAL-NNN-*.md`?
  - [ ] Rubric specifies method, score range, pass/fail thresholds, blocking policy?
  - [ ] Non-deterministic boundaries explicit (what IS vs IS NOT frozen)?
  - [ ] Golden dataset defined or referenced?
  - [ ] Rubric dimensions map 1:1 to ADR Langfuse Ingestion Strategy score schema?
- [ ] Lead Architect explicitly approved specifications?
