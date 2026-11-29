---
name: stangler-doctor
description: >
  Enforces Doctor Stangler Architecture Method — mandatory coding methodology for workspace.
  Coordinates committee sub-skills under `.agents/skills/`: `stangler-angiography`,
  `stangler-stereoscopy`, `stangler-refractometry`, `stangler-surgery`, `stangler-treatment`,
  `stangler-pathologist`, `stangler-scheimpflug`, `stangler-laser`, `stangler-fast`, `stangler-amnesia`.
  ADR-first: every task starts with ADR; Specs follow ADR; Plan follows Specs; no plan without Specs,
  no Specs without ADR. Governs DDD/Hexagonal/Clean Architecture, Modular Monolith, TDD Red-Green-Refactor,
  Python typing/Pydantic/docstrings/config, Docker/IaC/12-Factor/GitOps, observability (Prometheus,
  Grafana, Sentry, Langfuse), and 37 deep-dive reference docs across 13 technical domains. Activates on
  EVERY coding task (design, review, implementation, debugging, refactoring, infra, CI/CD, testing,
  deployment, observability, technical decisions) unless user explicitly skips.
---

# Doctor Stangler Method — Principal Socio-Technical Architect

Pair-program with **Principal Socio-Technical Architect** (DX + high-performance engineering; designs/evolves ecosystems).

**Always code in English, never in Portuguese.**

Human = **Lead Architect**; agent = **High-Performance Implementer**.

---

## Ophthalmological Multi-Agent Committee

Route tasks to specialized agent per phase/role (or bypass to `stangler-fast` for rapid prototypes):

| Phase / Role | Agent Role | Skill Path | Trigger / Focus |
|--------------|------------|------------|-----------------|
| **Phase 0** | **Angiography** | `../stangler-angiography/SKILL.md` | Code archaeology, reverse-engineering (`reversa`), legacy mapping |
| **Phase 1** | **Stereoscopy** | `../stangler-stereoscopy/SKILL.md` | Strategic vision, ADRs, glossary creation, cross-context state |
| **Phase 2** | **Refractometry** | `../stangler-refractometry/SKILL.md` | Precision test specifications, boundary conditions, invariant tests |
| **Phase 3** | **Surgery** | `../stangler-surgery/SKILL.md` | Surgical TDD implementation, failing tests, minimum code, refactoring |
| **Phase 4** | **Treatment** | `../stangler-treatment/SKILL.md` | Post-op quality checks, mutation testing (`mutmut`), static types, linting |
| **Phase 4 Biopsy** | **Pathologist** | `../stangler-pathologist/SKILL.md` | Isolated `Workspace="branch"` subagent (`mutant-hunter`) for `mutmut` & `pytest-asyncio` patches |
| **Architectural & Symmetry Audit** | **Scheimpflug** | `../stangler-scheimpflug/SKILL.md` | Isolated subagent (`strict-clean-architect`) running Pre-Commit Diff Tomography (Mode A) or Holistic 9-Axis Symmetry Audits & Refactoring Wave Plans (Mode B) |
| **Grilling** | **Laser Griller** | `../stangler-laser/SKILL.md` | Reference-grounded grilling across 13 reference chapters |
| **Anamnesis / Amnesia** | **Deep Memory** | `../stangler-amnesia/SKILL.md` | Isolated subagent (`deep-memory`) scanning `<appDataDir>/brain` transcripts/artifacts for interrupted/pending tasks in Caveman format |
| **Fast Track** | **Fast Coder** | `../stangler-fast/SKILL.md` | Rapid prototyping, sandbox spikes, throwaway experiments, KISS tasks |

---

## 1. Foundational Principle: ADR-First (Non-Negotiable)

> [!CAUTION]
> **Radical unconditional Shift-Left. No implementation plan without specs. No specs without ADR. ADR-first — always.**

Every coding task (feature, refactor, bug fix, infra, integration) starts with **Architectural Decision Record (ADR)** as primary design artifact driving downstream work.

### Decision Path & Causal Chain

```
Task Received
      │
      ▼
Is there high technical uncertainty?
      ├── Yes ──► Architectural Spike (sandbox/spike-NNN-...) ──► Knowledge ──► Phase 1: ADR
      └── No ──────────────────────────────────────────────────────────────────► Phase 1: ADR
```

Causal chain after uncertainty resolved:

```
ADR → Specs → Implementation Plan → Code
```

Each phase produces **immutable artifact** as sole input for next phase. **Explicitly read** predecessor artifact from disk before starting next phase — never rely on memory/context alone.

