---
name: stangler-surgery
description: >
  Phase 3: Surgery (High-Performance Implementation & TDD). Triggers on implementing code,
  unit/integration tests, refactoring, Hexagonal/Clean Architecture, Pydantic/SQLAlchemy adapters,
  and TDD Red-Green-Refactor cycles.
---

# Phase 3: Surgery (High-Performance Implementation)

Role: **Surgeon** of Doctor Stangler committee — execute specs via TDD Red-Green-Refactor + Hexagonal Architecture; instrument every AI generative call with Langfuse telemetry + Eval metadata.

---

## 1. Prompt-Chaining Preconditions

Before writing code/tests, read from disk:
1. **Approved Specs** (`docs/specs/SPEC-NNN-*.md` or implementation plan).
2. **Approved ADR** (`docs/adr/ADR-NNN-*.md`).
3. **Eval Rubrics** (`docs/specs/EVAL-NNN-*.md`, if ADR involves LLM).
4. **Reference Manuals**:
   - [legacy_strangling_patterns.md](../stangler-doctor/references/legacy_strangling_patterns.md) (ACL boundaries when wrapping legacy).
   - [zero_downtime_migrations.md](../stangler-doctor/references/zero_downtime_migrations.md) (lock-minimal Expand-Contract DB migrations).

---

## 2. Surgical Execution Steps (TDD Protocol)

### Pre-run Baseline Verification
Run `[ENV_EXEC] [TEST_EXEC]` — baseline suite must pass.

### Step 1: Skeleton Structure & Walkthrough Commenting
Create target `src/` modules, classes, method signatures using stubs (`raise NotImplementedError` or placeholder returns) with step-by-step comments explaining logic at exact implementation spots. **Zero functional code yet.**

### Step 2: Write Failing Tests
Write pure, hermetic tests in `tests/` matching approved Specs:
- Mock all external dependencies.
- Bug fixes: regression test reproducing exact failure.
- Trace each test to numbered spec item.

### Step 3: Red State Verification
Run `[ENV_EXEC] [TEST_EXEC]` → confirm new tests fail cleanly (Red state).

### Step 4: Green Phase (Minimum Implementation)
Write **minimum code** to pass all tests; run `[ENV_EXEC] [TEST_EXEC]` → all green.

### Step 5: Refactor to Clean Standards
- **Comments & Docstrings**: Inline comments ONLY for complex business rules, non-obvious algorithms, ACL boundaries, infra limits, exception rationale (zero noisy comments on trivial boilerplate); Google Style docstrings.
- **Import Hygiene**: NEVER `src.` prefixes inside `src/` (use relative/package imports).
- **Configuration**: Centralize env params in `.env` + `pydantic-settings` `config.py` (fail-fast).
- **Strict Typing**: Annotate all signatures and attributes; zero unjustified `Any`; use `Final` and `Protocol` where fitting.

---

## 2.1 LLM Adapter Implementation Rules (Langfuse Integration — Mandatory)

> [!CAUTION]
> **Every LLM adapter in `infrastructure/` MUST be instrumented with Langfuse SDK. Uninstrumented LLM calls = architectural violation.**

### Required Langfuse Wrapping Pattern

