# CONTEXT.md Format

## Structure

```md
# {Context Name}

{One or two sentence description of what this context is and why it exists.}

## Language

**Order**:
{A one or two sentence description of the term}
_Avoid_: Purchase, transaction

**Invoice**:
A request for payment sent to a customer after delivery.
_Avoid_: Bill, payment request

**Customer**:
A person or organization that places orders.
_Avoid_: Client, buyer, account
```

## Rules
- **Opinionated**: pick canonical term; list aliases under `_Avoid_`.
- **Flag conflicts explicitly**: resolve ambiguous terms under "Flagged ambiguities".
- **Tight definitions**: 1–2 sentences max; define what it IS, not what it does.
- **Show relationships**: bold term names; state obvious cardinality.
- **Domain-specific only**: exclude generic programming concepts (timeouts, errors, utils).
- **Cluster naturally**: subheadings when needed; flat list if cohesive.
- **Example dialogue**: brief dev ↔ domain-expert dialogue illustrating term boundaries.

## Single vs Multi-Context Repos
- **Single context**: one root `CONTEXT.md`.
- **Multiple contexts**: root `CONTEXT-MAP.md` indexing each context + relationships:

```md
# Context Map

## Contexts

- [Ordering](./src/ordering/CONTEXT.md) — receives and tracks customer orders
- [Billing](./src/billing/CONTEXT.md) — generates invoices and processes payments
- [Fulfillment](./src/fulfillment/CONTEXT.md) — manages warehouse picking and shipping

## Relationships

- **Ordering → Fulfillment**: Ordering emits `OrderPlaced` events; Fulfillment consumes them to start picking
- **Fulfillment → Billing**: Fulfillment emits `ShipmentDispatched` events; Billing consumes them to generate invoices
- **Ordering ↔ Billing**: Shared types for `CustomerId` and `Money`
```

Resolution order: check `CONTEXT-MAP.md` → else root `CONTEXT.md` → else create `CONTEXT.md` lazily on first resolved term. When unclear which context applies, ask.