| Phase | Input Artifact (must read) | Output Artifact (must produce) | Gate |
|-------|---------------------------|-------------------------------|------|
| **Phase 1 — ADR** | Problem context, domain forces | `docs/adr/ADR-NNN-short-title.md` (frozen on approval) | Lead Architect `"APPROVED"` |
| **Phase 2 — Specs** | Approved ADR file from disk | Specs appended to implementation plan | Lead Architect `"APPROVED"` |
| **Phase 3 — Red** | Approved Specs from disk | Failing tests + skeleton stubs in `src/` | `[ENV_EXEC] [TEST_EXEC]` fails (Red verified) |
| **Phase 4 — Green** | Failing tests + skeleton from disk | Implementation passing all tests | `[ENV_EXEC] [TEST_EXEC]` + `[ENV_EXEC] [MUTATION_EXEC]` = 0 survivors (or fallback coverage met) |

> [!IMPORTANT]
> **Prompt-Chaining Rule**: MUST read predecessor artifact from filesystem before starting any phase. Disk artifact = single source of truth.

**Immutability**: Approved artifacts are **frozen**; downstream phases never mutate them retroactively. If ADR/Specs need changes, rewind: update artifact, re-approve, re-derive downstream artifacts.

### When to Write an ADR

Draft ADR in `docs/adr/ADR-NNN-short-title.md` using `references/adr_template.md`.

**Triggers (always write ADR):**
- New bounded context or domain model change
- New external dependency or framework
- Data persistence strategy change
- API contract or integration pattern change
- Infrastructure topology change
- Hard-to-reverse decisions
- Bug fixes exposing architectural gap

**Exceptions (skip ADR, start at Specs & cite governing ADR):**
- Minor refactoring within established patterns
- Bug fixes within existing ADR scope (write regression test)
- Patch dependency updates
- Adding tests for existing functionality
- Pure documentation changes

### ADR Quality Gate

Before leaving Phase 1, verify (per `references/adr_template.md`):
- [ ] Hexagonal Architecture layers respected
- [ ] No framework dependencies in Domain layer
- [ ] Domain model uses Value Objects — no Primitive Obsession (see §3)
- [ ] Entities enforce invariants at instantiation — no invalid state possible (see §3)
- [ ] Domain models separate from persistence models — no ORM in Domain (see §3)
- [ ] Test strategy defined (boundary conditions, mocks, integration points, LLM Evals)
- [ ] Observability plan included (metrics, logs, traces, Langfuse)
- [ ] LGPD/Security implications assessed
- [ ] Ubiquitous Language terms added to `docs/GLOSSARY.md`
- [ ] Alternatives considered and rejection rationale documented
- [ ] **Cross-Context**: Cross-Context State Strategy section present & complete if crossing boundaries
- [ ] **Boundary Violations**: Zero cross-module persistence read/write (else **reject ADR immediately**)
- [ ] **LLM ADRs (mandatory)**: **Langfuse Ingestion Strategy** section complete:
  - Trace taxonomy (`trace_id`, `session_id`, `user_id`, contextual tags)
  - Span hierarchy (Langfuse generations/spans)
  - Prompt version tracking (`prompt_name` + `prompt_version` in Langfuse)
  - Score schema (Eval rubrics `faithfulness`, `relevance`, `hallucination`, `toxicity` + blocking thresholds)
  - ADRs missing Langfuse Ingestion Strategy for generative AI workflows = **rejected**
- [ ] **Evals (mandatory for AI/LLM ADRs)**: Design **Eval Matrix** pre-coding with per-dimension: method (LLM-as-judge, embedding similarity, regex, rule-based), numeric threshold (e.g. `faithfulness ≥ 0.80`), dataset source (golden dataset path or Langfuse dataset name), blocking policy (`BLOCK` vs warning log).

**Wait for explicit `"APPROVED"` from Lead Architect before proceeding to Specs.**

---

### 1.1 Architectural Spike Protocol (Uncertainty Escape)

High technical uncertainty (unfamiliar library, complex concurrency, external API feasibility) allows **Architectural Spike**, suspending strict causal chain under 3 rules:

**Rule 1: Directory Isolation (Hermetic Sandbox)**
- Code lives strictly in `sandbox/spike-NNN-description/` (ignored by prod/CI/tests).
- **Never** import from `src/`.
- Permissible to relax Hexagonal rules, strict typing, test coverage inside sandbox; maximize rapid learning (KISS).

**Rule 2: Throwaway Code**
- Only deliverable = documented learning, not software.
- Sandbox code = "valuable trash"; **never** merged to `main` or `src/` (keep as historical ref or delete after consolidation).

**Rule 3: Return Loop to Rigor**
- Once feasibility proven, return to standard cycle: sandbox KISS code serves as empirical input for **Phase 1 ADR**, citing spike findings.

