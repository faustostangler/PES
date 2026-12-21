#!/usr/bin/env python3
"""Standalone CLI extractor for YouTube transcripts of the Refraction Course (PT-BR).

Follows the `extract_strabismus_handbook.py` / `extract_ontology_handbook.py` /
`extract_software_platform_ai_handbook.py` pattern:
- Parses all sequential lecture titles and YouTube URLs from `aulas_youtube_sequencial.md`.
- Fetches native subtitles/captions via `yt-dlp` (preferring manual PT subtitles, then
  original auto-captions `*-orig`, strictly rejecting `tlang=` machine translations).
- Reconstructs `json3` (with `vtt` fallback) into clean, deduplicated continuous prose paragraphs.
- Saves one Markdown file per video title in `transcripts/<video_title>.md` and caches results
  in `.cache/<video_id>.json` for idempotent resumption.
- Handles rate limits (HTTP 429) with exponential backoff and supports `--workers`, `--range`,
  `--delay`, `--force`, and `--dry-run`.
- Generates `00_INDEX.md` summarizing all extracted lectures, word counts, sizes, and failures.

Usage:
    .venv/bin/python playground/refraction_handbook/extract_refraction_handbook.py --dry-run
    .venv/bin/python playground/refraction_handbook/extract_refraction_handbook.py --range 1-5
    .venv/bin/python playground/refraction_handbook/extract_refraction_handbook.py --workers 3
    .venv/bin/python playground/refraction_handbook/extract_refraction_handbook.py --force
"""

from __future__ import annotations

import argparse
import html
import json
import random
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, urlparse

import httpx
import yt_dlp

OUT_DIR = Path("/home/stangler/gamer_d/Fausto Stangler/Documentos/Python/PES/playground/refraction_handbook")
SOURCE_LIST = OUT_DIR / "aulas_youtube_sequencial.md"
TRANSCRIPTS_DIR = OUT_DIR / "transcripts"
CACHE_DIR = OUT_DIR / ".cache"

PT_PRIORITY_LANGS: tuple[str, ...] = (
    "pt-orig",
    "pt-BR",
    "pt",
    "pt-PT",
    "en-orig",
    "en",
    "en-US",
)
SENTENCES_PER_PARAGRAPH = 5
ILLEGAL_FS_CHARS = re.compile(r'[\\/*?:"<>|]')
LINE_RE = re.compile(r"^\s*-\s*\[(.+?)\]\((https?://[^\s)]+)\)\s*$")
RATE_LIMIT_RE = re.compile(r"(429|too many requests|rate.?limit|quota|sign in to confirm)", re.I)

PLUGINS_LOCK = threading.Lock()
PLUGINS_LOADED = False
RATE_LOCK = threading.Lock()
COOLDOWN_UNTIL = 0.0


def ensure_yt_dlp_plugins_loaded() -> None:
    """Load yt-dlp plugins once per process to avoid importlib lock deadlocks across threads."""
    global PLUGINS_LOADED
    if PLUGINS_LOADED:
        return
    with PLUGINS_LOCK:
        if PLUGINS_LOADED:
            return
        try:
            import yt_dlp.plugins

            yt_dlp.plugins.load_all_plugins()
            PLUGINS_LOADED = True
        except Exception:
            PLUGINS_LOADED = True


def extract_video_id(url: str) -> str:
    """Extract the 11-char YouTube video ID from watch or short URLs."""
    parsed = urlparse(url)
    if parsed.hostname in {"youtu.be", "www.youtu.be"}:
        return parsed.path.lstrip("/").split("/")[0]
    qs = parse_qs(parsed.query)
    if "v" in qs and qs["v"]:
        return qs["v"][0]
    parts = [p for p in parsed.path.split("/") if p]
    return parts[-1] if parts else re.sub(r"[^a-zA-Z0-9_-]", "", url)[-11:]


def sanitize_filename(title: str) -> str:
    """Return an NTFS/POSIX-safe filename preserving the readable video title."""
    cleaned = ILLEGAL_FS_CHARS.sub(" - ", title)
    cleaned = re.sub(r"\s+", " ", cleaned).strip().rstrip(".")
    return cleaned or "untitled"


