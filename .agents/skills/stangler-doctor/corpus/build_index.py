"""Incremental, resumable hybrid index builder (SQLite FTS5 + sqlite-vec) for stangler-doctor.

Parses all Markdown files in corpus/docs/, splits articles on `Source:` boundaries,
creates ~400-word overlapping chunks with exact 1-indexed line anchors (#Lstart-Lend),
populates SQLite FTS5 (BM25), and generates 768-dim embeddings via Gemini Free Tier
(`gemini-embedding-001`) with multi-key rotation and exponential backoff.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import sqlite3
import struct
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

import sqlite_vec
import typer
from dotenv import load_dotenv
from google import genai
from google.genai import types

CORPUS_DIR = Path(__file__).resolve().parent
DOCS_DIR = CORPUS_DIR / "docs"
DB_PATH = CORPUS_DIR / "references.db"
LOCK_PATH = Path("/tmp/stangler_doctor_build_index.lock")
DEFAULT_ENV_PATH = CORPUS_DIR.parents[3] / ".env"  # PES/.env

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIM = 768
CHUNK_WORDS = 400
CHUNK_OVERLAP = 50
BATCH_SIZE = 25
MAX_CHUNK_CHARS = 8000


@dataclass(frozen=True)
class ParsedArticle:
    """Single article extracted from a chapter Markdown file."""

    chapter: str
    filename: str
    title: str
    url: str | None
    start_line: int
    end_line: int
    content_hash: str
    lines: list[tuple[int, str]]


@dataclass(frozen=True)
class TextChunk:
    """Overlapping text chunk anchored to exact 1-indexed file lines."""

    chunk_idx: int
    start_line: int
    end_line: int
    text: str


def load_gemini_keys(env_path: Path = DEFAULT_ENV_PATH) -> list[str]:
    """Load Gemini API keys from PES/.env supporting JSON array or comma-separated string."""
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
    """Open SQLite connection with sqlite-vec extension loaded and WAL enabled."""
    conn = sqlite3.connect(str(db_path))
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    """Create relational, FTS5, and sqlite-vec tables if absent."""
    conn.executescript(
        f"""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chapter TEXT NOT NULL,
            filename TEXT NOT NULL,
            title TEXT NOT NULL,
            url TEXT,
            start_line INTEGER NOT NULL,
            end_line INTEGER NOT NULL,
            content_hash TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_articles_chapter ON articles(chapter);
        CREATE INDEX IF NOT EXISTS idx_articles_filename ON articles(filename);
        CREATE INDEX IF NOT EXISTS idx_articles_hash ON articles(content_hash);

        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
            chunk_idx INTEGER NOT NULL,
            start_line INTEGER NOT NULL,
            end_line INTEGER NOT NULL,
            text TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_chunks_article_id ON chunks(article_id);

        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
            title,
            text,
            tokenize='porter unicode61'
        );

        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_vec USING vec0(
            embedding float[{EMBEDDING_DIM}] distance_metric=cosine
        );
        """
    )
    conn.commit()


def clean_title(raw: str) -> str:
    """Strip glued NotebookLM metadata suffixes from a Source: title."""
    t = re.split(
        r"(?:Type:\s*Pasted Text|URL:\s*https?://|WebSync metadata)",
        raw,
        maxsplit=1,
    )[0]
    t = t.replace("\\_", "_").strip()
    t = re.sub(r"\s+", " ", t)
    return t[:240] if t else "Untitled"


def parse_markdown_file(file_path: Path) -> list[ParsedArticle]:
    """Parse a chapter Markdown file into Source:-delimited articles with exact line numbers."""
    filename = file_path.name
    ch_match = re.match(r"^(\d{2})\b", filename)
    chapter = ch_match.group(1) if ch_match else "00"

    raw_lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
    source_indices = [
        idx for idx, line in enumerate(raw_lines) if line.startswith("Source:")
    ]

    articles: list[ParsedArticle] = []

    if not source_indices:
        # Standalone document (e.g., DevOps/DDD spec or technology_stack_reference.md)
        heading = next(
            (ln.lstrip("# ").strip() for ln in raw_lines if ln.startswith("# ")),
            file_path.stem,
        )
        numbered = [(i + 1, ln) for i, ln in enumerate(raw_lines)]
        full_text = "\n".join(raw_lines)
        digest = hashlib.sha256(f"{filename}:{full_text}".encode("utf-8")).hexdigest()
        articles.append(
            ParsedArticle(
                chapter=chapter,
                filename=filename,
                title=heading[:240],
                url=None,
                start_line=1,
                end_line=max(1, len(raw_lines)),
                content_hash=digest,
                lines=numbered,
            )
        )
        return articles

    for idx_pos, start_idx in enumerate(source_indices):
        end_idx = (
            source_indices[idx_pos + 1]
            if idx_pos + 1 < len(source_indices)
            else len(raw_lines)
        )
        # Trim trailing separator/blank lines for tight line anchors
        actual_end = end_idx
        while actual_end > start_idx + 1 and raw_lines[actual_end - 1].strip() in (
            "",
            "-" * 80,
            "---",
        ):
            actual_end -= 1

        seg_lines = raw_lines[start_idx:actual_end]
        raw_title = seg_lines[0][len("Source:") :].strip()
        title = clean_title(raw_title)

        seg_text = "\n".join(seg_lines)
        url_m = re.search(r"(?:URL:\s*|url:\s*)(https?://[^\s\"'<>]+)", seg_text[:2000])
        url = url_m.group(1).replace("\\_", "_").rstrip(".,;)") if url_m else None

        digest = hashlib.sha256(
            f"{filename}:{start_idx + 1}:{seg_text}".encode("utf-8")
        ).hexdigest()
        numbered = [(start_idx + 1 + offset, ln) for offset, ln in enumerate(seg_lines)]
        articles.append(
            ParsedArticle(
                chapter=chapter,
                filename=filename,
                title=title,
                url=url,
                start_line=start_idx + 1,
                end_line=actual_end,
                content_hash=digest,
                lines=numbered,
            )
        )
    return articles


def chunk_article(article: ParsedArticle) -> list[TextChunk]:
    """Split article into ~400-word overlapping chunks preserving exact 1-indexed line ranges."""
    # Build token stream preserving source line numbers: list of (line_no, word)
    tokens: list[tuple[int, str]] = []
    for line_no, text in article.lines:
        stripped = text.strip()
        if not stripped or stripped == "-" * 80:
            continue
        for word in stripped.split():
            tokens.append((line_no, word))

    if not tokens:
        return [
            TextChunk(
                chunk_idx=0,
                start_line=article.start_line,
                end_line=article.end_line,
                text=article.title,
            )
        ]

    chunks: list[TextChunk] = []
    step = max(1, CHUNK_WORDS - CHUNK_OVERLAP)
    chunk_idx = 0
    pos = 0
    n = len(tokens)

    while pos < n:
        end_pos = min(n, pos + CHUNK_WORDS)
        window = tokens[pos:end_pos]
        start_line = window[0][0]
        end_line = window[-1][0]
        chunk_text = " ".join(w for _, w in window)[:MAX_CHUNK_CHARS]
        chunks.append(
            TextChunk(
                chunk_idx=chunk_idx,
                start_line=start_line,
                end_line=end_line,
                text=chunk_text,
            )
        )
        chunk_idx += 1
        if end_pos >= n:
            break
        pos += step

    return chunks


def sync_fts_corpus(conn: sqlite3.Connection, docs_dir: Path) -> tuple[int, int]:
    """Parse all corpus Markdown files and incrementally populate articles, chunks, and FTS5."""
    md_files = sorted(docs_dir.glob("*.md"))
    if not md_files:
        raise FileNotFoundError(f"No .md files found in {docs_dir}")

    existing_hashes: dict[str, int] = {
        row[0]: row[1]
        for row in conn.execute("SELECT content_hash, id FROM articles").fetchall()
    }
    seen_hashes: set[str] = set()
    inserted_articles = 0
    inserted_chunks = 0

    for md_file in md_files:
        articles = parse_markdown_file(md_file)
        for art in articles:
            seen_hashes.add(art.content_hash)
            if art.content_hash in existing_hashes:
                continue
            cur = conn.execute(
                """
                INSERT INTO articles (chapter, filename, title, url, start_line, end_line, content_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    art.chapter,
                    art.filename,
                    art.title,
                    art.url,
                    art.start_line,
                    art.end_line,
                    art.content_hash,
                ),
            )
            article_id = cur.lastrowid
            assert article_id is not None
            inserted_articles += 1

            art_chunks = chunk_article(art)
            for ch in art_chunks:
                c_cur = conn.execute(
                    """
                    INSERT INTO chunks (article_id, chunk_idx, start_line, end_line, text)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (article_id, ch.chunk_idx, ch.start_line, ch.end_line, ch.text),
                )
                chunk_id = c_cur.lastrowid
                assert chunk_id is not None
                conn.execute(
                    "INSERT INTO chunks_fts (rowid, title, text) VALUES (?, ?, ?)",
                    (chunk_id, art.title, ch.text),
                )
                inserted_chunks += 1
        conn.commit()

    # Remove stale articles if files were deleted/replaced
    stale_ids = [aid for h, aid in existing_hashes.items() if h not in seen_hashes]
    if stale_ids:
        for aid in stale_ids:
            cids = [
                r[0]
                for r in conn.execute(
                    "SELECT id FROM chunks WHERE article_id = ?", (aid,)
                ).fetchall()
            ]
            for cid in cids:
                conn.execute("DELETE FROM chunks_fts WHERE rowid = ?", (cid,))
                conn.execute("DELETE FROM chunks_vec WHERE rowid = ?", (cid,))
            conn.execute("DELETE FROM articles WHERE id = ?", (aid,))
        conn.commit()

    return inserted_articles, inserted_chunks


class KeyRotator:
    """Round-robin Gemini API key rotator with per-key cooldown on 429/rate-limit."""

    def __init__(self, keys: list[str]) -> None:
        if not keys:
            raise ValueError(
                "No Gemini API keys found in CRESMO_LLM_PROVIDERS__GEMINI_API__API_KEYS"
            )
        self.keys = keys
        self.clients = [genai.Client(api_key=k) for k in keys]
        self.cooldown_until = [0.0] * len(keys)
        self.idx = 0

    def next_client(self) -> tuple[int, genai.Client]:
        """Return next available (key_index, Client), sleeping if all keys are cooling down."""
        now = time.monotonic()
        for offset in range(len(self.keys)):
            candidate = (self.idx + offset) % len(self.keys)
            if self.cooldown_until[candidate] <= now:
                self.idx = (candidate + 1) % len(self.keys)
                return candidate, self.clients[candidate]

        earliest = min(self.cooldown_until)
        wait_s = max(0.5, earliest - now)
        print(
            f"[rate-limit] All {len(self.keys)} keys cooling down; sleeping {wait_s:.1f}s...",
            file=sys.stderr,
            flush=True,
        )
        time.sleep(wait_s)
        best = self.cooldown_until.index(earliest)
        self.idx = (best + 1) % len(self.keys)
        return best, self.clients[best]

    def penalize(self, key_idx: int, backoff_s: float) -> None:
        """Put a rate-limited key on cooldown."""
        self.cooldown_until[key_idx] = time.monotonic() + backoff_s


def pack_f32(vec: list[float]) -> bytes:
    """Serialize float list to little-endian float32 bytes for sqlite-vec."""
    return struct.pack(f"<{len(vec)}f", *vec)


def build_embeddings(
    conn: sqlite3.Connection,
    keys: list[str],
    batch_size: int = BATCH_SIZE,
    throttle_s: float = 0.35,
    max_batches: int | None = None,
) -> tuple[int, int]:
    """Resumably embed all chunks missing from chunks_vec using Gemini Free Tier."""
    pending = conn.execute(
        """
        SELECT c.id, a.title, c.text
        FROM chunks c
        JOIN articles a ON a.id = c.article_id
        WHERE c.id NOT IN (SELECT rowid FROM chunks_vec)
        ORDER BY c.id
        """
    ).fetchall()

    total_pending = len(pending)
    if total_pending == 0:
        print("All chunks already embedded in chunks_vec.", flush=True)
        return 0, 0

    rotator = KeyRotator(keys)
    embedded = 0
    batches_done = 0
    t0 = time.monotonic()

    print(
        f"Embedding {total_pending:,d} pending chunks with {len(keys)} Gemini keys "
        f"(model={EMBEDDING_MODEL}, dim={EMBEDDING_DIM}, batch={batch_size})...",
        flush=True,
    )

    for start in range(0, total_pending, batch_size):
        if max_batches is not None and batches_done >= max_batches:
            break
        batch = pending[start : start + batch_size]
        ids = [row[0] for row in batch]
        texts = [f"{row[1]}\n\n{row[2]}" for row in batch]

        attempt = 0
        while True:
            key_idx, client = rotator.next_client()
            try:
                resp = client.models.embed_content(
                    model=EMBEDDING_MODEL,
                    contents=texts,
                    config=types.EmbedContentConfig(
                        task_type="RETRIEVAL_DOCUMENT",
                        output_dimensionality=EMBEDDING_DIM,
                    ),
                )
                embeddings = resp.embeddings
                assert embeddings is not None and len(embeddings) == len(ids)
                rows_to_insert = [
                    (cid, pack_f32(list(emb.values)))
                    for cid, emb in zip(ids, embeddings, strict=True)
                    if emb.values is not None
                ]
                conn.executemany(
                    "INSERT OR REPLACE INTO chunks_vec (rowid, embedding) VALUES (?, ?)",
                    rows_to_insert,
                )
                conn.commit()
                embedded += len(rows_to_insert)
                batches_done += 1
                break
            except Exception as exc:
                attempt += 1
                msg = str(exc)
                is_rate = "429" in msg or "RESOURCE_EXHAUSTED" in msg or "quota" in msg.lower()
                delay_m = re.search(r"retryDelay['\"]?:\s*['\"]?(\d+(?:\.\d+)?)s", msg)
                if delay_m:
                    backoff = float(delay_m.group(1)) + 1.0
                else:
                    backoff = min(65.0, (2.0 ** min(attempt, 5)) + (10.0 if is_rate else 1.0))
                rotator.penalize(key_idx, backoff)
                print(
                    f"[warn] key#{key_idx + 1} failed (attempt {attempt}): {msg[:160]} -> cooldown {backoff:.1f}s",
                    file=sys.stderr,
                    flush=True,
                )
                if attempt >= len(keys) * 4:
                    print(
                        f"[stop] Persistent API failure after {attempt} attempts. "
                        f"Progress saved ({embedded:,d}/{total_pending:,d}). Re-run to resume.",
                        file=sys.stderr,
                        flush=True,
                    )
                    return embedded, total_pending - embedded

        if batches_done % 20 == 0 or start + batch_size >= total_pending:
            elapsed = time.monotonic() - t0
            rate = embedded / max(elapsed, 0.001)
            eta = (total_pending - embedded) / max(rate, 0.001)
            print(
                f"  [progress] {embedded:,d}/{total_pending:,d} chunks "
                f"({embedded / total_pending * 100:.1f}%) | {rate:.1f} ch/s | ETA {eta / 60:.1f}m",
                flush=True,
            )

        if throttle_s > 0:
            time.sleep(throttle_s)

    return embedded, total_pending - embedded


app = typer.Typer(
    add_completion=False,
    help="Build or incrementally update the hybrid FTS5 + sqlite-vec corpus index.",
)


def acquire_single_instance_lock(lock_path: Path = LOCK_PATH) -> object:
    """Acquire non-blocking exclusive OS lock so only one build_index.py runs at a time."""
    lock_file = lock_path.open("a+", encoding="utf-8")
    try:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock_file.seek(0)
        holder_pid = lock_file.read().strip() or "unknown"
        lock_file.close()
        print(
            f"[lock] Another build_index.py instance is already running "
            f"(pid={holder_pid}, lock={lock_path}). Exiting.",
            file=sys.stderr,
            flush=True,
        )
        raise typer.Exit(code=0) from None
    lock_file.seek(0)
    lock_file.truncate()
    lock_file.write(f"{os.getpid()}\n")
    lock_file.flush()
    return lock_file


@app.command()
def main(
    docs_dir: Annotated[
        Path,
        typer.Option("--docs-dir", help="Directory containing chapter Markdown files."),
    ] = DOCS_DIR,
    db_path: Annotated[
        Path,
        typer.Option("--db-path", help="Path to SQLite references.db."),
    ] = DB_PATH,
    env_path: Annotated[
        Path,
        typer.Option("--env-path", help="Path to .env file with Gemini API keys."),
    ] = DEFAULT_ENV_PATH,
    fts_only: Annotated[
        bool,
        typer.Option("--fts-only", help="Only build SQLite + FTS5 (skip embeddings)."),
    ] = False,
    batch_size: Annotated[
        int,
        typer.Option("--batch-size", help="Chunks per Gemini embedding batch."),
    ] = BATCH_SIZE,
    throttle: Annotated[
        float,
        typer.Option("--throttle", help="Seconds to sleep between API batches."),
    ] = 0.35,
    max_batches: Annotated[
        int | None,
        typer.Option("--max-batches", help="Optional cap on embedding batches."),
    ] = None,
) -> None:
    """Build or update the hybrid FTS5 + sqlite-vec reference index."""
    _lock_handle = acquire_single_instance_lock(LOCK_PATH)
    t0 = time.monotonic()
    conn = connect_db(db_path)
    init_schema(conn)

    new_arts, new_chunks = sync_fts_corpus(conn, docs_dir)
    tot_arts = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    tot_chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    tot_vecs = conn.execute("SELECT COUNT(*) FROM chunks_vec").fetchone()[0]
    print(
        f"FTS5 sync done in {time.monotonic() - t0:.1f}s | "
        f"+{new_arts:,d} articles (total {tot_arts:,d}) | "
        f"+{new_chunks:,d} chunks (total {tot_chunks:,d}) | "
        f"embedded so far: {tot_vecs:,d}/{tot_chunks:,d}",
        flush=True,
    )

    if not fts_only:
        keys = load_gemini_keys(env_path)
        embedded, remaining = build_embeddings(
            conn,
            keys=keys,
            batch_size=batch_size,
            throttle_s=throttle,
            max_batches=max_batches,
        )
        print(f"Embedding run complete: +{embedded:,d} embedded, {remaining:,d} remaining.", flush=True)

    conn.close()


if __name__ == "__main__":
    app()