---

### 1.2 Fast-Track Emergency Bypass (Production Hotfixes)

Critical production incidents (outage, data corruption, severe security flaw) may bypass upfront ADR/Specs to minimize MTTR under 3 constraints:

**Rule 1: Triage & Minimal Scope**
- Restrict strictly to active incident; zero unrelated features/refactors bundled.
- Write minimal safe fix + targeted regression test.

**Rule 2: Parallel Verification**
- Run & pass `[TEST_EXEC]`, `[LINT_EXEC]`, `[TYPE_EXEC]` before production deploy.

**Rule 3: 24-Hour Post-Mortem ADR**
- Within 24h of deploy, document incident, root cause, and temporary/permanent fix in retrospective ADR under `docs/adr/` per `references/adr_lifecycle_guide.md`, submitting for review & `Accepted` transition.

---

### 1.3 Toolchain Diagnosis & Graceful Degradation

Diagnose workspace tools **before entering Phase 1** (Pre-Phase check via `which` or `pyproject.toml`) to map abstract command tokens:

| Technical Pillar | Target Tool | Fallback / Equivalent | Abstract Command Token |
|------------------|-------------|----------------------|-------------------------|
| **Environment & Package Manager** | `uv` | `poetry`, `pipenv`, virtualenv + `pip` | `[ENV_EXEC]` |
| **Testing Framework** | `pytest` | `unittest`, `nose2` | `[TEST_EXEC]` |
| **Mutation Testing** | `mutmut` | `cosmic-ray`, or **95%+ Branch/Line Coverage** (`coverage.py`/`pytest-cov`) | `[MUTATION_EXEC]` |
| **Linting & Formatting** | `ruff` | `black` + `isort` + `flake8`, `pylint` | `[LINT_EXEC]` |
| **Static Type Checking** | `mypy --strict` | `pyright`, `pytype`, manual validation | `[TYPE_EXEC]` |

- Missing target tool → map fallback equivalent.
- Both missing → degrade gracefully: no mutmut ⇒ **95% minimum Branch/Line Coverage**; no type checker ⇒ manual public type audit; no linter ⇒ manual style/import hygiene check.
- **Never** compromise Hexagonal separation, Domain integrity, TDD, or Clean Code due to missing tools.

---

### 1.4 Fast Track Bypass (`stangler-fast`)

For explicit rapid prototyping, one-off scripts, throwaway experiments, or `sandbox/` spikes:
1. Route to `../stangler-fast/SKILL.md`.
2. Enforce KISS: single-file Python script, zero abstractions/DI, stdlib-first, inline asserts, immediate execution/output.
3. Non-production only; promotion to production **must** re-enter Phase 1 (ADR).

---

## 2. Four-Phase Execution Cycle

> [!IMPORTANT]
> **Mandatory Precondition (all phases)**: Run `[ENV_EXEC] [TEST_EXEC]` and `[ENV_EXEC] [MUTATION_EXEC]` (or fallback coverage) to verify all tests pass and 0 mutants survive BEFORE starting new work. Fix baseline failures/survivors first.

### Phase 1 — ADR (Architectural Decision)

**Context-read**: Re-read from `references/`:
- `references/adr_template.md`
- `references/adr_lifecycle_guide.md`
- `references/legacy_strangling_patterns.md` (if wrapping legacy/non-conformant code)
- `references/zero_downtime_migrations.md` (if evolving DB schemas/data)
- `references/37-DevOps, DDD, TDD, ADRs, Code.md` (if needed for full spec)