def load_videos() -> list[dict[str, Any]]:
    """Parse sequential video entries from `aulas_youtube_sequencial.md`."""
    assert SOURCE_LIST.exists(), f"Missing source list: {SOURCE_LIST}"
    videos: list[dict[str, Any]] = []
    seen_filenames: set[str] = set()

    for line in SOURCE_LIST.read_text(encoding="utf-8").splitlines():
        m = LINE_RE.match(line)
        if not m:
            continue
        title = m.group(1).strip()
        url = m.group(2).strip()
        vid = extract_video_id(url)
        base_name = sanitize_filename(title)
        filename = f"{base_name}.md"
        if filename.lower() in seen_filenames:
            filename = f"{base_name} ({vid}).md"
        seen_filenames.add(filename.lower())
        videos.append(
            {
                "index": len(videos) + 1,
                "title": title,
                "url": url,
                "video_id": vid,
                "filename": filename,
            }
        )

    assert videos, f"No video links parsed from {SOURCE_LIST}"
    return videos


def parse_range_selection(spec: str | None, total: int) -> set[int] | None:
    """Parse 1-based index selection like '1-10', '1,5,12', or 'all'."""
    if not spec or spec.strip().lower() == "all":
        return None
    selected: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            start = max(1, int(start_s))
            end = min(total, int(end_s))
            for n in range(start, end + 1):
                selected.add(n)
        else:
            n = int(part)
            if 1 <= n <= total:
                selected.add(n)
    return selected


def is_native_subtitle_url(url: str | None) -> bool:
    """Reject on-the-fly machine-translated subtitle URLs (`tlang=`) that trigger HTTP 429."""
    return bool(url) and "tlang=" not in str(url)


def pick_format(formats: list[dict[str, Any]]) -> tuple[str, str] | None:
    """Pick preferred native subtitle format (`json3` first, then `vtt`)."""
    for preferred_ext in ("json3", "vtt"):
        for fmt in formats:
            url = fmt.get("url")
            if fmt.get("ext") == preferred_ext and is_native_subtitle_url(url):
                return (str(url), preferred_ext)
    return None


def find_native_subtitle_track(info: dict[str, Any]) -> tuple[str, str, str, str] | None:
    """Locate best native subtitle track -> (url, ext, lang, source_kind)."""
    subtitles: dict[str, list[dict[str, Any]]] = info.get("subtitles") or {}
    auto_captions: dict[str, list[dict[str, Any]]] = info.get("automatic_captions") or {}

    # 1. Manual subtitles in prioritized Portuguese/English order
    for lang in PT_PRIORITY_LANGS:
        if lang in subtitles:
            picked = pick_format(subtitles[lang])
            if picked:
                return (picked[0], picked[1], lang, "subtitles")
    for lang, formats in subtitles.items():
        picked = pick_format(formats)
        if picked:
            return (picked[0], picked[1], lang, "subtitles")

    # 2. Automatic captions prioritizing explicit original tracks (`*-orig`)
    orig_keys = [k for k in auto_captions if k.endswith("-orig") or k == "orig"]
    orig_keys.sort(key=lambda k: (0 if "pt" in k.lower() else 1, k))
    for lang in orig_keys:
        picked = pick_format(auto_captions[lang])
        if picked:
            return (picked[0], picked[1], lang, "automatic_captions")

    for lang in PT_PRIORITY_LANGS:
        if lang in auto_captions:
            picked = pick_format(auto_captions[lang])
            if picked:
                return (picked[0], picked[1], lang, "automatic_captions")

    for lang, formats in auto_captions.items():
        picked = pick_format(formats)
        if picked:
            return (picked[0], picked[1], lang, "automatic_captions")

    return None


def reconstruct_json3_paragraphs(data: dict[str, Any]) -> str:
    """Reconstruct YouTube `json3` subtitle events into clean prose paragraphs."""
    events: list[dict[str, Any]] = data.get("events", [])
    paragraphs: list[str] = []
    chunks: list[str] = []

    for event in events:
        if "segs" not in event or event.get("aAppend"):
            continue
        raw = "".join(str(seg.get("utf8", "")) for seg in event["segs"])
        text = re.sub(r"\s+", " ", html.unescape(raw)).strip()
        if not text:
            continue
        chunks.append(text)
        if len(chunks) >= SENTENCES_PER_PARAGRAPH or text.endswith((".", "!", "?")):
            paragraphs.append(" ".join(chunks))
            chunks = []

    if chunks:
        paragraphs.append(" ".join(chunks))

    return "\n\n".join(paragraphs).strip()


