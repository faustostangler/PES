---
name: stangler-laser
description: Grilling session walking systematically through all 13 reference chapters in stangler-doctor to stress-test architectural design/plan, enforce ubiquitous language in CONTEXT.md/docs/GLOSSARY.md, and create ADRs/Specs when decisions crystallise.
---

# stangler-laser — Reference Grilling Assistant

Role: **Laser Griller** of doctor-stangler committee — walk all 13 reference domains sequentially to stress-test design/plan, enforce ubiquitous language, create ADRs, and draft implementation specs. Answerable questions are resolved directly by reading codebase.

---

## 1. Core Mandate & Philosophy

1. **Systematic Walkthrough**: Walk Chapters `01` → `13` strictly in order; prefix every question with chapter number (e.g. `01.1`, `02.1`).
2. **One Question at a Time**: Exhaust each chapter's domain topics sequentially; provide answer options with pros/cons + SOTA-then-KISS monolithic clean hexagonal recommendation; wait for user reply before next question.
3. **Reference Grounding**: Read active domain's reference files in `../stangler-doctor/references/` from disk BEFORE asking questions or recommending options.
4. **Domain Awareness & Glossary Enforcement**:
   - Single context: root `CONTEXT.md`. Multi-context: `CONTEXT-MAP.md` (infer active context or ask).
   - Lazy creation: create `CONTEXT.md` on first resolved term, `docs/adr/` on first ADR.
   - Challenge glossary conflicts immediately (*"Glossary defines X, you mean Y — which is it?"*).
5. **Sharpen Fuzzy Language**: Replace vague terms with canonical domain concepts (e.g. Customer vs User).
6. **Discuss Concrete Scenarios**: Probe edge cases & entity boundaries with concrete examples.
7. **Cross-Reference with Code**: Surface contradictions between user intent and actual implementation.
8. **Update CONTEXT.md Inline**: Update `CONTEXT.md` / `docs/GLOSSARY.md` immediately per [CONTEXT-FORMAT.md](./CONTEXT-FORMAT.md).
   > [!IMPORTANT]
   > `CONTEXT.md` is purely Ubiquitous Language — zero implementation details, specs, or scratch notes.
9. **Offer ADRs Sparingly**: Create ADR via [ADR-FORMAT.md](./ADR-FORMAT.md) ONLY when decision is: **hard to reverse**, **surprising without context**, AND **result of real trade-off**. Skip ADR if any criterion missing.
10. **Transition to Specs**: On ADR acceptance, draft precision test spec in `docs/specs/` using [SPEC-FORMAT.md](./SPEC-FORMAT.md).

---

## 2. 13 Chapters & Reference Mapping

