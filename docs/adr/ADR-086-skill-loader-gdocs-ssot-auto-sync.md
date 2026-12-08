# ADR-086: Automatic Google Docs SSOT Sync & Recursive Dependency Resolution in `SkillDocumentLoader`

- **Status**: Accepted
- **Date**: 2026-12-08
- **Bounded Context**: `cresmo` (Infrastructure — Prompt Enrichment & Skill Resolution)
- **Supersedes / Extends**: `ADR-071` (`SkillDocumentLoader`)

## Context

Style guides and anti-pattern catalogs are now maintained as Single Source of Truth (SSOT) Google Docs (e.g., `Universal Style & Antipattern Guide` at Doc ID `1jGIsvA8Vt4ddFNmyPxPxJNDDM33MjCD5mzIwnu3tN18`, tab `t.0`), referenced by thin pointer skills under `.agents/skills/*/SKILL.md` (such as `universal-antipattern-style-guide`) and composed by domain style skills (such as `cresmo-style-guide`).

While interactive Antigravity agents execute `gdocs readonly read <DOC_ID>` at runtime, the Python Cresmo pipeline loads `.agents/skills/cresmo-style-guide/SKILL.md` directly from disk via `SkillDocumentLoader` (`src/cresmo/infrastructure/adapters/prompts/skill_loader.py`) to populate `{{cresmo-style-guide}}` in system prompts. Without remote SSOT sync and relative skill dependency resolution, Python pipeline stages would inject only a pointer stub instead of the live SSOT rules.

## Decision

1. **Hexagonal Remote Fetcher Protocol (`RemoteDocFetcher`)**:
   - Introduce `src/cresmo/infrastructure/adapters/prompts/gdoc_sync.py` defining a `RemoteDocFetcher` Protocol (`fetch(doc_id: str, tab_id: str | None = None) -> str`) and a default `GDocsCliDocFetcher` adapter invoking `gdocs readonly read <doc_id> [--tab <tab_id>]` via `subprocess.run` (argument list only, never `shell=True`, bounded timeout).
2. **TTL Disk Cache & Graceful Degradation (`GDocSyncCache`)**:
   - Cache fetched Markdown per `(doc_id, tab_id)` on disk under a gitignored cache directory (`gdocs_cache_dir`, defaulting to `<data_dir>/cache/gdocs` or `.cache/gdocs`) using atomic replacement (`os.replace`).
   - Within `gdocs_sync_ttl_seconds` (default `300`), serve directly from disk cache without invoking `gdocs`.
   - On fetch failure (offline, timeout, missing binary, auth error, non-zero exit), log a structured error via `structlog` and fall back to stale disk cache (`Stale-While-Offline Fallback`); if no cache exists, return `None` so `SkillDocumentLoader` preserves local `SKILL.md` content without crashing the pipeline.
3. **Recursive Skill Resolution & Cycle Guard in `SkillDocumentLoader`**:
   - Detect `gdocs readonly read <doc_id> [--tab <tab_id>]` directives in `SKILL.md` and resolve them through `GDocSyncCache`.
   - Detect relative skill links (`../<dep-skill>/SKILL.md`) and recursively resolve and inline referenced skills with an immutable `visited: frozenset[str]` cycle guard.
4. **Centralized Configuration (`pydantic-settings`)**:
   - Add `gdocs_sync_enabled`, `gdocs_sync_ttl_seconds`, `gdocs_sync_timeout_seconds`, and `gdocs_cache_dir` to `StorageConfig` (`src/cresmo/infrastructure/config/storage.py`).

## Consequences

- **Positive**: Python pipeline stages (`gap_filler`, `long_expander`, `wide_expander`) automatically receive live Google Docs SSOT rules with zero duplicated rule text in Git.
- **Positive**: Hermetic unit testing via injected fake `RemoteDocFetcher`; resilient offline operation via atomic stale disk cache.
- **Trade-off**: First uncached pipeline run after TTL expiration incurs one `gdocs` CLI subprocess call (~1–3s).
