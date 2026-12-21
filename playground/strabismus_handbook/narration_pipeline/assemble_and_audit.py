#!/usr/bin/env python3
"""Assemble and audit final TTS-safe teleprompter narration chapters from `.cache` S3 outputs.

Usage:
    python3 assemble_and_audit.py both                   # assemble + audit all ready chapters
    python3 assemble_and_audit.py assemble --chapter 01
    python3 assemble_and_audit.py audit --chapter 01
    python3 assemble_and_audit.py audit --unit ch01_u01_1_1_1__b1
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

PIPELINE_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PIPELINE_DIR / "manifest.json"
LOGS_DIR = PIPELINE_DIR / "logs"

BANNED_CHARS_RE = re.compile(r"[*_`~>\[\]|—–/&\\=≥≤<Δ°±×µμ$%+ºª²³;•●▪◦★☆✓✅❌⚠️🎯🚀]")
URL_RE = re.compile(r"https?://|www\.", re.I)
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF]")
ABBREV_RE = re.compile(r"\b(EUA|nº|art\.|Dr\.|Dra\.|Sr\.|Sra\.|etc\.|vs\.|séc\.|St\.|aprox\.|p\.\s*ex\.)")
UNIT_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(mm|cm|km|kg|mg|mcg|mL|ml|dB|Hz|nm|ms|µm|μm|wpm|g|m|D|L)\b")
ISO_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b")
ROMAN_CTX_RE = re.compile(
    r"\b(nervo|zona|estágio|tipo|grupo|grau|século|classe|fase)\s+(I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|XIX|XX|XXI)\b|"
    r"\b(II|III|IV|VI|VII|VIII|IX|XI|XII)\s+(nervo|par|cúpula|edição)\b",
    re.I,
)
ASR_RE = re.compile(r"\b(eh|hã|aham|uhum|cê|vc|pq|tô)\b", re.I)
WHITE_LABEL_RE = re.compile(
    r"\b(neste vídeo|nesse vídeo|aqui no canal|na tela|qr code|inscreva-se|deixe o like|deixa o like|"
    r"comenta aqui|link da descrição|elementar|veritasium|thales|derek)\b",
    re.I,
)
ANTITHESIS_RE = re.compile(
    r"\b(não é apenas|não é só|não se trata de|não se trata apenas|não apenas .{1,40} mas também|"
    r"deixa de ser .{1,40} e vira|deixou de ser .{1,40} e virou)\b",
    re.I,
)
CLICHE_RE = re.compile(
    r"\b(em suma|em conclusão|vale ressaltar|é fundamental destacar|é importante destacar|cabe salientar|"
    r"diante do exposto|no cenário atual|em última análise|mergulhar fundo|catalis\w*|holístic\w*|"
    r"paradigm\w*|sinergi\w*|desvel\w*|intrínsec\w*|robust\w*|crucial|cruciais)\b",
    re.I,
)
BANNED_LEX_RE = re.compile(
    r"\b(forj\w*|mold\w*|abrig\w*|fardo\w*|trav\w*|tec(?:e|eu|er|em|endo|eram|iam|ia|eria|esse)\w*|"
    r"orquestr\w*|tapeçari\w*|arquitetur\w*|fatur\w*|fissur\w*|autópsi\w*)\b",
    re.I,
)
META_OP_RE = re.compile(r"\b(oper(?:a|am|ando|ava|avam|ou)\s+(?:como|em|com|por|no|na|sob|dentro))\b", re.I)
TRANS_RE = re.compile(r"\b(assumindo que|realizou que|suportar a teoria|eventualmente)\b", re.I)
SUP_RE = re.compile(r"[¹²³⁴⁵⁶⁷⁸⁹⁰]")
SPACED_HYPHEN_RE = re.compile(r"\s-\s")
LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
DUP_WORD_RE = re.compile(r"\b([a-zà-ú]{2,})\s+\1\b", re.I)
STAGE_DIR_RE = re.compile(r"\((?:risos|pausa|respira|silêncio|corta|tom:[^)]*)\)", re.I)
EXTRA_INFO_RE = re.compile(r"extra info|informação extra", re.I)
RATIO_RE = re.compile(r"\b\d+:\d+\b")

ACRONYM_SKIP = {"EUA", "III", "IV", "VI", "VII", "VIII", "IX", "XII", "XIII", "XIX", "XX", "XXI", "XXII"}


def assemble(manifest: dict[str, Any], ch_filter: str | None = None) -> None:
    out_dir = Path(manifest["paths"]["out_narration_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    for ch in manifest["chapters"]:
        if ch_filter and ch["ch_num"] != ch_filter:
            continue
        parts: list[str] = []
        missing: list[str] = []
        for u in ch["units"]:
            s3 = Path(u["s3_path"])
            if not s3.exists():
                missing.append(u["id"])
                continue
            txt = s3.read_text(encoding="utf-8").strip().replace("\r\n", "\n").replace("\r", "\n")
            parts.append(txt)
        if missing:
            print(f"[WARN] Ch{ch['ch_num']} ({ch['slug']}) missing {len(missing)}/{len(ch['units'])} S3 units: {missing[:5]}")
            if not parts:
                continue
        out_path = Path(ch["output_teleprompter_path"])
        full = re.sub(r"\n{3,}", "\n\n", "\n\n".join(parts) + "\n")
        out_path.write_text(full, encoding="utf-8")
        print(f"[ASSEMBLED] {out_path.name} ({len(full.split()):,} words, {len(full):,} chars, {len(parts)}/{len(ch['units'])} units)")

    # Rebuild 00_INDEX.md
    idx_lines = [
        f"# {manifest['title']} — Roteiros de Narração (Teleprompter v4)\n",
        f"**Espinha dorsal:** {manifest['global_spine']}\n",
        "| Ato | Cap. | Arquivo | Unidades | Palavras (Cache) | Palavras (Teleprompter) |",
        "| :-: | :-: | :--- | :-: | :-: | :-: |",
    ]
    for ch in manifest["chapters"]:
        out_path = Path(ch["output_teleprompter_path"])
        if out_path.exists():
            w = len(out_path.read_text(encoding="utf-8").split())
            link = f"[{ch['ch_num']} — {ch['title']}](./{out_path.name})"
        else:
            w = 0
            link = f"{ch['ch_num']} — {ch['title']} *(pendente)*"
        idx_lines.append(f"| {ch['act_roman']} | **{ch['ch_num']}** | {link} | {ch['unit_count']} | {ch['total_words']:,} | {w:,} |")
    (out_dir / "00_INDEX.md").write_text("\n".join(idx_lines) + "\n", encoding="utf-8")


def audit_text(txt: str, src_txt: str, label: str) -> dict[str, Any]:
    lines = txt.splitlines()
    issues: list[dict[str, Any]] = []

    def add(kind: str, lineno: int, snippet: str) -> None:
        issues.append({"kind": kind, "line": lineno, "text": snippet[:140]})

    if lines and not re.match(r"^#{2,3}\s+\S", lines[0]):
        add("START_NOT_H2_H3", 1, lines[0])

    headings: list[tuple[int, str, str, int]] = []
    para_words: list[tuple[int, int]] = []
    words_since_heading = 0

    for i, ln in enumerate(lines, 1):
        if ln.startswith("#"):
            if re.match(r"^#\s+", ln):
                add("H1_FORBIDDEN", i, ln)
            elif not re.match(r"^#{2,4}\s+\S", ln):
                add("BAD_HEADING_LEVEL", i, ln)
            title = re.sub(r"^#+\s+", "", ln).strip()
            headings.append((i, ln.split()[0], title, words_since_heading))
            words_since_heading = 0
            tw = len(title.split())
            if tw > 8 or tw < 2:
                add("HEADING_LEN", i, f"{tw}w: {ln}")
            if title.endswith(".") or title.endswith(":"):
                add("HEADING_PUNCT", i, ln)
            if re.match(r"^\d", title):
                add("HEADING_NUM", i, ln)
            if BANNED_CHARS_RE.search(title):
                add("HEADING_CHAR", i, ln)
            continue

        if not ln.strip():
            continue
        if re.match(r"^-{3,}$", ln.strip()):
            add("HR_RULE", i, ln)
        if LIST_RE.match(ln):
            add("LIST_LINE", i, ln)

        wcount = len(ln.split())
        para_words.append((i, wcount))
        words_since_heading += wcount
        if wcount > 125:
            add("PARA_LONG", i, f"{wcount}w: {ln[:90]}")

        for m in BANNED_CHARS_RE.finditer(ln):
            add(f"CHAR_{repr(m.group(0))}", i, ln[max(0, m.start() - 15) : m.end() + 15])
        if URL_RE.search(ln):
            add("URL", i, ln)
        if EMOJI_RE.search(ln):
            add("EMOJI", i, ln)
        for m in ABBREV_RE.finditer(ln):
            add("ABBREV", i, ln[max(0, m.start() - 15) : m.end() + 15])
        for m in UNIT_RE.finditer(ln):
            add("UNIT", i, ln[max(0, m.start() - 15) : m.end() + 15])
        if ISO_DATE_RE.search(ln):
            add("ISO_DATE", i, ln)
        for m in ROMAN_CTX_RE.finditer(ln):
            add("ROMAN", i, m.group(0))
        for m in ASR_RE.finditer(ln):
            add("ASR_OR_TRUNC", i, ln[max(0, m.start() - 15) : m.end() + 15])
        for m in WHITE_LABEL_RE.finditer(ln):
            add("WHITE_LABEL", i, m.group(0))
        for m in ANTITHESIS_RE.finditer(ln):
            add("ANTITHESIS", i, m.group(0))
        for m in CLICHE_RE.finditer(ln):
            add("CLICHE", i, ln[max(0, m.start() - 15) : m.end() + 15])
        for m in BANNED_LEX_RE.finditer(ln):
            add("BANNED_LEX", i, ln[max(0, m.start() - 20) : m.end() + 20])
        for m in META_OP_RE.finditer(ln):
            add("META_OPERAR", i, m.group(0))
        for m in TRANS_RE.finditer(ln):
            add("TRANSLATIONESE", i, m.group(0))
        if SUP_RE.search(ln):
            add("SUPERSCRIPT", i, ln)
        if SPACED_HYPHEN_RE.search(ln):
            add("SPACED_HYPHEN", i, ln)
        for m in DUP_WORD_RE.finditer(ln):
            add("DUP_WORD", i, m.group(0))
        if STAGE_DIR_RE.search(ln):
            add("STAGE_DIR", i, ln)
        if EXTRA_INFO_RE.search(ln):
            add("EXTRA_INFO_LEAK", i, ln)
        for m in RATIO_RE.finditer(ln):
            add("RATIO", i, m.group(0))

    norm_out = txt.lower().replace(".", "").replace(",", "")
    src_nums = sorted(set(re.findall(r"\b\d{2,}(?:[.,]\d+)?\b", src_txt)))
    missing_nums = [n for n in src_nums if n.replace(".", "").replace(",", "") not in norm_out and n not in txt]
    src_acronyms = sorted(set(re.findall(r"\b[A-Z]{3,}\d*\b", src_txt)) - ACRONYM_SKIP)
    missing_acronyms = [a for a in src_acronyms if a not in txt]

    by_kind: dict[str, list[dict[str, Any]]] = {}
    for it in issues:
        by_kind.setdefault(it["kind"], []).append(it)

    avg_pw = round(sum(w for _, w in para_words) / max(1, len(para_words)), 1)
    max_pw = max((w for _, w in para_words), default=0)
    total_w = len(txt.split())
    src_w = len(src_txt.split())
    return {
        "target": label,
        "src_words": src_w,
        "words": total_w,
        "ratio": round(total_w / max(1, src_w), 2),
        "headings": len(headings),
        "avg_words_per_heading": round(total_w / max(1, len(headings)), 1),
        "paragraphs": len(para_words),
        "avg_para_words": avg_pw,
        "max_para_words": max_pw,
        "total_issues": len(issues),
        "counts": {k: len(v) for k, v in sorted(by_kind.items())},
        "missing_nums_count": len(missing_nums),
        "missing_nums_sample": missing_nums[:30],
        "missing_acronyms": missing_acronyms,
        "issues": issues,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Assemble and audit Strabismus v4 teleprompter scripts.")
    parser.add_argument("mode", nargs="?", default="both", choices=["assemble", "audit", "both"])
    parser.add_argument("--chapter", type=str, default="", help="Optional 2-digit chapter filter (e.g. 01)")
    parser.add_argument("--unit", type=str, default="", help="Audit a single S3 unit_id directly")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    ch_filter = args.chapter.zfill(2) if args.chapter else None
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    if args.unit:
        for ch in manifest["chapters"]:
            for u in ch["units"]:
                if u["id"] == args.unit:
                    s3 = Path(u["s3_path"])
                    if not s3.exists():
                        raise SystemExit(f"S3 file missing: {s3}")
                    r = audit_text(s3.read_text(encoding="utf-8"), Path(u["src_path"]).read_text(encoding="utf-8"), u["id"])
                    print(json.dumps(r, ensure_ascii=False, indent=2))
                    return
        raise SystemExit(f"Unit not found: {args.unit}")

    if args.mode in ("assemble", "both"):
        assemble(manifest, ch_filter)

    if args.mode in ("audit", "both"):
        reports: list[dict[str, Any]] = []
        for ch in manifest["chapters"]:
            if ch_filter and ch["ch_num"] != ch_filter:
                continue
            out_path = Path(ch["output_teleprompter_path"])
            if not out_path.exists():
                continue
            src_concat = "\n\n".join(Path(u["src_path"]).read_text(encoding="utf-8") for u in ch["units"])
            r = audit_text(out_path.read_text(encoding="utf-8"), src_concat, out_path.name)
            (LOGS_DIR / f"audit_ch{ch['ch_num']}.json").write_text(
                json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            reports.append({k: v for k, v in r.items() if k != "issues"})
        print(json.dumps(reports, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
