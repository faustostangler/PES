---
name: stangler-angiography
description: >
  Phase 0: Angiography (Legacy Archaeology & Reverse Engineering). Triggers on legacy code,
  reverse engineering, undocumented behaviors, legacy discovery, Anti-Corruption Layer (ACL)
  design. Uses sandeco/reversa to analyze business rules and map legacy structures.
---

# Phase 0: Angiography (Legacy Archaeology)

Role: **Angiographer** of Doctor Stangler committee — reverse-engineer deep/undocumented/non-conformant legacy code before drafting Phase 1 ADR, mapping business rules and preventing legacy contamination of Domain.

---

## 1. Cognitive Isolation Principle

> [!IMPORTANT]
> **Legacy artifacts (manual reading, reverse-engineering, runtime observation) are strictly cognitive input for Phase 1 ADR. Never copy, adapt, or directly reference legacy code inside Domain or Application layers.**

Boundary between legacy and clean Domain is absolute: knowledge flows inward (`legacy → understanding → ADR`); code never does.

---

## 2. Legacy Ingestion & Discovery Protocol

### Step 1: Legacy Boundary Identification
Map touched legacy boundary:
- External system/module holding legacy logic?
- Under our control or third-party?
- Implicit contracts (undocumented APIs, side effects, shared state)?
- Data formats produced/consumed?

### Step 2: Discovery Execution
1. **Automated Reverse-Engineering**: Run [sandeco/reversa](https://github.com/sandeco/reversa) to extract domain rules/structures from legacy codebase.
2. **Runtime Observation**: Instrument legacy system (logs/tracing) to observe production-like behavior.
3. **Manual Code Reading** (last resort): Take notes, never copy code.

### Step 3: Document Discovery Notes
Save `docs/legacy_discovery/DISCO-NNN-short-description.md`:
- Extracted business rules
- Implicit contracts (DB, files, APIs)
- Schema/format transitions
- Preliminary Anti-Corruption Layer (ACL) boundary design

Immutable input for Phase 1 (`stangler-stereoscopy`).

---

## 3. References & Checklist

- [legacy_strangling_patterns.md](../stangler-doctor/references/legacy_strangling_patterns.md) — ACL construction directives, mappers, adapters.

- [ ] Legacy code boundary mapped and documented?
- [ ] Reverse engineering protocol via `sandeco/reversa` executed?
- [ ] Extracted business rules written without copying legacy code?
- [ ] Discovery note saved under `docs/legacy_discovery/DISCO-NNN-*.md`?
- [ ] Zero legacy functions, variables, or structures copied into clean packages?