def parse_vtt_paragraphs(vtt_text: str) -> str:
    """Fallback parser converting WebVTT rolling captions into deduplicated paragraphs."""
    lines: list[str] = []
    last_line = ""
    for raw in vtt_text.splitlines():
        s = raw.strip()
        if (
            not s
            or s.startswith("WEBVTT")
            or s.startswith("Kind:")
            or s.startswith("Language:")
            or "-->" in s
            or s.isdigit()
        ):
            continue
        s = re.sub(r"<[^>]+>", "", s)
        s = re.sub(r"\s+", " ", html.unescape(s)).strip()
        if not s or s == last_line:
            continue
        lines.append(s)
        last_line = s

    paragraphs: list[str] = []
    buf: list[str] = []
    for line in lines:
        buf.append(line)
        if len(buf) >= SENTENCES_PER_PARAGRAPH or line.endswith((".", "!", "?")):
            paragraphs.append(" ".join(buf))
            buf = []
    if buf:
        paragraphs.append(" ".join(buf))
    return "\n\n".join(paragraphs).strip()


def format_duration(seconds: int | float | None) -> str:
    """Format duration seconds as HH:MM:SS or MM:SS."""
    if not seconds:
        return "N/A"
    total = int(seconds)
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def cache_path_for(video_id: str) -> Path:
    return CACHE_DIR / f"{video_id}.json"


def build_markdown(video: dict[str, Any], total: int, record: dict[str, Any]) -> str:
    """Render individual lecture transcript Markdown."""
    duration = format_duration(record.get("duration"))
    lang = record.get("lang") or "unknown"
    source_kind = record.get("source_kind") or "unknown"
    body = record.get("body", "").strip()
    return (
        f"# {video['title']}\n\n"
        f"- **Ordem:** {video['index']:03d}/{total:03d}\n"
        f"- **Vídeo:** {video['url']}\n"
        f"- **Duração:** {duration}\n"
        f"- **Legenda:** `{lang}` ({source_kind})\n\n"
        f"---\n\n"
        f"{body}\n"
    )


def wait_global_cooldown() -> None:
    """Pause worker if another thread triggered a YouTube rate-limit cooldown."""
    with RATE_LOCK:
        remaining = COOLDOWN_UNTIL - time.time()
    if remaining > 0:
        time.sleep(remaining)


def trigger_global_cooldown(seconds: float) -> None:
    """Coordinate backoff across all workers when YouTube returns HTTP 429."""
    global COOLDOWN_UNTIL
    with RATE_LOCK:
        target = time.time() + seconds
        if target > COOLDOWN_UNTIL:
            COOLDOWN_UNTIL = target


