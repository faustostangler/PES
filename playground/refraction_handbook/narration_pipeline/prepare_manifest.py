#!/usr/bin/env python3
"""Prepare manifest, per-cache source chunks, SSOT mirrors, and blueprint slices for Refraction narration pipeline.

Reads the verified NotebookLM cache units in `handbook/.cache/*.json` in canonical order
from `indice-v4.json` + `extract_refraction_nlm_handbook.py`, attaching the constant
5-Act `GLOBAL_SPINE`, Act-level narrative scenarios, and Chapter-level thematic scenarios.

Usage:
    python3 prepare_manifest.py                     # build manifest.json + src/*.md + sync ssot/
    python3 prepare_manifest.py --refresh-ssot      # pull fresh SSOT docs live from Google Docs
    python3 prepare_manifest.py --slice-blueprint 01
    python3 prepare_manifest.py --slice-blueprint all
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

PIPELINE_DIR = Path(__file__).resolve().parent
REFRACTION_DIR = PIPELINE_DIR.parent
PES_ROOT = REFRACTION_DIR.parent.parent
HANDBOOK_DIR = REFRACTION_DIR / "handbook"
CACHE_DIR = HANDBOOK_DIR / ".cache"
OUT_NARRATION_DIR = REFRACTION_DIR / "refraction_v1_narration"

SRC_DIR = PIPELINE_DIR / "src"
SSOT_DIR = PIPELINE_DIR / "ssot"
BLUEPRINTS_DIR = PIPELINE_DIR / "blueprints"
BP_SLICES_DIR = PIPELINE_DIR / "bp_slices"
STAGE1_DIR = PIPELINE_DIR / "stage1_expanded"
STAGE2_DIR = PIPELINE_DIR / "stage2_narrative"
STAGE3_DIR = PIPELINE_DIR / "stage3_teleprompter"
LOGS_DIR = PIPELINE_DIR / "logs"
MANIFEST_PATH = PIPELINE_DIR / "manifest.json"

SKILLS_DIR = PES_ROOT / ".agents" / "skills"
FALLBACK_SSOT_SRC = Path("/home/stangler/.gemini/antigravity/brain/34b3db18-77d9-421a-8c52-887797aa7340/scratch/ssot")
LOCAL_TELEPROMPTER_SSOT = SKILLS_DIR / "teleprompter-telling" / "teleprompter-telling-ssot.md"
AGY_SSOT_MODEL = "gemini-helium-low"


def _resolve_agy_bin() -> str | None:
    """Locate the Antigravity CLI (`agy`) across PATH and standard install locations."""
    candidates = [
        shutil.which("agy"),
        os.path.expanduser("~/.local/bin/agy"),
        os.path.expanduser("~/.gemini/bin/agy"),
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    return None

# Maps local SSOT cache filename -> original skill directory containing SKILL.md (source of truth for Doc IDs)
SKILL_SSOT_SOURCES: dict[str, str] = {
    "universal_antipattern.md": "universal-antipattern-style-guide",
    "elementar_telling.md": "elementar-telling",
    "veritassium_telling.md": "veritassium-telling",
    "teleprompter_telling.md": "teleprompter-telling",
}

GDOCS_CMD_RE = re.compile(r"gdocs\s+readonly\s+read\s+([A-Za-z0-9_-]{20,})(?:\s+--tab\s+([A-Za-z0-9_.-]+))?")
GDOCS_URL_RE = re.compile(r"docs\.google\.com/document/d/([A-Za-z0-9_-]{20,})(?:[^\s)]*?[?&]tab=([A-Za-z0-9_.-]+))?")


def resolve_ssot_doc_from_skill(skill_dir_name: str) -> tuple[str, list[str]]:
    """Extract the primary Google Doc ID (and optional --tab flag) dynamically from the original SKILL.md."""
    skill_md = SKILLS_DIR / skill_dir_name / "SKILL.md"
    if not skill_md.exists():
        raise FileNotFoundError(f"Original SKILL.md not found: {skill_md}")
    text = skill_md.read_text(encoding="utf-8")
    # Primary SSOT URL is declared at top of SKILL.md (`Fonte única de verdade (SSOT): ...`) or first gdocs command
    m = GDOCS_URL_RE.search(text) or GDOCS_CMD_RE.search(text)
    if not m:
        raise ValueError(f"No Google Doc ID found inside {skill_md}")
    doc_id = m.group(1)
    tab = m.group(2)
    extra_args = ["--tab", tab] if tab else []
    return doc_id, extra_args

# Constant 5-Act narrative spine and per-Act thematic scenarios aligned with GLOBAL_SPINE
ACTS: dict[int, dict[str, Any]] = {
    1: {
        "act_num": 1,
        "act_roman": "I",
        "act_title": "A Luz, a Física e a Medida da Visão",
        "chapters": [1, 2, 3],
        "act_scenario": (
            "Sala de optotipos, bancada de física óptica e laboratório de frente de onda: percorremos "
            "a psicofísica e a fotometria da visão, a natureza quântica da luz e dos lasers, e a "
            "óptica geométrica (Snell, prismas, lentes, Sturm, Zernike) que sustenta toda a refração."
        ),
        "act_handoff_in": "Abertura geral do tratado: apresentar a visão como grandeza física e psicofísica mensurável.",
        "act_handoff_out": "Com luz, ondas e geometria dominadas, entramos no Ato II para ver como o olho vivo, a acomodação e a binocularidade aplicam essas leis.",
    },
    2: {
        "act_num": 2,
        "act_roman": "II",
        "act_title": "O Olho como Instrumento Óptico e suas Ametropias",
        "chapters": [4, 5],
        "act_scenario": (
            "Laboratório de óptica fisiológica e ambulatório de nosologia refrativa: do modelo "
            "esquemático de Gullstrand, acomodação e vergências até emetropização, miopia, "
            "hipermetropia, astigmatismo, anisometropia e aniseiconia."
        ),
        "act_handoff_in": "Recebemos do Ato I as leis ópticas para aplicá-las ao olho humano e classificar seus erros refrativos.",
        "act_handoff_out": "Com as ametropias classificadas, avançamos ao Ato III para medir, prescrever e tratar na clínica.",
    },
    3: {
        "act_num": 3,
        "act_roman": "III",
        "act_title": "O Consultório: Medir, Prescrever e Proteger",
        "chapters": [6, 7, 8, 9],
        "act_scenario": (
            "Consultório propedêutico e ambulatório de prescrição: retinoscopia, subjetiva, "
            "cicloplegia, receita do adulto e presbiopia, oftalmopediatria com ambliopia e rastreio, "
            "e controle de miopia com atropina, lentes especiais, Ortho-K e miopia patológica."
        ),
        "act_handoff_in": "Aplicamos a nosologia do Ato II à rotina de medir e prescrever em adultos e crianças.",
        "act_handoff_out": "Com diagnóstico e conduta clínica estabelecidos, passamos no Ato IV aos dispositivos e procedimentos que corrigem o olho.",
    },
    4: {
        "act_num": 4,
        "act_roman": "IV",
        "act_title": "Lentes, Cirurgia e Reabilitação",
        "chapters": [10, 11, 12, 13],
        "act_scenario": (
            "Laboratório óptico, contatologia, centro cirúrgico refrativo e serviço de baixa visão: "
            "materiais e montagem de lentes, lentes de contato, PRK/LASIK/SMILE, pIOL/RLE, biometria "
            "e fórmulas de LIO, e reabilitação funcional com ampliação, telescópios e orientação e mobilidade."
        ),
        "act_handoff_in": "Transformamos a prescrição do Ato III em dispositivos, cirurgias e reabilitação.",
        "act_handoff_out": "Com a tecnologia terapêutica completa, fechamos no Ato V com o marco legal, a história e a prática integrada.",
    },
    5: {
        "act_num": 5,
        "act_roman": "V",
        "act_title": "Lei, Memória e Prática Integrada",
        "chapters": [14, 15, 16],
        "act_scenario": (
            "Escritório jurídico-sanitário, acervo histórico 1886–1911 e apêndice de consultório: "
            "legislação, ética e aptidão visual no Brasil, quarentena de normas e condutas superadas, "
            "e comunicação clínica com erro médico na refração."
        ),
        "act_handoff_in": "Situamos a técnica do Ato IV dentro do marco legal, da história e da comunicação clínica.",
        "act_handoff_out": "Fechamento definitivo do tratado enciclopédico de Refração e Óptica Ocular.",
    },
}


def act_for_chapter(ch_idx: int) -> dict[str, Any]:
    for act in ACTS.values():
        if ch_idx in act["chapters"]:
            return act
    raise ValueError(f"No Act configured for chapter index {ch_idx}")


def _refresh_ssot_via_agy(resolved: list[tuple[str, str, str, list[str]]]) -> set[str]:
    """Pull all 4 live Google Docs SSOTs in one fast `agy` turn with fallback + exponential backoff."""
    agy_bin = _resolve_agy_bin()
    if not agy_bin:
        print("[SSOT-WARN] Neither `gdocs` nor `agy` found on PATH; cannot pull live SSOTs.")
        return set()

    before_mtimes: dict[str, float] = {}
    shell_steps: list[str] = []
    for fname, _skill_dir, doc_id, extra_args in resolved:
        dst = SSOT_DIR / fname
        tmp = SSOT_DIR / f".{fname}.tmp"
        before_mtimes[fname] = dst.stat().st_mtime if dst.exists() else 0.0
        extra_str = " ".join(shlex.quote(a) for a in extra_args)
        cmd_part = f"gdocs readonly read {shlex.quote(doc_id)}" + (f" {extra_str}" if extra_str else "")
        shell_steps.append(
            f"{cmd_part} > {shlex.quote(str(tmp))} && "
            f"[ $(wc -c < {shlex.quote(str(tmp))}) -gt 1000 ] && "
            f"mv {shlex.quote(str(tmp))} {shlex.quote(str(dst))}"
        )

    chained = " && ".join(shell_steps)
    prompt = (
        "Execute exatamente o comando bash abaixo uma única vez usando `run_command` e responda apenas OK ou o erro:\n"
        f"```bash\n{chained}\n```"
    )
    models_to_try = [AGY_SSOT_MODEL, "gemini-helium-medium"]
    for attempt, model in enumerate(models_to_try):
        print(f"[SSOT-AGY] Pulling {len(resolved)} live Google Docs SSOTs via `{Path(agy_bin).name}` ({model})...")
        r = subprocess.run(
            [
                agy_bin,
                "--output-format",
                "json",
                "--model",
                model,
                "--mode",
                "auto",
                "--dangerously-skip-permissions",
                "--disable-slash-commands",
                "--print-timeout",
                "180s",
                "--add-dir",
                str(SSOT_DIR),
                f"--print={prompt}",
            ],
            cwd=str(PES_ROOT),
            capture_output=True,
            text=True,
        )
        if r.returncode == 0:
            break
        err = (r.stderr or r.stdout).strip()[:200]
        print(f"[SSOT-WARN] agy live SSOT refresh failed on {model} (rc={r.returncode}): {err}")
        if attempt + 1 < len(models_to_try):
            wait_s = min(60, 10 * (2**attempt))
            print(f"[SSOT-RETRY] Falling back to {models_to_try[attempt + 1]} in {wait_s}s...")
            time.sleep(wait_s)

    refreshed: set[str] = set()
    for fname, skill_dir, doc_id, _ in resolved:
        dst = SSOT_DIR / fname
        if dst.exists() and dst.stat().st_size > 1000 and dst.stat().st_mtime > before_mtimes[fname]:
            print(f"[SSOT-LIVE] {skill_dir} ({doc_id}) -> {fname} ({dst.stat().st_size:,} B via agy)")
            refreshed.add(fname)
    return refreshed


def _all_ssots_fresh(max_age_hours: float) -> bool:
    """Return True if all 4 SSOT files exist, are non-empty, and are newer than `max_age_hours`."""
    if max_age_hours <= 0:
        return False
    cutoff = time.time() - (max_age_hours * 3600.0)
    for fname in SKILL_SSOT_SOURCES:
        dst = SSOT_DIR / fname
        if not dst.exists() or dst.stat().st_size <= 1000 or dst.stat().st_mtime < cutoff:
            return False
    return True


def sync_ssot(refresh: bool = False, *, force: bool = True, max_age_hours: float = 6.0) -> None:
    """Sync all 4 SSOT style guides into `narration_pipeline/ssot/` using Doc IDs parsed from original SKILL.md files."""
    SSOT_DIR.mkdir(parents=True, exist_ok=True)
    refreshed: set[str] = set()

    if refresh and not force and _all_ssots_fresh(max_age_hours):
        print(
            f"[SSOT-FRESH] All 4 SSOTs in `ssot/` are < {max_age_hours:g}h old "
            "(skipping live pull; use --force-refresh-ssot to force)."
        )
        return

    if refresh:
        resolved: list[tuple[str, str, str, list[str]]] = []
        for fname, skill_dir_name in SKILL_SSOT_SOURCES.items():
            try:
                doc_id, extra_args = resolve_ssot_doc_from_skill(skill_dir_name)
                resolved.append((fname, skill_dir_name, doc_id, extra_args))
            except (OSError, ValueError) as exc:
                print(f"[SSOT-WARN] Could not resolve Doc ID from {skill_dir_name}: {exc}")

        gdocs_bin = shutil.which("gdocs")
        if gdocs_bin:
            for fname, skill_dir_name, doc_id, extra_args in resolved:
                dst = SSOT_DIR / fname
                r = subprocess.run([gdocs_bin, "readonly", "read", doc_id, *extra_args], capture_output=True, text=True)
                if r.returncode == 0 and len(r.stdout.strip()) > 1000:
                    dst.write_text(r.stdout, encoding="utf-8")
                    print(f"[SSOT-LIVE] {skill_dir_name} ({doc_id}) -> {fname} ({len(r.stdout):,} chars)")
                    refreshed.add(fname)
                else:
                    err = (r.stderr or r.stdout).strip()[:160]
                    print(f"[SSOT-WARN] Direct gdocs pull failed for {skill_dir_name} ({doc_id}): {err}")
        elif resolved:
            refreshed = _refresh_ssot_via_agy(resolved)

    for fname in SKILL_SSOT_SOURCES:
        if fname in refreshed:
            continue
        dst = SSOT_DIR / fname
        if dst.exists() and dst.stat().st_size > 1000:
            if refresh:
                print(f"[SSOT-KEEP] Retaining existing cached {fname} ({dst.stat().st_size:,} B)")
            continue
        fallback = FALLBACK_SSOT_SRC / fname
        if fallback.exists():
            shutil.copy2(fallback, dst)
            print(f"[SSOT-COPY] {fallback.name} -> {dst} ({dst.stat().st_size:,} B)")
        elif fname == "teleprompter_telling.md" and LOCAL_TELEPROMPTER_SSOT.exists():
            shutil.copy2(LOCAL_TELEPROMPTER_SSOT, dst)
            print(f"[SSOT-COPY] local mirror -> {dst} ({dst.stat().st_size:,} B)")
        else:
            print(f"[SSOT-MISSING] Could not populate {dst}. Run with --refresh-ssot when gdocs/agy auth is active.")


def _load_extractor_module() -> Any:
    """Dynamically load `extract_refraction_nlm_handbook.py` without mutating sys.path."""
    module_path = REFRACTION_DIR / "extract_refraction_nlm_handbook.py"
    spec = importlib.util.spec_from_file_location("extract_refraction_nlm_handbook", module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load extractor module from {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_manifest(refresh_ssot: bool = False, allow_partial: bool = False) -> dict[str, Any]:
    """Read `indice-v4.json` + `.cache/*.json` and emit `manifest.json` + `src/*.md`."""
    extractor = _load_extractor_module()

    for d in (
        PIPELINE_DIR,
        SRC_DIR,
        SSOT_DIR,
        BLUEPRINTS_DIR,
        BP_SLICES_DIR,
        STAGE1_DIR,
        STAGE2_DIR,
        STAGE3_DIR,
        LOGS_DIR,
        OUT_NARRATION_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)

    sync_ssot(refresh=refresh_ssot)

    root_title, chapters = extractor.load_chapters()
    manifest_chapters: list[dict[str, Any]] = []
    flat_units: list[dict[str, Any]] = []

    for ch_pos, ch in enumerate(chapters):
        ch_idx: int = ch["idx"]
        ch_num: str = ch["num"]
        slug = Path(ch["filename"]).stem
        act = act_for_chapter(ch_idx)
        tasks = ch["tasks"]
        prev_ch = chapters[ch_pos - 1] if ch_pos > 0 else None
        next_ch = chapters[ch_pos + 1] if ch_pos + 1 < len(chapters) else None

        units: list[dict[str, Any]] = []
        seen_l2: set[str] = set()
        ch_total_words = 0

        present = [
            (i, t) for i, t in enumerate(tasks) if not allow_partial or extractor.cache_path_for(t["task_id"]).exists()
        ]
        if not present:
            continue
        for u_idx, task in present:
            task_id: str = task["task_id"]
            cache_file = extractor.cache_path_for(task_id)
            if not cache_file.exists():
                raise FileNotFoundError(f"Missing cache file for task {task_id}: {cache_file}")
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if not cached.get("ok") or not cached.get("body", "").strip():
                raise ValueError(f"Invalid or empty cache file: {cache_file}")

            body = cached["body"].strip() + "\n"
            safe_tid = task_id.replace(".", "_")
            unit_id = f"ch{ch_num}_u{u_idx + 1:02d}_{safe_tid}"
            src_path = SRC_DIR / f"{unit_id}.md"
            src_path.write_text(body, encoding="utf-8")

            words = len(body.split())
            ch_total_words += words

            # Top-level L2 section inside this chapter (e.g. "1.1" from "1.1.1")
            top_l2 = ".".join(task["parent_prefix"].split(".")[:2]) if "." in task["parent_prefix"] else task_id
            is_new_h2 = top_l2 not in seen_l2
            seen_l2.add(top_l2)

            leaf_titles = [f"{ln} {nm}" for ln, nm, _ in task["leaves"]]
            unit_rec: dict[str, Any] = {
                "index": u_idx,
                "id": unit_id,
                "task_id": task_id,
                "ch_num": ch_num,
                "ch_idx": ch_idx,
                "act_num": act["act_num"],
                "act_roman": act["act_roman"],
                "slice_mode": task["slice_mode"],
                "leaf_depth": task["leaf_depth"],
                "parent_prefix": task["parent_prefix"],
                "parent_title": task["parent_title"],
                "parent_trail": task["parent_trail"],
                "leaves": leaf_titles,
                "is_new_h2": is_new_h2,
                "is_first_in_chapter": u_idx == present[0][0],
                "is_last_in_chapter": u_idx == present[-1][0],
                "is_first_in_act": ch_idx == act["chapters"][0] and u_idx == present[0][0],
                "is_last_in_act": ch_idx == act["chapters"][-1] and u_idx == present[-1][0],
                "words": words,
                "cache_path": str(cache_file),
                "src_path": str(src_path),
                "s1_path": str(STAGE1_DIR / f"{unit_id}.md"),
                "s2_path": str(STAGE2_DIR / f"{unit_id}.md"),
                "s3_path": str(STAGE3_DIR / f"{unit_id}.md"),
                "prev_unit_id": None,
                "next_unit_id": None,
                "prev_section": task["prev_section"],
                "next_section": task["next_section"],
            }
            units.append(unit_rec)
            flat_units.append(unit_rec)

        manifest_chapters.append(
            {
                "ch_idx": ch_idx,
                "ch_num": ch_num,
                "title": ch["title"],
                "slug": slug,
                "act_num": act["act_num"],
                "act_roman": act["act_roman"],
                "act_title": act["act_title"],
                "act_scenario": act["act_scenario"],
                "thematic_context": ch["thematic_context"],
                "do_not_reexplain": ch["do_not_reexplain"],
                "prev_chapter": f"Cap. {prev_ch['num']} — {prev_ch['title']}" if prev_ch else "Início do tratado",
                "next_chapter": f"Cap. {next_ch['num']} — {next_ch['title']}" if next_ch else "Encerramento do tratado",
                "handbook_md_path": str(HANDBOOK_DIR / ch["filename"]),
                "blueprint_path": str(BLUEPRINTS_DIR / f"ch{ch_num}_blueprint.md"),
                "output_teleprompter_path": str(OUT_NARRATION_DIR / f"{slug}-teleprompter.md"),
                "unit_count": len(units),
                "leaf_count": ch["leaf_count"],
                "total_words": ch_total_words,
                "units": units,
            }
        )

    for i, u in enumerate(flat_units):
        if i > 0:
            u["prev_unit_id"] = flat_units[i - 1]["id"]
        if i + 1 < len(flat_units):
            u["next_unit_id"] = flat_units[i + 1]["id"]

    manifest: dict[str, Any] = {
        "title": root_title,
        "global_spine": extractor.GLOBAL_SPINE,
        "ssot_map": extractor.SSOT_MAP,
        "acts": list(ACTS.values()),
        "paths": {
            "pipeline_dir": str(PIPELINE_DIR),
            "cache_dir": str(CACHE_DIR),
            "ssot_dir": str(SSOT_DIR),
            "out_narration_dir": str(OUT_NARRATION_DIR),
            "skills_dir": str(SKILLS_DIR),
        },
        "total_chapters": len(manifest_chapters),
        "total_units": len(flat_units),
        "total_words": sum(c["total_words"] for c in manifest_chapters),
        "chapters": manifest_chapters,
    }

    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[MANIFEST] Saved {MANIFEST_PATH} | Chapters={manifest['total_chapters']} | "
        f"Units={manifest['total_units']} | Words={manifest['total_words']:,}"
    )
    return manifest


def slice_blueprint(ch_num: str) -> int:
    """Split `blueprints/ch{NN}_blueprint.md` into `bp_slices/ch{NN}_bp_shared.md` + per-unit `*_bp.md`."""
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    ch = next((c for c in manifest["chapters"] if c["ch_num"] == ch_num.zfill(2)), None)
    if not ch:
        raise ValueError(f"Chapter {ch_num} not found in manifest")

    bp_path = Path(ch["blueprint_path"])
    if not bp_path.exists():
        raise FileNotFoundError(f"Blueprint not found: {bp_path}")

    text = bp_path.read_text(encoding="utf-8")
    unit_ids = [u["id"] for u in ch["units"]]
    BP_SLICES_DIR.mkdir(parents=True, exist_ok=True)

    # Match `### UNIT: ch01_u01_1_1_1__b1` or `### ch01_u01_1_1_1__b1`
    pattern = re.compile(
        r"^#{2,4}\s+(?:UNIT:\s*)?(" + "|".join(re.escape(uid) for uid in unit_ids) + r")\b.*$",
        flags=re.MULTILINE,
    )
    matches = list(pattern.finditer(text))
    if not matches:
        # Fallback: copy entire blueprint as shared and per-unit
        shared_path = BP_SLICES_DIR / f"ch{ch['ch_num']}_bp_shared.md"
        shared_path.write_text(text, encoding="utf-8")
        for uid in unit_ids:
            (BP_SLICES_DIR / f"{uid}_bp.md").write_text(
                f"*(Bloco específico não isolado automaticamente; consulte `{shared_path}` para `{uid}`.)*\n",
                encoding="utf-8",
            )
        print(f"[SLICE-WARN] No `### UNIT:` markers found in {bp_path.name}; wrote shared fallback.")
        return 0

    shared_text = text[: matches[0].start()].strip() + "\n"
    shared_path = BP_SLICES_DIR / f"ch{ch['ch_num']}_bp_shared.md"
    shared_path.write_text(shared_text, encoding="utf-8")

    found_ids: set[str] = set()
    for i, m in enumerate(matches):
        uid = m.group(1)
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        block = text[start:end].strip() + "\n"
        (BP_SLICES_DIR / f"{uid}_bp.md").write_text(block, encoding="utf-8")
        found_ids.add(uid)

    missing = [uid for uid in unit_ids if uid not in found_ids]
    for uid in missing:
        (BP_SLICES_DIR / f"{uid}_bp.md").write_text(
            f"*(Bloco de `{uid}` ausente no blueprint; use `{shared_path}` e o contexto do capítulo.)*\n",
            encoding="utf-8",
        )
    print(
        f"[SLICE] Ch{ch['ch_num']}: shared={len(shared_text)}ch | sliced={len(found_ids)}/{len(unit_ids)} units"
        + (f" | missing={missing}" if missing else "")
    )
    return len(found_ids)


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare Refraction .cache narration manifest & blueprint slices.")
    parser.add_argument("--refresh-ssot", action="store_true", help="Pull fresh SSOT guides live from Google Docs.")
    parser.add_argument(
        "--refresh-ssot-only",
        action="store_true",
        help="Refresh the 4 SSOT guides live from Google Docs (via SKILL.md Doc IDs) without rewriting manifest/src.",
    )
    parser.add_argument(
        "--force-refresh-ssot",
        action="store_true",
        help="Force live SSOT pull even if cached files are < 6 hours old.",
    )
    parser.add_argument(
        "--slice-blueprint",
        type=str,
        default="",
        help="Slice an existing blueprint ('01' or 'all') into bp_slices/ and exit.",
    )
    parser.add_argument("--allow-partial", action="store_true", help="Skip tasks whose .cache JSON is not extracted yet.")
    args = parser.parse_args()

    if args.refresh_ssot_only or args.force_refresh_ssot:
        sync_ssot(refresh=True, force=True)
        return

    if args.slice_blueprint:
        if args.slice_blueprint.lower() == "all":
            manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            for ch in manifest["chapters"]:
                if Path(ch["blueprint_path"]).exists():
                    slice_blueprint(ch["ch_num"])
        else:
            slice_blueprint(args.slice_blueprint)
        return

    build_manifest(refresh_ssot=args.refresh_ssot, allow_partial=args.allow_partial)


if __name__ == "__main__":
    main()
