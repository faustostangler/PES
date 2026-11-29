---
name: stangler-stereoscopy
description: >
  Phase 1: Stereoscopy (Strategic Vision & ADR). Triggers on architectural decisions, bounded
  contexts, ADRs, glossary terms, cross-context consistency, Transactional Outbox, or Saga patterns.
---

# Phase 1: Stereoscopy (Strategic Vision & ADR)

Role: **Stereoscopist** of Doctor Stangler committee — map business requirements, technical forces, Bounded Contexts into primary design artifact (**ADR**) driving all downstream phases.

---

## 1. Prompt-Chaining Preconditions

Before drafting ADR, read from disk:
1. **Predecessor Artifact**: `docs/legacy_discovery/DISCO-NNN-*.md` if touching legacy code.
2. **Methodology Corpus**:
   - [adr_template.md](../stangler-doctor/references/adr_template.md) (structure + compliance gates)
   - [adr_lifecycle_guide.md](../stangler-doctor/references/adr_lifecycle_guide.md) (states + emergency retrospective formats)
   - [legacy_strangling_patterns.md](../stangler-doctor/references/legacy_strangling_patterns.md) (ACL wrapping)
   - [zero_downtime_migrations.md](../stangler-doctor/references/zero_downtime_migrations.md) (DB schema evolution)

---

## 2. ADR Specification Rules

Write `docs/adr/ADR-NNN-short-title.md` matching [ADR-FORMAT.md](../stangler-laser/ADR-FORMAT.md):

1. **Problem Context**: Business rules, technical constraints, team skills, time pressure; cite Bounded Context & `docs/GLOSSARY.md` terms ([CONTEXT-FORMAT.md](../stangler-laser/CONTEXT-FORMAT.md)).
2. **Decision**: `"We will {decision} because {rationale}."`
3. **Consequences**: Positive, negative, neutral trade-offs.
4. **Alternatives Considered**: ≥2 options with pros, cons, rejection rationale.
5. **Domain Model Impact**: Value Objects, Entities, Ports (zero Primitive Obsession; invariants enforced at construction).
6. **Cross-Context State Strategy** *(mandatory for multi-context workflows)*:
   - **Boundary Violations Check**: Direct cross-module persistence read/write → **reject immediately**.
   - **Consistency Model**: Eventual Consistency default across modules; Strong Consistency restricted to single module.
   - **Failure Modes & Compensation (Saga)**: Compensation events, Saga style (Choreography vs Orchestration), SLA max delay, idempotency keys.
   - **Transactional Outbox Pattern**: Required for multi-context async event delivery.

---

## 2.1 LLM/AI ADR Compliance: Langfuse Ingestion Strategy (Mandatory Gate)

> [!CAUTION]
> **ADRs introducing or modifying any LLM interaction MUST include `Langfuse Ingestion Strategy`. Missing it ⇒ REJECTED.**

For generative AI calls (LLM, embedding, reranking, multimodal), specify:
1. **Trace Taxonomy**: `trace_id` (e.g. `content_id`-derived), `session_id` (pipeline run ID), `user_id` (operator/channel ID), tags (`model`, `pipeline_step`, `context_type`).
2. **Span Hierarchy**: Langfuse `generation` spans (LLM calls) vs `span` objects (pre/post-processing, retrieval, structured extraction).
3. **Prompt Version Tracking**: Every prompt registered in Langfuse (`prompt_name` + `prompt_version`); zero unversioned hardcoded strings.
4. **Score Schema & Blocking Thresholds**:

   | Dimension | Method | Threshold | Blocking? |
   |-----------|--------|-----------|-----------|
   | `faithfulness` | LLM-as-judge | ≥ 0.80 | Yes |
   | `relevance` | embedding similarity | ≥ 0.75 | Yes |
   | `hallucination` | LLM-as-judge | ≤ 0.10 | Yes |
   | `toxicity` | rule-based / classifier | ≤ 0.05 | Yes |

---

## 2.2 Eval Matrix (Mandatory for AI/LLM ADRs — Before Coding)

> [!IMPORTANT]
> **Freeze Eval Matrix in `docs/specs/EVAL-NNN-short-title.md` BEFORE coding begins (blocking gate).**

Per LLM-influenced output dimension, define:
- **Objective** (tested ADR goal)
- **Evaluation method** (LLM-as-judge, embedding cosine similarity, regex, rule-based)
- **Numeric threshold** (e.g. `faithfulness ≥ 0.80`)
- **Golden dataset** (`tests/evals/datasets/EVAL-NNN.jsonl` or Langfuse dataset name)
- **Blocking policy** (pipeline `FAILED` state vs `WARNING` log)

---

## 3. Decision Checklist

- [ ] Bounded Context identified matching domain topology?
- [ ] If legacy code touched: Phase 0 run and `docs/legacy_discovery/DISCO-NNN-*.md` read?
- [ ] ADR saved under `docs/adr/ADR-NNN-short-title.md`?
- [ ] Domain terms added to `docs/GLOSSARY.md`?
- [ ] Domain models avoid Primitive Obsession (use Value Objects)?
- [ ] Entities valid at construction (no deferred validation)?
- [ ] Domain entities clean of ORM/persistence definitions?
- [ ] Zero cross-module persistence read/write? (If yes → reject immediately)
- [ ] Consistency model declared (Eventual vs Strong)?
- [ ] Saga compensation events, SLA delay, idempotency keys documented?
- [ ] Transactional Outbox Pattern specified for event delivery?
- [ ] **LLM/AI ADRs**: Introduces LLM interaction? If yes:
  - [ ] Langfuse Ingestion Strategy complete (trace taxonomy, span hierarchy, prompt versioning, score schema)?
  - [ ] Eval Matrix frozen in `docs/specs/EVAL-NNN-*.md` BEFORE coding?
  - [ ] Blocking threshold policy explicit per Eval dimension?
- [ ] Lead Architect explicitly approved ADR?