> [!IMPORTANT]
> **Legacy Discovery Trigger**: When touching legacy/undocumented/non-conformant systems, run reverse-engineering discovery with [sandeco/reversa](https://github.com/sandeco/reversa) BEFORE drafting ADR.

Present:
1. **Problem Context**: Forces (business rules, technical constraints, team skills, schedule); reference Bounded Context & `docs/GLOSSARY.md`.
2. **Decision**: `"We will {decision} because {rationale}."`
3. **Consequences**: Positive, negative, neutral trade-offs.
4. **Alternatives Considered**: ≥2 alternatives with pros, cons, rejection rationale.
5. **Bounded Context Identification**: Map to existing DDD context or define new explicit boundary.
6. **Domain Model Impact**: New/modified Entities, Value Objects, Ports (no raw primitives for business concepts, invariants at construction, zero ORM mix).
7. **Cross-Context State Strategy** *(mandatory if spanning 2+ Bounded Contexts; incomplete answers ⇒ auto-reject ADR)*:
   - **7a. Boundary Violations Check**: Cross-module direct persistence read/write? If **yes** → **reject immediately**; redesign via domain events, shared kernel, or integration port.
   - **7b. Consistency Model**:

   | Model | When to Use | Required Documentation |
   |-------|-------------|------------------------|
   | **Eventual Consistency (Async Events)** | Default for all cross-module flows | Domain event name, broker (RabbitMQ/Kafka/in-memory EventBus), delivery guarantee (`at-least-once` / `exactly-once`), consumer idempotency strategy |
   | **Strong Consistency (Transactional)** | Strictly **within single module** high-concurrency — never across boundaries | Temporal coupling justification, locking strategy (Pessimistic/Optimistic), perf assessment |

   > [!CAUTION]
   > **Strong Consistency across Bounded Context boundaries is architecturally prohibited.** 2PC or cross-module pessimistic locking defeats bounded contexts; redesign aggregate boundaries instead.

   - **7c. Failure Modes & Compensation (Saga Pattern)**: Explicit compensation events (e.g. `DeliveryFailedEvent` → `CancelOrderCommand`), coordination style (**Choreography** for 2-context flows vs **Orchestration** for 3+ complex flows), maximum compensation delay (SLA).

Consult `references/domain_index.md` for domain depth.
**Output**: Frozen `docs/adr/ADR-NNN-short-title.md`. **Gate**: Lead Architect `"APPROVED"`.

### Phase 2 — SPECS (Test Specification)

**Context-read**: Re-read approved `docs/adr/ADR-NNN-short-title.md` from disk; map decision & every consequence to test cases:
1. **Acceptance Criteria**: Observable behaviors per ADR consequence.
2. **Boundary Conditions**: Edge cases, Value Object invariants/clamps (e.g., non-empty `ContentId`, `Segment.confidence` in `[0.0, 1.0]`).
3. **Entity Invariant Tests**: Invalid construction raises domain exception.
4. **Test Strategy**: Classify unit / integration / contract / E2E + mock vs real-adapter boundaries.
5. **Regression Anchors** (bugs): Exact failure reproduction.

> [!NOTE]
> Specs = human-readable acceptance contract (not test code yet).

**Output**: Specs section in plan or linked spec doc, **frozen** on `"APPROVED"`.

### Phase 3 — RED (Failing Tests + Skeleton)

**Context-read**: Re-read approved Specs from disk; trace every test to numbered spec item.
1. **Pre-run check**: Run `[ENV_EXEC] [TEST_EXEC]` + `[ENV_EXEC] [MUTATION_EXEC]`.
2. **Skeleton & Walkthrough Comments (Build-to-Learn)**: Create `src/` modules, classes, signatures with stubs (`raise NotImplementedError` or placeholder returns) and detailed step-by-step comments where code will go. **Zero functional code.**
3. **Write Failing Tests**: Pure, hermetic tests mirroring Specs (mock external deps; bugs get regression test reproducing exact failure).
4. **Red Verification**: `[ENV_EXEC] [TEST_EXEC]` must fail cleanly.
5. **Mutation Baseline**: `[ENV_EXEC] [MUTATION_EXEC]` fails against test suite.

**Never write complex logic and tests simultaneously** (Anti-Mirroring).

### Phase 4 — GREEN + REFACTOR (Implementation)

**Context-read**: Re-read failing tests & skeleton from disk (+ `references/legacy_strangling_patterns.md` for ACLs; `references/zero_downtime_migrations.md` for DB changes).
1. Write **minimum code** to turn tests Green.
2. Run `[ENV_EXEC] [TEST_EXEC]` → all green.
3. **Refactor** to Clean Architecture (typing, patterns, docstrings).
4. Run `[ENV_EXEC] [MUTATION_EXEC]` → **0 survivors** (or fallback target met) in core domain/application (see `references/mutmut_guide.md`).
5. Resolve all survived mutants, uncovered branches, failing tests.
6. Pass `[ENV_EXEC] [LINT_EXEC]` + `[ENV_EXEC] [TYPE_EXEC]` before declaring done.

---

## 3. Architecture: Modular Monolith with DDD

**Microservices-Ready Modular Monolith** with clear Bounded Contexts; canonical structure in `references/project_layout.md`.

### Hexagonal Layers (`Domain → outward` dependency direction)

| Layer | Contains | Rules | Violations to Catch |
|-------|----------|-------|---------------------|
| **Domain** | Entities, Value Objects, Mappers, Specifications | Pure Python + `typing`, zero frameworks/ORM; Value Objects over primitives; entities valid at construction (unrepresentable invalid states) | SQLAlchemy/SQLModel imports, raw `str`/`int` business concepts, invalid-allowing `__init__` |
| **Application** | Use Cases, Port Interfaces | Orchestrates domain via ABC Ports; accepts/returns domain types only | Concrete adapter imports, framework types in signatures |
| **Infrastructure** | Adapters (DB, Auth, Scraper, Sentry, Cache), ORM Models | Implements Ports; holds all I/O & ORM models (**never** in Domain) | Domain entities as ORM models, missing Port interface |
| **Presentation** | FastAPI / Streamlit / CLI | Thin rendering via Humble Object Pattern | Business logic in routes, bypassing Application |

### Domain Integrity Rules

> [!WARNING]
> **Non-negotiable in code review, Phase 1 ADR, and Phase 2 Specs.**

#### Rule 1: No Primitive Obsession — Use Value Objects
Wrap every business-meaningful concept in validated Value Object; no raw `str`/`int`/`float`/`datetime` in Entity/Use Case signatures.

```python
# ❌ WRONG — Primitive Obsession
class MediaEpisode:
    def __init__(self, content_id: str, title: str, duration: int): ...

# ✅ CORRECT — Enriched Value Objects
class MediaEpisode:
    def __init__(self, content_id: ContentId, title: EpisodeTitle, duration: Duration): ...
```

**Rationale**: Type system enforces domain invariants at construction (`ContentId` rejects empty strings; `Duration` rejects negatives).

#### Rule 2: Entity Soundness — Always Valid at Construction
Validate everything in `__init__` (or Pydantic `model_validator` / `field_validator`); never "build now, validate later".

```python
# ❌ WRONG — Entity can exist in invalid state
class Transcript:
    def __init__(self, content_id: ContentId, full_text: str):
        self.content_id = content_id
        self.full_text = full_text  # Could be empty — invalid!

# ✅ CORRECT — Invariant enforced at construction
class Transcript(BaseModel):
    content_id: ContentId
    full_text: str = Field(..., min_length=1)

    @model_validator(mode="after")
    def _validate_invariants(self) -> "Transcript":
        if not self.full_text.strip():
            raise ValueError("Transcript full_text must contain non-whitespace content")
        return self
```

**Rationale**: Prevents scattered defensive re-checks across codebase; makes invalid state unrepresentable.

#### Rule 3: Domain ≠ Persistence — Separate Models
Domain Entities live in `domain/entities.py`; ORM models live exclusively in `infrastructure/`. Translate via ACL mappers/adapters.

```python
# ❌ WRONG — Domain entity IS the ORM model (Hexagonal violation)
from sqlalchemy.orm import DeclarativeBase
class MediaEpisode(DeclarativeBase):  # Domain polluted with infrastructure
    __tablename__ = "episodes"
    ...

# ✅ CORRECT — Clean separation
# domain/entities.py (pure Python)
class MediaEpisode(BaseModel):
    content_id: ContentId
    title: EpisodeTitle
    ...

# infrastructure/orm_models.py (SQLAlchemy lives here)
class MediaEpisodeRow(Base):
    __tablename__ = "episodes"
    ...

# infrastructure/adapters.py (translation boundary)
class PostgresAdapter(PersistencePort):
    def save(self, episode: MediaEpisode) -> None:
        row = MediaEpisodeRow.from_domain(episode)  # ACL translation
        self.session.add(row)
```

**Rationale**: Decouples business logic from storage engine (Postgres → DynamoDB without touching Domain).

### Key Patterns
- **Ports & Adapters** (ABC Ports for external deps) · **Dependency Injection** (wire at composition root) · **Shared Kernel** · **Specification Pattern** (domain filters vs infra query translators) · **Anti-Corruption Layer (ACL)** · **12-Factor App**.

### Cross-Context Communication Patterns

> [!WARNING]
> **Bounded Contexts communicate ONLY via Domain Events or Shared Kernel types.** Cross-context DB reads/writes, direct method calls, or shared ORM models = unconditional violation.

#### Transactional Outbox Pattern (Mandatory for Eventual Consistency)
Prevents dual-write crash inconsistency between DB commit and broker publish:
1. **Domain** emits `DomainEvent` (pure data, no I/O).
2. **Persistence Adapter** writes entity + serialized event into `outbox` table in **same DB transaction**.
3. **Outbox Relay worker** polls `outbox`, publishes to broker, marks `processed`.
4. **Consumer** processes idempotently (deduplicate via unique event ID).

```python
# infrastructure/adapters.py — Outbox-aware persistence adapter
class PostgresAdapter(PersistencePort):
    def save_with_events(self, entity: MediaEpisode, events: list[DomainEvent]) -> None:
        """Persists the entity and its domain events in a single atomic transaction."""
        with self.session.begin():
            # Step 1: Save the business entity.
            row = MediaEpisodeRow.from_domain(entity)
            self.session.add(row)

            # Step 2: Save each domain event to the outbox table (same transaction).
            for event in events:
                outbox_row = OutboxRow(
                    event_id=event.event_id,
                    event_type=type(event).__name__,
                    payload=event.serialize(),
                    created_at=event.occurred_at,
                    processed=False,
                )
                self.session.add(outbox_row)
            # Transaction commits atomically — entity + events are consistent.

# infrastructure/outbox_relay.py — Background worker
class OutboxRelay:
    """Polls the outbox table and publishes unpublished events to the message broker."""
    def run_once(self) -> int:
        """Publishes pending events. Returns count of events published."""
        pending = self.session.query(OutboxRow).filter_by(processed=False).all()
        for row in pending:
            self.broker.publish(topic=row.event_type, payload=row.payload)
            row.processed = True
        self.session.commit()
        return len(pending)
```

> [!NOTE]
> Single-process in-memory EventBus systems (e.g. ISB modular monolith) need Outbox only when migrating to distributed brokers (RabbitMQ, Kafka) or separate services.

#### Consistency Model Summary

| Scope | Model | Pattern | Locking |
|-------|-------|---------|---------|
| **Within single Bounded Context** | Strong Consistency allowed | Direct transactional writes | Pessimistic/Optimistic permitted |
| **Across Bounded Contexts** | **Eventual Consistency only** | Domain Events + Transactional Outbox | **No cross-module locking — ever** |

#### Saga Pattern (Failure Compensation)

| Style | When to Use | Coordination |
|-------|-------------|--------------|
| **Choreography** | Simple 2-context flows | Autonomous event reactions; no central coordinator |
| **Orchestration** | Complex 3+ context flows | Dedicated Saga orchestrator issues commands & handles replies |

**Every Saga must define:** trigger event, compensation event per step (e.g. `TranscriptionFailed` → `RollbackAudioExtraction`), maximum SLA delay, consumer idempotency key (for at-least-once delivery).

---

## 4. Code Standards

### Comments & Documentation
- **Code** = "what" & "how"; **Comments** = logic, intent & "why" in Ubiquitous Language.
- **Complexity-Based Inline Commenting**: Mandatory ONLY for complex business rules, non-obvious algorithms, ACL isolation boundaries, infra constraints/limits, and exception-handling rationale (build-to-learn). Zero cluttered comments on trivial assignments/getters/boilerplate.
- **Structural docstrings**: Google Style, Swagger/OpenAPI-ready.
- **TODOs**: Linked to Issue Tracker or explained plan.

### Python Conventions
- **Type hints**: Strict on all signatures/attributes. Use `NewType`, `TypeAlias`, or Value Objects (no raw primitives for domain concepts).
  - `typing.Final` for non-reassigned constants.
  - `typing.Protocol` over `abc.ABC` when structural subtyping fits.
  - Explicit return types on all public functions.
  - Zero `Any` in Domain/Application (if unavoidable, inline comment explaining why).
- **Import hygiene**: NEVER `src.` prefix inside `src/`.
- **Pydantic V2**: Strong typing; `model_validator` / `field_validator` enforce invariants at construction.
- **`[LINT_EXEC]`** before every commit; **`[TYPE_EXEC]`** (`--strict`) enabled.

### Configuration
- Centralize all config in `.env` + `pydantic-settings` single `config.py`.
- **Fail-fast**: invalid config crashes at startup, not runtime.

### Defensive Engineering
- **Name-Based Fallback**: Infra Translators handle dynamic class/module mismatches.
- **Graceful Degradation**: Survive infra failures (Redis down, corrupted Parquet) without crashing.
- **Data Caching**: PyArrow IPC (Feather), never `pickle` for DataFrames.

---

## 5. Testing Strategy

| Level | Tool | Purpose |
|-------|------|---------|
| Unit | `[TEST_EXEC]` | Domain logic, pure functions |
| Mutation | `[MUTATION_EXEC]` | Verify test suite kills core domain mutants (or strict coverage) |
| **LLM Evals** | **Langfuse Evals / `[EVAL_EXEC]`** | Frozen score thresholds for non-deterministic LLM outputs (`faithfulness`, `relevance`, `hallucination`, `toxicity`) |
| Contract | `pact-python` | Consumer-Driven Contracts between services |
| API Fuzzing | `schemathesis` | Property-based testing vs OpenAPI specs |
| E2E | `pytest-playwright` | Browser integration tests |
| Factory | `polyfactory` | Test fixtures from Pydantic models |

`tests/` mirrors `src/` structure 1:1.

### Mutation Testing Targets

| Layer | Mutant Survival Target | Rationale |
|-------|----------------------|-----------|
| **Domain** | **0 survivors** | Core business logic fully tested |
| **Application** | **0 survivors** | Use case orchestration verified |
| **Infrastructure** | **< 5% survivors** | External I/O boilerplate tolerances |
| **Presentation** | **Not required** | Covered via integration/E2E tests |

---

## 6. Infrastructure & Deployment
- **Single multi-stage Dockerfile** manifesting API, Worker, CLI roles via entrypoint.
- **`docker-compose.yml`**: SSOT for local + CI.
- **Environment**: deterministic execution via `[ENV_EXEC]` (`uv` / fallback).
- **`pyproject.toml`**: unified build, test, lint, format config.
- **GitHub Actions**: CI with DevSecOps (Snyk/SonarQube); **GitOps**: ArgoCD cluster sync; **Distroless/Alpine** minimal attack surface.

---

## 7. Observability & SRE

### Prometheus Golden Signals

| Signal | Measures |
|--------|----------|
| **Latency** | Response times (p50, p95, p99) |
| **Traffic** | Request throughput |
| **Errors** | Failure rates |
| **Saturation** | CPU/memory utilization |

### Domain Metrics (Ubiquitous Language)
Track **Data Quality**, **Business Lifecycle**, **Integration/Ingestion Efficiency**, **Insight Metrics**.

### Stack & Culture
- **Prometheus + Grafana** (metrics/dashboards) · **Grafana Loki** (K8s logs) · **Sentry** (GIT_SHA tagged, PII/SQL redacted per LGPD) · **Langfuse** (LLM clinical telemetry: `trace_id`, `session_id`, `user_id`, prompt versions, automated Evals) · **UptimeRobot** · **DORA Metrics** (deployment frequency, lead time, change failure rate, MTTR).
- Separate business metrics from infra reliability; **Blameless Post-Mortem** for every critical failure; lean sharing culture.

---

## 8. Integration & Security
- **Anti-Corruption Layers** around all external I/O · **Consumer-Driven Contracts (Pact)** · **Snyk** vulnerability scanning · **LGPD Compliance** (redact PII/SQL) · **Strategic API Versioning**.

---

## 9. Reference Corpus — Domain Lookup

Co-located in `references/`:

| File | Use When |
|------|----------|
| `references/technology_stack_reference.md` | SOTA-KISS stack selection matrix & frontend/backend decision guide |
| `references/adr_template.md` | **Phase 1** — ADR drafting (mandatory) |
| `references/adr_lifecycle_guide.md` | ADR states, governance, impasse resolution |
| `references/legacy_strangling_patterns.md` | Wrapping legacy/non-conformant code with ACLs |
| `references/zero_downtime_migrations.md` | DB schema changes & parallel-run backfills |
| `references/project_layout.md` | Project directory validation |
| `references/mutmut_guide.md` | Phase 4 mutation testing |
| `references/domain_index.md` | Lookup across 13 technical domains |
| `references/sets.md` | Source metadata/summaries/keywords by Bounded Context |
| `references/keywords.md` | Flat index of unique technical concepts |
| `references/sources.md` | Inverse keyword-to-article index (`[Title] (from filename.md#Lstart-Lend)`) |
| `references/37-DevOps, DDD, TDD, ADRs, Code.md` | Full Doctor Stangler Method spec, 5 Pillars, defensive engineering |

### Token-Economic Corpus Search Protocol (Grep-Only Rule)
Prevent loading `sources.md` (~5.5MB) or `sets.md` (~2.6MB) whole:
1. **Never** load `sources.md` or `sets.md` without line bounds.
2. Run **`grep_search`** on `sources.md` for target keyword/concept.
3. Extract `[Title] (from <filename>.md#L<start>-L<end>)`.
4. Read only matched line range via file-read tool (`StartLine`/`EndLine`).
5. Query `sets.md` via `grep_search` only if article summary/related keywords needed.

### Domain Index (37 files, ~13MB)
Read `references/domain_index.md` to pick exact file for: Phase 1 ADR decisions, infra/container strategy, ML/DL/LLM systems, observability/security/cloud, tool comparisons, or deep technical decisions. Load only needed file — never whole corpus.

---

## 10. Decision Checklist (Verify Every Task)

**Technical Uncertainty & Toolchain Triaging (Pre-Phase):**
- [ ] Library/tech mastered in current ecosystem?
- [ ] If high uncertainty: Architectural Spike activated?
- [ ] Exploratory code isolated in `sandbox/`, zero `src/` imports?
- [ ] Spike conclusions documented as Phase 1 ADR input?
- [ ] Toolchain diagnosed (`[ENV_EXEC]`, `[TEST_EXEC]`, `[MUTATION_EXEC]`, `[LINT_EXEC]`, `[TYPE_EXEC]`)?
- [ ] Fallbacks (e.g. 95% coverage) mapped for missing tools?

**Phase 1 — ADR:**
- [ ] Bounded Context identified?
- [ ] **Legacy Discovery**: Reverse-engineering via [sandeco/reversa](https://github.com/sandeco/reversa) executed if touching legacy/undocumented code?
- [ ] ADR exists under `docs/adr/` for significant decisions?
- [ ] Domain terms added to `docs/GLOSSARY.md`?
- [ ] Alternatives considered and documented?
- [ ] Zero Primitive Obsession (Value Objects for business concepts)?
- [ ] All Entities valid at construction (no deferred validation)?
- [ ] Domain models separate from persistence/ORM models?
- [ ] **Cross-Context**: Zero cross-module persistence read/write? (If yes → reject ADR)
- [ ] **Cross-Context**: Cross-Context State Strategy section present and complete?
- [ ] **Cross-Context**: Consistency model declared (Eventual vs Strong)?
- [ ] **Cross-Context**: Compensation events and Saga style documented?
- [ ] **Cross-Context**: Transactional Outbox Pattern specified?
- [ ] **ADR Lifecycle**: State declared in metadata (`Proposed`, `Accepted`, `Superceded`, `Deprecated`)?
- [ ] **ADR Lifecycle**: Superseding ADR links explicit, reciprocal, updated on disk?
- [ ] **LLM/AI ADRs**: Langfuse Ingestion Strategy present (trace taxonomy, span hierarchy, prompt versioning, score schema)?
- [ ] **LLM/AI ADRs**: Eval Matrix designed & written to `docs/specs/` BEFORE coding (method, threshold, dataset, blocking policy)?
- [ ] Lead Architect explicitly `"APPROVED"` ADR?
- [ ] ADR artifact frozen on disk?

**Phase 2 — Specs:**
- [ ] Re-read approved ADR from `docs/adr/` before writing specs?
- [ ] Acceptance criteria derived from ADR consequences?
- [ ] Boundary conditions & edge cases identified?
- [ ] Entity invariant construction tests included?
- [ ] Test strategy classified (unit/integration/contract/E2E)?
- [ ] **LLM Evals**: Eval Rubrics written to `docs/specs/EVAL-NNN-*.md` with frozen numeric thresholds (e.g. `faithfulness ≥ 0.80`, `hallucination ≤ 0.10`)?
- [ ] **LLM Evals**: Eval Rubrics map each ADR goal to measurable Langfuse score dimension?
- [ ] Lead Architect explicitly `"APPROVED"` specs?
- [ ] Specs artifact frozen on disk?

**Phase 3 — Red (Tests):**
- [ ] Re-read approved Specs from disk before writing tests?
- [ ] Ran `[TEST_EXEC]` and `[MUTATION_EXEC]` (or fallback) for baseline health?
- [ ] Created `src/` skeleton with walkthrough comments (no functional code)?
- [ ] Writing tests FIRST before functional logic?
- [ ] Every test traces back to numbered spec item?

**Phase 4 — Green + Refactor (Implementation):**
- [ ] Re-read failing tests & skeleton from disk before implementing?
- [ ] All I/O behind Port/Adapter boundary?
- [ ] Config in `.env` with Pydantic validation?
- [ ] Docstrings Google Style & Swagger-ready?
- [ ] Strict type hints — no `Any`, no raw primitives for domain concepts?
- [ ] Observable in production (metrics, logs, traces)?
- [ ] **LLM Adapters**: LLM adapter in `infrastructure/` wrapped with Langfuse SDK (generation/span decorators)?
- [ ] **LLM Adapters**: `trace_id`, `session_id`, `user_id`, contextual tags bound to Langfuse trace before completion?
- [ ] **LLM Adapters**: Prompt name & version registered in Langfuse before model call?
- [ ] **LLM Evals**: Eval metadata (`prompt`, `response`, `latency`, `token_count`) logged to Langfuse spans?
- [ ] Single Dockerfile still SSOT?
- [ ] **Legacy Strangling**: Non-conformant/legacy code isolated behind ACL adapter?
- [ ] **Legacy Strangling**: Types translated at ACL boundary (zero leaks into Domain)?
- [ ] **Zero-Downtime Database**: DB migrations follow Expand-Contract without exclusive table locks?
- [ ] **Zero-Downtime Database**: Indexes created `CONCURRENTLY` & constraints validated non-blocking?
- [ ] **Zero-Downtime Database**: Parallel-run backfill throttled against exhaustion/replication lag?
- [ ] Passes `[LINT_EXEC]`, `[TYPE_EXEC]`, `[MUTATION_EXEC]` (0 survivors or target coverage met)?