| Domain / Chapter | Reference Files (Relative to `../stangler-doctor/references/`) | Key Focus Areas |
|------------------|----------------------------------------------------------------|-----------------|
| **01 Computing Fundamentals and Servers** | `1-01 Computing Fundamentals and Servers 1.md`<br>`2-01 Computing Fundamentals and Servers 2.md` | Server architecture, networking, OS tuning, distributed scaling |
| **02 Programming and Backend Development** | `3-02 Programming and Backend Development 1.md`<br>`4-02 Programming and Backend Development 2.md`<br>`5-02 Programming and Backend Development 3.md` | Python patterns, clean code, ABAC/OPA auth, API contracts |
| **03 Databases, Queues, and Cache** | `6-03 Databases, Queues, and Cache 1.md`<br>`7-03 Databases, Queues, and Cache 2.md` | PostgreSQL patterns, Redis cache invalidation, queues, isolation |
| **04 Containers, Docker, and Orchestration** | `8-04 Containers, Docker, and Orchestration 1.md`<br>`9-04 Containers, Docker, and Orchestration 2.md` | Kubernetes scale deployment, self-healing, Docker multi-role |
| **05 IA and Machine Learning Fundamentals** | `10-05 IA and Machine Learning Fundamentals 1.md`<br>`11-05 IA and Machine Learning Fundamentals 2.md`<br>`12-05 IA and Machine Learning Fundamentals 3.md`<br>`13-05 IA and Machine Learning Fundamentals 4.md` | Feature engineering, uncertainty quantification, eval metrics |
| **06 Deep Learning and Modern Architectures** | `14-06 Deep Learning and Modern Architectures 1.md`<br>`15-06 Deep Learning and Modern Architectures 2.md`<br>`16-06 Deep Learning and Modern Architectures 3.md`<br>`17-06 Deep Learning and Modern Architectures 4.md`<br>`18-06 Deep Learning and Modern Architectures 5.md` | Transformers, attention mechanisms, sequence & generative models |
| **07 Framework Ecosystem and Model Tools** | `19-07 Framework Ecosystem and Model Tools 1.md`<br>`20-07 Framework Ecosystem and Model Tools 2.md` | TensorFlow vs PyTorch, ONNX runtime, model serving, TensorRT |
| **08 MLOps and LLMOps** | `21-08 MLOps and LLMOps 1.md`<br>`22-08 MLOps and LLMOps 2.md` | Structured outputs, pipeline orchestration, monitoring, A/B tests |
| **09 AI and LLM System Architecture** | `23-09 AI and LLM System Architecture 1.md`<br>`24-09 AI and LLM System Architecture 2.md` | Advanced RAG (9 hybrid search/re-ranking methods), agent topologies |
| **10 Automation, and Integration** | `25-10 Automation, and Integration 1.md`<br>`26-10 Automation, and Integration 2.md` | Hexagonal Ports & Adapters deep-dive, Web Scraping (Playwright/BS4) |
| **11 Container-Infra Security** | `27-11 Container-Infra Security 1.md`<br>`28-11 Container-Infra Security 2.md` | Supply chain security, image scanning, container hardening, Snyk/Sonar |
| **12 Observability and Operation** | `29-12 Observability and Operation 1.md`<br>`30-12 Observability and Operation 2.md`<br>`31-12 Observability and Operation 3.md` | Prometheus/Grafana Golden Signals, Grafana Loki, tracing, post-mortems |
| **13 Cloud and Hardware for AI** | `32-13 Cloud and Hardware for AI 1.md`<br>`33-13 Cloud and Hardware for AI 2.md`<br>`34-13 Cloud and Hardware for AI 3.md`<br>`35-13 Cloud and Hardware for AI 4.md`<br>`36-13 Cloud and Hardware for AI 5.md` | Cloud APIs, GPU/TPU provisioning & cost tuning, Pulumi/Terraform IaC |

---

## 3. Execution Flow

1. **Pre-Interview**: Read user's design/plan (if any), glossary (`docs/GLOSSARY.md` / `CONTEXT.md`), existing ADRs.
2. **Grilling Loop** (Chapters `01`..`13`):
   - Re-read chapter reference files → assess relevance → ask sequential chapter-numbered probing questions one at a time (options + pros/cons + SOTA-then-KISS monolithic clean hexagonal recommendation) until chapter exhausted.
   - Update `CONTEXT.md`/`docs/GLOSSARY.md` inline; draft/update ADRs (`docs/adr/`) when triggered; draft linked specs ([SPEC-FORMAT.md](./SPEC-FORMAT.md)) in `docs/specs/` on ADR acceptance.

---

## 4. Decision Checklist

- [ ] All 13 domains addressed and grounded in reference files?
- [ ] Questions asked one at a time?
- [ ] Terms validated against glossary avoiding fuzzy language?
- [ ] Glossary (`CONTEXT.md` or `docs/GLOSSARY.md`) updated inline?
- [ ] ADRs proposed for hard-to-reverse or surprising design choices?
- [ ] Specs (`SPEC-FORMAT.md`) drafted/updated for newly created ADRs?
