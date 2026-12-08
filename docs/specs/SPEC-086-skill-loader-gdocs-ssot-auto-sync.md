# SPEC-086: `SkillDocumentLoader` Google Docs SSOT Auto-Sync & Recursive Skill Resolution

- **ADR**: `ADR-086`
- **Scope**: `src/cresmo/infrastructure/adapters/prompts/gdoc_sync.py`, `src/cresmo/infrastructure/adapters/prompts/skill_loader.py`, `src/cresmo/infrastructure/config/storage.py`, `src/cresmo/infrastructure/adapters/prompts/json_provider.py`

## Functional Requirements

1. **`RemoteDocFetcher` & `GDocsCliDocFetcher`**:
   - `fetch(doc_id: str, tab_id: str | None = None) -> str` fetches clean Markdown text.
   - `GDocsCliDocFetcher` invokes `["gdocs", "readonly", "read", doc_id]` (appending `["--tab", tab_id]` when `tab_id` is non-empty) with `timeout=timeout_seconds`, `check=False`, `capture_output=True`, `text=True`.
   - Raises `RemoteDocFetchError` on missing executable, timeout, non-zero exit code, or blank stdout.
2. **`GDocSyncCache`**:
   - Cache key filename: `<doc_id>.md` when `tab_id is None`, else `<doc_id>__<tab_id>.md` (sanitized to `[A-Za-z0-9._-]`).
   - Fresh hit (`age <= ttl_seconds`): returns cached text without calling `fetcher`.
   - Miss or expired (`age > ttl_seconds` or `ttl_seconds == 0`): calls `fetcher.fetch(...)`, writes atomically via temp file + `os.replace`, returns fresh text.
   - `enabled=False`: never calls `fetcher`; returns disk cache if present, else `None`.
   - Fetch error with existing stale cache: logs warning/error and returns stale cached text.
   - Fetch error without cache: logs warning/error and returns `None`.
3. **`SkillDocumentLoader` Integration**:
   - Accepts optional `doc_syncer: GDocSyncCache | None = None`.
   - Resolves `gdocs readonly read <doc_id> [--tab <tab_id>]` references in `SKILL.md`: when sync returns non-empty content, emits the resolved remote document body (concatenating multiple doc refs in order if present).
   - Resolves relative skill dependencies matching `../<dep-skill>/SKILL.md` recursively, tracking `visited: frozenset[str]` to terminate cycles cleanly, and appends resolved dependency sections once per skill.
   - Backward compatible: skills with neither `gdocs` directives nor relative skill links behave identically to `ADR-071`.
4. **Configuration (`StorageConfig`)**:
   - `gdocs_sync_enabled: bool = True`
   - `gdocs_sync_ttl_seconds: int = 300` (`ge=0`)
   - `gdocs_sync_timeout_seconds: float = 15.0` (`gt=0.0`)
   - `gdocs_cache_dir: Path | None = None`

## Verification Gates

- Unit tests: `tests/cresmo/unit/infrastructure/test_gdoc_sync.py` & `tests/cresmo/unit/infrastructure/test_skill_loader.py` (100% hermetic, zero network/CLI calls).
- Static checks: `uv run ruff check`, `uv run mypy --strict`.
- Mutation verification: `mutmut` confirming 0 surviving mutants on `gdoc_sync.py` and `skill_loader.py`.