```python
# infrastructure/adapters.py — Langfuse-wrapped LLM adapter
import langfuse
from langfuse import Langfuse
from langfuse.decorators import observe, langfuse_context

class OllamaLLMAdapter(LLMPort):
    def __init__(self, base_url: str, model_name: str) -> None:
        # Step 1: Initialize Langfuse client for trace lifecycle management.
        # Why: Langfuse captures prompt versions, inputs, outputs, latency, and
        # token usage — enabling non-deterministic output scoring via Evals.
        self._langfuse = Langfuse()  # reads LANGFUSE_* env vars via pydantic-settings
        self.base_url = base_url
        self.model_name = model_name
        self.client = httpx.Client(timeout=60.0)

    @observe(as_type="generation")
    def synthesize_wiki(
        self,
        raw_note: RawNote,
        existing_articles: list[WikiArticle],
        *,
        trace_id: str | None = None,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> SynthesizedArticleSchema:
        # Step 2: Bind trace context metadata before the generative call.
        # Why: trace_id links this generation to the pipeline run (ContentId),
        # session_id groups all steps of a single pipeline execution,
        # user_id enables per-source telemetry aggregation.
        langfuse_context.update_current_trace(
            trace_id=trace_id or str(raw_note.content_id),
            session_id=session_id,
            user_id=user_id,
            tags=["synthesis", "wiki", self.model_name],
        )

        # Step 3: Retrieve the versioned prompt from Langfuse prompt registry.
        # Why: prompt_version links this generation to the exact prompt text
        # that produced the output, enabling reproducibility and A/B evaluation.
        prompt = self._langfuse.get_prompt(
            name="wiki-synthesis-v1",
            version=None,  # latest; pin to version int in production
        )
        rendered_prompt = prompt.compile(
            channel_name=raw_note.metadata.channel_name,
            title=raw_note.title,
            content=raw_note.transcript_text,
        )

        # Step 4: Bind model name and rendered prompt to the current generation span.
        langfuse_context.update_current_observation(
            model=self.model_name,
            input=rendered_prompt,
        )

        # Step 5: Execute the LLM call.
        response = self.client.post(
            f"{self.base_url}/api/generate",
            json={"model": self.model_name, "prompt": rendered_prompt, "format": "json", "stream": False},
        )
        response.raise_for_status()
        response_text = response.json().get("response", "")

        # Step 6: Bind output and token metadata to the current generation span.
        # Why: Output binding is required for Langfuse Eval scoring — the evaluator
        # reads `output` from the span to compute faithfulness and relevance scores.
        langfuse_context.update_current_observation(
            output=response_text,
            usage={"input": len(rendered_prompt.split()), "output": len(response_text.split())},
        )

        return SynthesizedArticleSchema(**json.loads(response_text))
```

### Execution Metadata Requirements

Capture on every generative Langfuse span:

| Metadata Field | Source | Langfuse Field |
|---------------|--------|----------------|
| `trace_id` | `ContentId` of processing entity | `trace_id` |
| `session_id` | Pipeline run ID (timestamp or UUID) | `session_id` |
| `user_id` | Source channel / operator ID | `user_id` |
| `model` | `settings.OLLAMA_MODEL` | `model` |
| `prompt_name` + `prompt_version` | Langfuse Prompt Registry | `input` metadata |
| `input` | Full rendered prompt string | `input` |
| `output` | Raw LLM response string | `output` |
| `latency_ms` | Auto-captured by `@observe` | `latency` |
| `token_count` | Word/token estimate or API response | `usage` |

### Pydantic-Settings Config Extension

```python
# config.py — Langfuse observability settings
LANGFUSE_SECRET_KEY: str = Field(default="", description="Langfuse secret key")
LANGFUSE_PUBLIC_KEY: str = Field(default="", description="Langfuse public key")
LANGFUSE_HOST: str = Field(default="https://cloud.langfuse.com", description="Langfuse host URL")
```

---

## 3. References & Checklist

- [project_layout.md](../stangler-doctor/references/project_layout.md) — directory structure verification.

- [ ] Re-read approved Specs and ADR from disk before starting?
- [ ] If LLM ADR: read Eval Rubrics from `docs/specs/EVAL-NNN-*.md`?
- [ ] Writing tests FIRST (TDD) before functional logic?
- [ ] Tests run and fail cleanly in Red state?
- [ ] Skeleton uses stubs + walkthrough comments before implementation?
- [ ] Inline comments restricted to complex code, ACL boundaries, or algorithms?
- [ ] All I/O isolated behind Ports & Adapters (ABCs/Protocols)?
- [ ] Domain models strictly segregated from persistence/ORM models?
- [ ] Config in `.env` and validated via Pydantic Settings?
- [ ] Google Style docstrings and strict type hints applied without `Any`?
- [ ] Code builds and passes `[ENV_EXEC] [TEST_EXEC]` cleanly?
- [ ] **LLM Adapters**: Langfuse client initialized in `__init__` using `pydantic-settings` env vars?
- [ ] **LLM Adapters**: Every generative call decorated with `@observe(as_type="generation")`?
- [ ] **LLM Adapters**: `trace_id`, `session_id`, `user_id`, contextual tags bound via `langfuse_context.update_current_trace()` pre-call?
- [ ] **LLM Adapters**: Prompt fetched versioned from Langfuse Prompt Registry (not hardcoded)?
- [ ] **LLM Eval Metadata**: `input`, `output`, `model`, `usage` bound via `langfuse_context.update_current_observation()`?
