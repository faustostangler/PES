# ADR Format

ADRs live in `docs/adr/` as `ADR-NNN-slug.md` (create dir lazily on first ADR).

## Template

```markdown
# ADR-{NNN}: {Short Title}

**Status:** Proposed | Accepted | Deprecated | Superseded by ADR-{NNN}
**Date:** YYYY-MM-DD
**Decision Makers:** {who participated in the decision}

## Context

Describe the forces at play — business requirements, technical constraints,
team capabilities, time pressure. What is the problem or opportunity?

Include relevant Bounded Context and Ubiquitous Language terms from `docs/GLOSSARY.md`.

## Decision

State the architectural decision clearly and concisely.
Use the form: "We will {decision} because {rationale}."

## Consequences

### Positive
- What becomes easier or better?
- What new capabilities does this unlock?

### Negative
- What trade-offs are we accepting?
- What becomes harder or more complex?

### Neutral
- What changes but is neither positive nor negative?

## Alternatives Considered

### Alternative A: {Name}
- **Pros:** ...
- **Cons:** ...
- **Why rejected:** ...

### Alternative B: {Name}
- **Pros:** ...
- **Cons:** ...
- **Why rejected:** ...

## Cross-Context State Strategy (Mandatory for cross-module flows)
*If transaction spans multiple contexts:*
- Boundary Violations check: (Does any module read/write another module's database? If yes, reject.)
- Consistency Model: (Eventual Consistency vs Strong Consistency)
- Failure Modes & Compensation (Saga Pattern): (Compensation events, Orchestration vs Choreography, SLA delay, idempotency keys)
- Transactional Outbox Pattern implementation: (Outbox table, Relay worker detail)

## Langfuse Ingestion Strategy (Mandatory for AI/LLM blocks)
*If decision involves generative AI calls (LLM, embeddings, reranking, agents):*
- Trace Taxonomy: (trace_id, session_id, user_id, tags)
- Span Hierarchy: (generations, spans, inputs/outputs)
- Prompt Version Tracking: (prompt_name + prompt_version registered in Langfuse)
- Score Schema & Blocking Thresholds: (faithfulness, relevance, hallucination, toxicity metrics)

## Compliance

- [ ] Hexagonal Architecture layers respected
- [ ] No framework dependencies in Domain layer
- [ ] Tests strategy defined (boundary conditions, mock boundary, evals)
- [ ] Observability plan included
- [ ] LGPD/Security implications assessed

## References

- Related ADRs: ADR-{NNN}
- Issue Tracker: #{issue-number}
- Domain reference: `references/{domain-file}.md`
```

## When to Write an ADR

Write only when ALL three hold:
1. **Hard to reverse** (meaningful future reversal cost).
2. **Surprising without context** (future reader asks "why?").
3. **Result of real trade-off** (genuine alternatives existed).

**Qualifies**: architectural shape, cross-context integration patterns, lock-in tech choices (DB, broker, auth, deploy target), ownership boundaries, deliberate deviations from obvious path, invisible external constraints, non-obvious rejected alternatives.
