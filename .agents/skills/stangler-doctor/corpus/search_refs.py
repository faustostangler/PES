"""Token-economic hybrid search CLI (SQLite FTS5 BM25 + sqlite-vec Cosine + RRF) for stangler-doctor.

Usage:
    uv run python .agents/skills/stangler-doctor/corpus/search_refs.py "query" [--chapter 02] [--top 5] [--mode hybrid|fts|vec]
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import struct
import sys
import time
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import sqlite_vec
import typer
from dotenv import load_dotenv
from google import genai
from google.genai import types

CORPUS_DIR = Path(__file__).resolve().parent
DB_PATH = CORPUS_DIR / "references.db"
DEFAULT_ENV_PATH = CORPUS_DIR.parents[3] / ".env"  # PES/.env

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIM = 768
RRF_K = 60
POOL_SIZE = 30
CHAPTER_POOL_SIZE = 150


def load_gemini_keys(env_path: Path = DEFAULT_ENV_PATH) -> list[str]:
    """Load Gemini API keys from PES/.env."""
    if env_path.exists():
        load_dotenv(env_path, override=False)
    raw = os.getenv("CRESMO_LLM_PROVIDERS__GEMINI_API__API_KEYS", "").strip()
    if not raw:
        fallback = os.getenv("GEMINI_API_KEY", "").strip()
        return [fallback] if fallback else []
    cleaned = raw.strip("'\"")
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, list):
            return [str(k).strip() for k in parsed if str(k).strip()]
    except json.JSONDecodeError:
        pass
    return [k.strip().strip("'\"") for k in cleaned.split(",") if k.strip()]


def connect_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Open read-only-friendly SQLite connection with sqlite-vec loaded."""
    if not db_path.exists():
        raise FileNotFoundError(f"Index database not found at {db_path}. Run build_index.py first.")
    conn = sqlite3.connect(str(db_path))
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    conn.row_factory = sqlite3.Row
    return conn


def pack_f32(vec: list[float]) -> bytes:
    """Serialize float list to little-endian float32 bytes for sqlite-vec."""
    return struct.pack(f"<{len(vec)}f", *vec)


def embed_query(query: str, keys: list[str]) -> bytes | None:
    """Generate 768-dim RETRIEVAL_QUERY embedding with key rotation; returns None on total failure."""
    if not keys:
        print("[warn] No Gemini API keys configured; falling back to FTS5 mode.", file=sys.stderr)
        return None
    for idx, key in enumerate(keys):
        try:
            client = genai.Client(api_key=key)
            resp = client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=[query],
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_QUERY",
                    output_dimensionality=EMBEDDING_DIM,
                ),
            )
            if resp.embeddings and resp.embeddings[0].values:
                return pack_f32(list(resp.embeddings[0].values))
        except Exception as exc:
            print(
                f"[warn] Query embedding failed on key#{idx + 1}: {str(exc)[:120]}",
                file=sys.stderr,
            )
    print("[warn] All Gemini keys failed for query embedding; degrading to FTS5.", file=sys.stderr)
    return None


def sanitize_fts_query(query: str, use_or: bool = False) -> str:
    """Convert raw user query into safe FTS5 query tokens."""
    tokens = re.findall(r"[A-Za-z0-9_]+", query)
    if not tokens:
        return ""
    joiner = " OR " if use_or else " "
    return joiner.join(f'"{t}"' for t in tokens)


def search_fts(
    conn: sqlite3.Connection,
    query: str,
    chapter: str | None,
    limit: int = POOL_SIZE,
) -> list[tuple[int, float]]:
    """Run FTS5 BM25 search (title=5.0, text=1.0). Returns list of (chunk_id, bm25_score)."""
    for use_or in (False, True):
        fts_q = sanitize_fts_query(query, use_or=use_or)
        if not fts_q:
            return []
        if chapter:
            sql = """
                SELECT f.rowid AS chunk_id, bm25(chunks_fts, 5.0, 1.0) AS score
                FROM chunks_fts f
                JOIN chunks c ON c.id = f.rowid
                JOIN articles a ON a.id = c.article_id
                WHERE chunks_fts MATCH ? AND a.chapter = ?
                ORDER BY score ASC
                LIMIT ?
            """
            rows = conn.execute(sql, (fts_q, chapter, limit)).fetchall()
        else:
            sql = """
                SELECT rowid AS chunk_id, bm25(chunks_fts, 5.0, 1.0) AS score
                FROM chunks_fts
                WHERE chunks_fts MATCH ?
                ORDER BY score ASC
                LIMIT ?
            """
            rows = conn.execute(sql, (fts_q, limit)).fetchall()
        if rows or use_or:
            return [(int(r["chunk_id"]), float(r["score"])) for r in rows]
    return []


def search_vec(
    conn: sqlite3.Connection,
    query_blob: bytes,
    chapter: str | None,
    limit: int = POOL_SIZE,
) -> list[tuple[int, float]]:
    """Run sqlite-vec cosine KNN search. Returns list of (chunk_id, cosine_distance)."""
    vec_count = conn.execute("SELECT COUNT(*) FROM chunks_vec").fetchone()[0]
    if vec_count == 0:
        print("[warn] chunks_vec is empty; falling back to FTS5.", file=sys.stderr)
        return []

    k_fetch = min(vec_count, CHAPTER_POOL_SIZE if chapter else limit)
    rows = conn.execute(
        """
        SELECT rowid AS chunk_id, distance
        FROM chunks_vec
        WHERE embedding MATCH ? AND k = ?
        ORDER BY distance ASC
        """,
        (query_blob, k_fetch),
    ).fetchall()

    if not chapter:
        return [(int(r["chunk_id"]), float(r["distance"])) for r in rows[:limit]]

    # Filter by chapter preserving distance order
    chunk_ids = [int(r["chunk_id"]) for r in rows]
    if not chunk_ids:
        return []
    placeholders = ",".join("?" for _ in chunk_ids)
    allowed = {
        int(r["id"])
        for r in conn.execute(
            f"""
            SELECT c.id
            FROM chunks c
            JOIN articles a ON a.id = c.article_id
            WHERE c.id IN ({placeholders}) AND a.chapter = ?
            """,
            (*chunk_ids, chapter),
        ).fetchall()
    }
    filtered = [(int(r["chunk_id"]), float(r["distance"])) for r in rows if int(r["chunk_id"]) in allowed]
    return filtered[:limit]