def seed_cache_from_existing_md(videos: list[dict[str, Any]]) -> int:
    """Populate `.cache/<video_id>.json` from already-written transcript `.md` files."""
    seeded = 0
    for v in videos:
        md_path = TRANSCRIPTS_DIR / v["filename"]
        cpath = cache_path_for(v["video_id"])
        if not md_path.exists() or cpath.exists():
            continue
        content = md_path.read_text(encoding="utf-8")
        parts = content.split("\n---\n", 1)
        body = parts[1].strip() if len(parts) == 2 else content.strip()
        if len(body) >= 100 and not body.startswith("[ERRO"):
            cpath.write_text(
                json.dumps(
                    {
                        "ok": True,
                        "video_id": v["video_id"],
                        "title": v["title"],
                        "url": v["url"],
                        "lang": "cached",
                        "source_kind": "seeded_md",
                        "duration": None,
                        "body": body,
                        "seeded": True,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            seeded += 1
    return seeded


def extract_one(
    video: dict[str, Any],
    total: int,
    delay: float = 0.5,
    force: bool = False,
) -> dict[str, Any]:
    """Fetch, parse, cache, and save one video's transcript."""
    vid = video["video_id"]
    idx = video["index"]
    title = video["title"]
    cpath = cache_path_for(vid)
    out_path = TRANSCRIPTS_DIR / video["filename"]

    if not force and cpath.exists():
        try:
            cached = json.loads(cpath.read_text(encoding="utf-8"))
            if cached.get("ok") and cached.get("body"):
                if not out_path.exists():
                    out_path.write_text(build_markdown(video, total, cached), encoding="utf-8")
                words = len(cached["body"].split())
                print(f"  [CACHE] {idx:03d}/{total:03d} {title} ({words} words)", flush=True)
                return cached
        except Exception:
            pass

    ydl_opts: dict[str, Any] = {
        "skip_download": True,
        "ignore_no_formats_error": True,
        "extractor_args": {"youtube": {"skip": ["dash", "hls"]}},
        "quiet": True,
        "no_warnings": True,
    }

    last_err = ""
    for attempt in range(6):
        wait_global_cooldown()
        if delay > 0:
            time.sleep(delay + random.uniform(0.0, 0.35))

        try:
            ensure_yt_dlp_plugins_loaded()
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(video["url"], download=False)

            if not info:
                raise RuntimeError("yt-dlp returned empty metadata")

            track = find_native_subtitle_track(info)
            if not track:
                last_err = "Nenhuma legenda/transcrição nativa disponível no YouTube"
                record = {
                    "ok": False,
                    "video_id": vid,
                    "title": title,
                    "url": video["url"],
                    "duration": info.get("duration"),
                    "lang": None,
                    "source_kind": None,
                    "body": "",
                    "error": last_err,
                }
                print(f"  [NO-SUB] {idx:03d}/{total:03d} {title}", flush=True)
                return record

            sub_url, ext, lang, source_kind = track
            with httpx.Client(timeout=30.0, follow_redirects=True) as client:
                resp = client.get(sub_url)
                if resp.status_code == 429:
                    raise RuntimeError("HTTP 429 Too Many Requests fetching subtitle track")
                resp.raise_for_status()
                raw_text = resp.text

            if ext == "json3":
                body = reconstruct_json3_paragraphs(json.loads(raw_text))
            else:
                body = parse_vtt_paragraphs(raw_text)

            if not body.strip():
                raise RuntimeError(f"Empty transcript parsed from {ext} track ({lang})")

            record = {
                "ok": True,
                "video_id": vid,
                "title": title,
                "url": video["url"],
                "duration": info.get("duration"),
                "lang": lang,
                "source_kind": source_kind,
                "body": body,
            }
            cpath.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
            out_path.write_text(build_markdown(video, total, record), encoding="utf-8")
            words = len(body.split())
            print(
                f"  [OK]    {idx:03d}/{total:03d} {title} ({words} words, {lang}/{source_kind})",
                flush=True,
            )
            return record

        except Exception as exc:
            last_err = str(exc).strip().replace("\n", " ")[:240]
            if RATE_LIMIT_RE.search(last_err):
                backoff = min(120.0, 15.0 * (2**attempt) + random.uniform(2.0, 8.0))
                print(
                    f"  [429]   {idx:03d}/{total:03d} {vid} attempt {attempt + 1}: cooling down {backoff:.0f}s ({last_err})",
                    flush=True,
                )
                trigger_global_cooldown(backoff)
                time.sleep(backoff)
            else:
                backoff = min(30.0, 3.0 * (attempt + 1))
                print(
                    f"  [RETRY] {idx:03d}/{total:03d} {vid} attempt {attempt + 1} in {backoff:.0f}s: {last_err}",
                    flush=True,
                )
                time.sleep(backoff)

    print(f"  [FAIL]  {idx:03d}/{total:03d} {title}: {last_err}", flush=True)
    return {
        "ok": False,
        "video_id": vid,
        "title": title,
        "url": video["url"],
        "duration": None,
        "lang": None,
        "source_kind": None,
        "body": "",
        "error": last_err,
    }


def write_index(all_videos: list[dict[str, Any]], results_by_id: dict[str, dict[str, Any]]) -> Path:
    """Write `00_INDEX.md` summarizing all lectures and linking to each transcript file."""
    total = len(all_videos)
    ok_count = 0
    total_words = 0

    rows: list[str] = []
    for v in all_videos:
        vid = v["video_id"]
        md_path = TRANSCRIPTS_DIR / v["filename"]
        rec = results_by_id.get(vid)
        if not rec and cache_path_for(vid).exists():
            try:
                rec = json.loads(cache_path_for(vid).read_text(encoding="utf-8"))
            except Exception:
                rec = None

        if md_path.exists():
            txt = md_path.read_text(encoding="utf-8")
            body = txt.split("\n---\n", 1)[1] if "\n---\n" in txt else txt
            words = len(body.split())
            kb = len(txt.encode("utf-8")) / 1024
            ok_count += 1
            total_words += words
            link_path = "./transcripts/" + quote(v["filename"])
            lang = (rec or {}).get("lang") or "pt"
            rows.append(
                f"| **{v['index']:03d}** | [{v['title']}]({link_path}) | [YouTube]({v['url']}) | `{lang}` | {words:,} | {kb:.1f} KB | OK |"
            )
        else:
            err = (rec or {}).get("error") or "Pendente"
            rows.append(
                f"| **{v['index']:03d}** | {v['title']} | [YouTube]({v['url']}) | — | 0 | 0 KB | {err} |"
            )

    header = [
        "# Refração — Transcrições das Aulas YouTube (Handbook)\n",
        f"Extraído de `{SOURCE_LIST.name}` ({ok_count}/{total} aulas extraídas, {total_words:,} palavras totais).\n",
        "| # | Aula (Transcrição) | Vídeo | Legenda | Palavras | Tamanho | Status |",
        "| :-: | :--- | :-: | :-: | :-: | :-: | :--- |",
    ]
    index_path = OUT_DIR / "00_INDEX.md"
    index_path.write_text("\n".join(header + rows) + "\n", encoding="utf-8")
    return index_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract YouTube transcripts for the Refraction Handbook.")
    parser.add_argument("--workers", type=int, default=3, help="Concurrent video extractions (default: 3)")
    parser.add_argument("--delay", type=float, default=0.5, help="Per-request polite delay in seconds (default: 0.5)")
    parser.add_argument("--range", dest="range_spec", type=str, default="all", help="1-based video range, e.g. '1-10' or '1,5,12' (default: all)")
    parser.add_argument("--force", action="store_true", help="Ignore cache and re-extract selected videos")
    parser.add_argument("--dry-run", action="store_true", help="Parse source list and print plan without fetching")
    args = parser.parse_args()

    all_videos = load_videos()
    selected_indices = parse_range_selection(args.range_spec, len(all_videos))
    videos = [v for v in all_videos if selected_indices is None or v["index"] in selected_indices]

    print(
        f"[INIT] Source={SOURCE_LIST.name} | Selected={len(videos)}/{len(all_videos)} | "
        f"Workers={args.workers} | Delay={args.delay}s",
        flush=True,
    )

    if args.dry_run:
        for v in videos:
            print(f"  {v['index']:03d} [{v['video_id']}] -> transcripts/{v['filename']}")
        return

    TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if not args.force:
        seeded = seed_cache_from_existing_md(all_videos)
        if seeded:
            print(f"[INIT] Seeded {seeded} transcripts from existing .md files.", flush=True)

    results_by_id: dict[str, dict[str, Any]] = {}
    ok_count = 0
    err_count = 0

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {
            ex.submit(extract_one, v, len(all_videos), args.delay, args.force): v["video_id"]
            for v in videos
        }
        for fut in as_completed(futs):
            rec = fut.result()
            results_by_id[rec["video_id"]] = rec
            if rec.get("ok"):
                ok_count += 1
            else:
                err_count += 1

    index_path = write_index(all_videos, results_by_id)
    print(
        f"\nALL DONE! ok={ok_count}/{len(videos)} | err={err_count} | "
        f"transcripts_dir={TRANSCRIPTS_DIR} | index={index_path}",
        flush=True,
    )


if __name__ == "__main__":
    main()