def fuse_rrf(
    fts_hits: list[tuple[int, float]],
    vec_hits: list[tuple[int, float]],
    k: int = RRF_K,
) -> list[tuple[int, float]]:
    """Combine ranked lists via Reciprocal Rank Fusion (k=60)."""
    scores: dict[int, float] = {}
    for rank, (cid, _) in enumerate(fts_hits, start=1):
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    for rank, (cid, _) in enumerate(vec_hits, start=1):
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


def make_snippet(text: str, max_chars: int = 180) -> str:
    """Create compact single-line snippet for token-economic agent consumption."""
    clean = re.sub(r"\s+", " ", text).strip()
    return clean[: max_chars - 1] + "…" if len(clean) > max_chars else clean


class SearchMode(StrEnum):
    """Supported corpus retrieval modes."""

    HYBRID = "hybrid"
    FTS = "fts"
    VEC = "vec"


app = typer.Typer(
    add_completion=False,
    help="Hybrid search (SQLite FTS5 BM25 + sqlite-vec Cosine + RRF) over stangler-doctor corpus.",
)


@app.command()
def main(
    query: Annotated[
        str,
        typer.Argument(help="Search query (exact terms, acronyms, or conceptual)."),
    ],
    chapter: Annotated[
        str | None,
        typer.Option("--chapter", help="Filter by 2-digit chapter (e.g. 02, 18)."),
    ] = None,
    top: Annotated[
        int,
        typer.Option("--top", help="Number of deduplicated articles to return."),
    ] = 5,
    mode: Annotated[
        SearchMode,
        typer.Option("--mode", help="Retrieval mode: hybrid, fts, or vec."),
    ] = SearchMode.HYBRID,
    db_path: Annotated[
        Path,
        typer.Option("--db-path", help="Path to SQLite references.db."),
    ] = DB_PATH,
    env_path: Annotated[
        Path,
        typer.Option("--env-path", help="Path to .env file with Gemini API keys."),
    ] = DEFAULT_ENV_PATH,
) -> None:
    """Query the stangler-doctor reference corpus."""
    t0 = time.monotonic()
    norm_chapter = chapter.zfill(2) if chapter else None
    conn = connect_db(db_path)

    effective_mode = mode.value
    fts_hits: list[tuple[int, float]] = []
    vec_hits: list[tuple[int, float]] = []

    if effective_mode in ("hybrid", "fts"):
        fts_hits = search_fts(conn, query, norm_chapter, limit=POOL_SIZE)

    if effective_mode in ("hybrid", "vec"):
        keys = load_gemini_keys(env_path)
        q_blob = embed_query(query, keys)
        if q_blob is not None:
            vec_hits = search_vec(conn, q_blob, norm_chapter, limit=POOL_SIZE)
        if not vec_hits:
            if effective_mode == "vec":
                effective_mode = "fts"
                fts_hits = search_fts(conn, query, norm_chapter, limit=POOL_SIZE)
            else:
                effective_mode = "fts (degraded)"

    if fts_hits and vec_hits:
        ranked = fuse_rrf(fts_hits, vec_hits)
    elif vec_hits:
        ranked = [(cid, 1.0 / (RRF_K + rank)) for rank, (cid, _) in enumerate(vec_hits, start=1)]
    else:
        ranked = [(cid, 1.0 / (RRF_K + rank)) for rank, (cid, _) in enumerate(fts_hits, start=1)]

    if not ranked:
        print(f"No matches for {query!r} (mode={effective_mode}, chapter={norm_chapter or 'all'}).")
        conn.close()
        return

    # Fetch metadata and deduplicate to best chunk per article
    chunk_ids = [cid for cid, _ in ranked]
    placeholders = ",".join("?" for _ in chunk_ids)
    meta_rows = {
        int(r["chunk_id"]): r
        for r in conn.execute(
            f"""
            SELECT c.id AS chunk_id, c.article_id, c.start_line, c.end_line, c.text,
                   a.chapter, a.filename, a.title
            FROM chunks c
            JOIN articles a ON a.id = c.article_id
            WHERE c.id IN ({placeholders})
            """,
            chunk_ids,
        ).fetchall()
    }

    seen_articles: set[int] = set()
    results: list[tuple[float, sqlite3.Row]] = []
    for cid, score in ranked:
        row = meta_rows.get(cid)
        if row is None:
            continue
        aid = int(row["article_id"])
        if aid in seen_articles:
            continue
        seen_articles.add(aid)
        results.append((score, row))
        if len(results) >= top:
            break

    elapsed_ms = (time.monotonic() - t0) * 1000
    print(f"Query: {query!r} | mode={effective_mode} | ch={norm_chapter or 'all'} | {elapsed_ms:.0f}ms")
    for rank, (score, row) in enumerate(results, start=1):
        anchor = f"docs/{row['filename']}#L{row['start_line']}-L{row['end_line']}"
        snippet = make_snippet(row["text"])
        print(f"#{rank} [{score:.4f} | ch{row['chapter']}] {row['title']} | {anchor} | {snippet}")

    conn.close()


if __name__ == "__main__":
    app()
