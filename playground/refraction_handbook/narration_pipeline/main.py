#!/usr/bin/env python3
"""Standalone CLI runner (terminal / F5) executing all 4 narration pipelines per `.cache/*.json` file.

Processes each NotebookLM `.cache/*.json` unit end-to-end in canonical order (1..N),
preserving the constant 5-Act `GLOBAL_SPINE` and per-Act / per-Chapter thematic scenarios:
  0. Prep (`prepare_manifest.py` -> `manifest.json`, `src/*.md`, live Google Docs `ssot/`)
  1. Pipeline 1 (`bp`): Unit Micro-Blueprint reading ONLY that `.cache` JSON (~2.5k words)
  2. Pipeline 2 (`s1`): `cresmo-gap-filler` + `cresmo-expander` + `cresmo-style-guide`
  3. Pipeline 3 (`s2`): `elementar-telling` + `veritassium-telling` (Dupla Hélice)
  4. Pipeline 4 (`s3`): `teleprompter-telling` (Modo 0 Neutro, slides `##`/`###`, TTS-safe)
  5. Post (`audit`): exports `refraction_v1_narration/units/{unit_id}-teleprompter.md` + audit JSON

Usage:
    python3 main.py --dry-run
    python3 main.py --limit 1                                  # smoke test 1st .cache JSON
    python3 main.py --cache-files 1_1_1__b1.json               # run specific .cache JSON(s)
    python3 main.py --chapters 01 --concurrency 2              # all .cache JSONs of Cap. 01
    python3 main.py --concurrency 2                            # all .cache JSONs (resumable)
"""

from __future__ import annotations

import argparse
import asyncio
import glob
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

JsonDict = dict[str, Any]

PIPELINE_DIR = Path(__file__).resolve().parent
REFRACTION_DIR = PIPELINE_DIR.parent
PES_ROOT = REFRACTION_DIR.parent.parent
MANIFEST_PATH = PIPELINE_DIR / "manifest.json"
PREPARE_SCRIPT = PIPELINE_DIR / "prepare_manifest.py"
ASSEMBLE_SCRIPT = PIPELINE_DIR / "assemble_and_audit.py"
QUOTA_CACHE_SCRIPT = PIPELINE_DIR / "quota_and_cache.py"
SSOT_DIR = PIPELINE_DIR / "ssot"
BLUEPRINTS_DIR = PIPELINE_DIR / "blueprints"
STAGE_CACHE_DIR = PIPELINE_DIR / ".cache"
LOGS_DIR = PIPELINE_DIR / "logs"
OUT_UNITS_DIR = REFRACTION_DIR / "refraction_v1_narration" / "units"
SKILLS_DIR = PES_ROOT / ".agents" / "skills"
BRAIN_ROOT = Path.home() / ".gemini" / "antigravity" / "brain"


def _resolve_agy_bin() -> str:
    for candidate in (
        shutil.which("agy"),
        os.path.expanduser("~/.local/bin/agy"),
        os.path.expanduser("~/.gemini/bin/agy"),
    ):
        if candidate and Path(candidate).exists():
            return candidate
    return os.path.expanduser("~/.local/bin/agy")


AGY_BIN = _resolve_agy_bin()
DEFAULT_MODEL = "gemini-helium-medium"
DEFAULT_STAGE_MODELS: dict[str, str] = {
    "bp": "gemini-4-neon-medium",
    "s1": "gemini-4-neon-high",
    "s2": "gemini-4-neon-high",
    "s3": "gemini-4-neon-medium",
    "fix": "gemini-helium-medium",
}
DEFAULT_STAGES = ("bp", "s1", "s2", "s3", "audit")
_ACTIVE_PROCS: set[asyncio.subprocess.Process] = set()

ROMAN_SKIP = {
    "EUA", "III", "IV", "VI", "VII", "VIII", "IX", "XII", "XIII", "XIV", "XV", "XVI", "XIX", "XX", "XXI", "XXII"
}
HARD_TTS_RE = re.compile(r"[*_`~>\[\]|—–/&\\=≥≤<Δ°±×µμ$%+ºª²³;•●▪◦]")
ABBREV_RE = re.compile(r"\b(EUA|nº|art\.|Dr\.|Dra\.|Sr\.|Sra\.|etc\.|vs\.|séc\.|St\.|aprox\.|p\.\s*ex\.)")
UNIT_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(mm|cm|km|kg|mg|mcg|mL|ml|dB|Hz|nm|ms|µm|μm|wpm|g|m|D|L)\b")
RATIO_RE = re.compile(r"\b\d+:\d+\b")
ISO_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b")
LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
CLICHE_RE = re.compile(
    r"\b(em suma|em conclusão|vale ressaltar|é fundamental destacar|cabe salientar|diante do exposto|"
    r"no cenário atual|em última análise|mergulhar fundo|catalis\w*|holístic\w*|paradigm\w*|sinergi\w*|"
    r"desvel\w*|intrínsec\w*|robust\w*|crucial|cruciais)\b",
    re.I,
)
ANTITHESIS_RE = re.compile(
    r"\b(não é apenas|não é só|não se trata de|não se trata apenas|"
    r"deixa de ser .{1,40} e vira|deixou de ser .{1,40} e virou)\b",
    re.I,
)
BANNED_LEX_RE = re.compile(
    r"\b(forj\w*|mold\w*|abrig\w*|fardo\w*|trav\w*|tec(?:e|eu|er|em|endo|eram|iam|ia|eria|esse)\w*|"
    r"orquestr\w*|tapeçari\w*|arquitetur\w*|fatur\w*|fissur\w*|autópsi\w*)\b",
    re.I,
)


def _load_sibling_module(script_path: Path, name: str) -> Any:
    """Load sibling helper module in-process (avoids child debugpy attach under F5)."""
    spec = importlib.util.spec_from_file_location(name, script_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load {script_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@dataclass(frozen=True)
class RunConfig:
    chapters: str
    cache_filter: frozenset[str]
    start_at: int
    limit: int | None
    stages: frozenset[str]
    concurrency: int
    model: str
    model_bp: str
    model_s1: str
    model_s2: str
    model_s3: str
    model_fix: str
    timeout: str
    heartbeat_sec: int
    refresh_ssot: bool
    force_refresh_ssot: bool
    force: bool
    dry_run: bool
    quota_policy: str
    fallback_models: tuple[str, ...] | None
    max_retries: int
    backoff_base_sec: float
    backoff_max_sec: float
    quota_min_pct: float
    cache_mode: str


@dataclass(frozen=True)
class AgyResult:
    ok: bool
    conversation_id: str | None
    response: str
    duration_seconds: float
    total_tokens: int
    error: str = ""
    model_used: str = ""


def log(msg: str) -> None:
    ts = time.strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def parse_chapter_set(spec: str) -> set[int] | None:
    if not spec or spec.lower() == "all":
        return None
    wanted: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-", 1)
            for n in range(int(lo), int(hi) + 1):
                wanted.add(n)
        else:
            wanted.add(int(part))
    return wanted


def matches_cache_filter(u: JsonDict, filt: frozenset[str]) -> bool:
    if not filt:
        return True
    cache_name = Path(str(u["cache_path"])).name
    cache_stem = Path(str(u["cache_path"])).stem
    return u["id"] in filt or u["task_id"] in filt or cache_name in filt or cache_stem in filt


def unit_bp_path(u: JsonDict) -> Path:
    return BLUEPRINTS_DIR / f"{u['id']}_bp.md"


def spine_and_scenario_block(global_spine: str, ssot_map: str, ch: JsonDict, act: JsonDict, u: JsonDict) -> str:
    return (
        f"- **Espinha Dorsal Constante (5 Atos / 16 Capítulos)**: {global_spine}\n"
        f"- **Propriedade Canônica (SSOT territorial)**: {ssot_map}\n"
        f"- **Ato {act['act_roman']} — {act['act_title']}**: {act['act_scenario']}\n"
        f"- **Passagem do Ato {act['act_roman']}**: entrada=\"{act['act_handoff_in']}\" | saída=\"{act['act_handoff_out']}\"\n"
        f"- **Cenário do Cap. {ch['ch_num']} ({ch['title']})**: {ch['thematic_context']}\n"
        f"- **Anti-Repetição de Cenário**: ancore analogias, cenas e exemplos clínicos EXCLUSIVAMENTE no cenário do Ato {act['act_roman']} / Cap. {ch['ch_num']} (PROIBIDO reciclar o mesmo exemplo genérico de outros capítulos).\n"
        f"- **Fronteira Territorial (NÃO reexplicar do zero)**: {ch['do_not_reexplain']} — use apenas remissão breve na fala.\n"
        f"- **Posição na sequência de arquivos `.cache`**: arquivo=`{Path(str(u['cache_path'])).name}` | anterior=`{u['prev_section']}` | atual=`{u['parent_trail']}` ({'; '.join(u['leaves'])}) | seguinte=`{u['next_section']}`."
    )


def extract_checklist(src_path: str) -> tuple[list[str], list[str]]:
    txt = Path(src_path).read_text(encoding="utf-8")
    body = "\n".join(ln for ln in txt.splitlines() if not ln.startswith("#"))
    nums = sorted(set(re.findall(r"\b\d{1,3}(?:\.\d{3})+(?:,\d+)?\b|\b\d+,\d+\b|\b\d{2,4}\b", body)))
    nums = [n for n in nums if n not in ("00", "01", "02", "03", "04", "05")]
    acrs = sorted(set(re.findall(r"\b[A-Z]{3,}\d*\b", body)) - ROMAN_SKIP)
    return nums, acrs


def check_coverage(out_txt: str, nums: list[str], acrs: list[str]) -> tuple[list[str], list[str]]:
    norm = out_txt.lower().replace(".", "").replace(",", "")
    miss_n = [n for n in nums if n.replace(".", "").replace(",", "") not in norm and n not in out_txt]
    miss_a = [a for a in acrs if a not in out_txt]
    return miss_n, miss_a


def check_tts_hygiene(out_txt: str) -> list[str]:
    errs: list[str] = []
    for i, ln in enumerate(out_txt.splitlines(), 1):
        if ln.startswith("#"):
            if re.match(r"^#\s+", ln):
                errs.append(f"L{i}: H1 proibido: {ln[:50]}")
            title = re.sub(r"^#+\s+", "", ln).strip()
            if title.endswith(".") or title.endswith(":"):
                errs.append(f"L{i}: pontuação final no heading: {ln}")
            if re.match(r"^\d", title):
                errs.append(f"L{i}: número no heading: {ln}")
            if HARD_TTS_RE.search(title):
                errs.append(f"L{i}: símbolo proibido no heading: {ln}")
            continue
        if not ln.strip():
            continue
        if LIST_RE.match(ln) or re.match(r"^-{3,}$", ln.strip()):
            errs.append(f"L{i}: lista/regra: {ln[:50]}")
        for m in HARD_TTS_RE.finditer(ln):
            errs.append(f"L{i}: char {repr(m.group(0))} em '{ln[max(0, m.start() - 10):m.end() + 10]}'")
        for m in ABBREV_RE.finditer(ln):
            errs.append(f"L{i}: abrev '{m.group(0)}'")
        for m in UNIT_RE.finditer(ln):
            errs.append(f"L{i}: unidade '{m.group(0)}'")
        for m in RATIO_RE.finditer(ln):
            errs.append(f"L{i}: razão '{m.group(0)}'")
        if ISO_DATE_RE.search(ln):
            errs.append(f"L{i}: data ISO")
        if re.search(r"extra info|informação extra", ln, re.I):
            errs.append(f"L{i}: vazamento Extra Info")
        for m in CLICHE_RE.finditer(ln):
            errs.append(f"L{i}: clichê '{m.group(0)}'")
        for m in ANTITHESIS_RE.finditer(ln):
            errs.append(f"L{i}: antítese '{m.group(0)}'")
        for m in BANNED_LEX_RE.finditer(ln):
            errs.append(f"L{i}: léxico banido '{m.group(0)}'")
    return errs


def recover_file(expected_path: str, conv_id: str | None, stem: str, before_mtime: float = 0.0) -> str | None:
    os.makedirs(os.path.dirname(expected_path), exist_ok=True)
    if os.path.exists(expected_path) and os.path.getsize(expected_path) > 800 and os.path.getmtime(expected_path) > before_mtime:
        return expected_path
    candidates: list[str] = []
    if conv_id:
        cdir = str(BRAIN_ROOT / conv_id)
        for p in glob.glob(os.path.join(cdir, "**", f"*{stem}*.md"), recursive=True):
            if ".system_generated" not in p and os.path.getsize(p) > 800:
                candidates.append(p)
        if not candidates:
            for p in glob.glob(os.path.join(cdir, "**", "*.md"), recursive=True):
                if ".system_generated" not in p and os.path.getsize(p) > 2000:
                    candidates.append(p)
    if candidates:
        best = max(set(candidates), key=lambda p: (os.path.getmtime(p), os.path.getsize(p)))
        if os.path.abspath(best) != os.path.abspath(expected_path):
            shutil.copy2(best, expected_path)
            log(f"[RECOVER] Copied {best} -> {expected_path} ({os.path.getsize(best):,} B)")
        return expected_path
    if os.path.exists(expected_path) and os.path.getsize(expected_path) > 800:
        return expected_path
    return None


async def _exec_agy_once(
    prompt: str,
    cfg: RunConfig,
    *,
    conversation_id: str | None = None,
    label: str = "task",
    model: str,
) -> AgyResult:
    """Invoke a single headless autonomous turn via `agy --print=... --output-format json`."""
    if not Path(AGY_BIN).exists():
        return AgyResult(False, conversation_id, "", 0.0, 0, f"agy binary not found at {AGY_BIN}", model_used=model)

    effective_prompt = prompt
    if len(prompt.encode("utf-8")) > 90_000:
        prompt_dir = LOGS_DIR / "prompts"
        prompt_dir.mkdir(parents=True, exist_ok=True)
        safe_lbl = re.sub(r"[^a-zA-Z0-9_.-]+", "_", label)
        pfile = prompt_dir / f"{safe_lbl}.md"
        pfile.write_text(prompt, encoding="utf-8")
        effective_prompt = f"Leia integralmente e execute todas as instruções do arquivo `{pfile}`."

    cmd = [
        AGY_BIN,
        "--output-format",
        "json",
        "--mode",
        "auto",
        "--dangerously-skip-permissions",
        "--disable-slash-commands",
        "--model",
        model,
        "--print-timeout",
        cfg.timeout,
        "--add-dir",
        str(REFRACTION_DIR),
    ]
    if conversation_id:
        cmd.extend(["--conversation", conversation_id])
    cmd.append(f"--print={effective_prompt}")

    child_env = os.environ.copy()
    child_env["PYTHONIOENCODING"] = "utf-8"

    t0 = time.monotonic()
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=str(PES_ROOT),
        env=child_env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _ACTIVE_PROCS.add(proc)

    async def _heartbeat() -> None:
        if cfg.heartbeat_sec <= 0:
            return
        while True:
            await asyncio.sleep(cfg.heartbeat_sec)
            log(f"[ALIVE] {label} [{model}] ({int(time.monotonic() - t0)}s em execução...)")

    hb_task = asyncio.create_task(_heartbeat())
    try:
        stdout_b, stderr_b = await proc.communicate()
    except asyncio.CancelledError:
        if proc.returncode is None:
            proc.terminate()
            try:
                await asyncio.wait_for(proc.wait(), timeout=5.0)
            except TimeoutError:
                proc.kill()
        raise
    finally:
        hb_task.cancel()
        _ACTIVE_PROCS.discard(proc)

    elapsed = time.monotonic() - t0
    stdout = stdout_b.decode("utf-8", errors="replace").strip()
    stderr = stderr_b.decode("utf-8", errors="replace").strip()

    if proc.returncode != 0:
        return AgyResult(
            ok=False,
            conversation_id=conversation_id,
            response=stdout[:500],
            duration_seconds=elapsed,
            total_tokens=0,
            error=(stderr or stdout)[:400] or f"agy exited {proc.returncode}",
            model_used=model,
        )

    parsed: JsonDict | None = None
    for line in reversed(stdout.splitlines()):
        line_s = line.strip()
        if line_s.startswith("{") and line_s.endswith("}"):
            try:
                parsed = json.loads(line_s)
                break
            except ValueError:
                continue
    if parsed is None:
        try:
            parsed = json.loads(stdout)
        except ValueError:
            parsed = None

    if not isinstance(parsed, dict):
        return AgyResult(True, conversation_id, stdout, elapsed, 0, model_used=model)

    conv_id = str(parsed.get("conversation_id") or conversation_id or "") or None
    status = str(parsed.get("status", "SUCCESS")).upper()
    usage = parsed.get("usage")
    tokens = int(usage.get("total_tokens", 0)) if isinstance(usage, dict) else 0
    dur = float(parsed.get("duration_seconds") or elapsed)
    resp = str(parsed.get("response") or "")
    ok = status in ("SUCCESS", "OK", "")
    err = "" if ok else f"agy status={status}: {resp[:300]}"
    return AgyResult(
        ok=ok,
        conversation_id=conv_id,
        response=resp,
        duration_seconds=dur,
        total_tokens=tokens,
        error=err,
        model_used=model,
    )


async def run_agy_turn(
    prompt: str,
    cfg: RunConfig,
    qm: Any,
    qc_mod: Any,
    *,
    conversation_id: str | None = None,
    label: str = "task",
    model: str | None = None,
) -> AgyResult:
    """Resilient `agy` turn with model fallback, wait-until-reset, and exponential backoff."""
    primary = model or cfg.model
    candidates: list[str] = qm.candidate_models(primary)
    policy = cfg.quota_policy
    allow_wait = policy in ("fallback-then-wait", "wait-only")
    allow_fallback = policy in ("fallback-then-wait", "fallback-then-backoff")

    tried_models_on_transient: set[str] = set()
    transient_attempt = 0
    quota_backoff_attempt = 0
    last_res = AgyResult(False, conversation_id, "", 0.0, 0, "no attempts executed", model_used=primary)

    while True:
        await qm.wait_global_cooldown()

        chosen = qm.pick_available_model(candidates)
        if chosen is None:
            if allow_wait:
                chosen = await qm.wait_for_earliest_reset(candidates, label)
                tried_models_on_transient.clear()
                transient_attempt = 0
            elif quota_backoff_attempt < cfg.max_retries:
                backoff = qm.compute_backoff(quota_backoff_attempt, last_res.error)
                quota_backoff_attempt += 1
                log(
                    f"[QUOTA-BACKOFF] {label}: all buckets exhausted; attempt {quota_backoff_attempt}/{cfg.max_retries} "
                    f"sleeping {backoff:.0f}s..."
                )
                await qm.trigger_global_cooldown(backoff, f"{label} quota backoff")
                await asyncio.sleep(backoff)
                chosen = candidates[min(quota_backoff_attempt - 1, len(candidates) - 1)]
            else:
                return AgyResult(
                    False,
                    conversation_id,
                    last_res.response,
                    last_res.duration_seconds,
                    last_res.total_tokens,
                    f"All quota buckets exhausted after {quota_backoff_attempt} backoff retries: {last_res.error}",
                    model_used=last_res.model_used or primary,
                )

        if chosen != primary:
            log(f"[MODEL] {label}: using fallback '{chosen}' (primary='{primary}')")

        res = await _exec_agy_once(prompt, cfg, conversation_id=conversation_id, label=label, model=chosen)
        if res.ok:
            return res

        last_res = res
        err_kind = qc_mod.classify_agy_error(res.error)

        if err_kind == "quota":
            await qm.mark_bucket_exhausted(chosen, res.error)
            if allow_fallback:
                nxt = qm.pick_available_model(candidates)
                if nxt is not None and nxt != chosen:
                    log(f"[FALLBACK] {label}: quota hit on '{chosen}' -> switching to '{nxt}'")
                    continue
            if allow_wait:
                continue
            if quota_backoff_attempt < cfg.max_retries:
                backoff = qm.compute_backoff(quota_backoff_attempt, res.error)
                quota_backoff_attempt += 1
                log(f"[QUOTA-BACKOFF] {label}: retry {quota_backoff_attempt}/{cfg.max_retries} in {backoff:.0f}s ({res.error[:120]})")
                await qm.trigger_global_cooldown(backoff, f"{label} quota")
                await asyncio.sleep(backoff)
                continue
            return res

        if err_kind == "transient":
            if transient_attempt < cfg.max_retries:
                backoff = qm.compute_backoff(transient_attempt, res.error)
                transient_attempt += 1
                log(
                    f"[RETRY] {label} [{chosen}]: transient error (attempt {transient_attempt}/{cfg.max_retries}), "
                    f"backoff {backoff:.0f}s: {res.error[:140]}"
                )
                await qm.trigger_global_cooldown(min(backoff, 30.0), f"{label} transient")
                await asyncio.sleep(backoff)
                continue
            tried_models_on_transient.add(chosen)
            if allow_fallback:
                remaining = [m for m in candidates if m not in tried_models_on_transient]
                nxt = qm.pick_available_model(remaining)
                if nxt is not None:
                    log(f"[FALLBACK] {label}: '{chosen}' failed {cfg.max_retries} transient retries -> switching to '{nxt}'")
                    transient_attempt = 0
                    continue
            return res

        # Fatal (non-quota, non-transient) error
        return res


# =============================================================================
# PIPELINE 1: UNIT MICRO-BLUEPRINT (1 `.cache` JSON)
# =============================================================================
async def run_unit_blueprint(
    global_spine: str,
    ssot_map: str,
    ch: JsonDict,
    act: JsonDict,
    u: JsonDict,
    cfg: RunConfig,
    qm: Any,
    qc_mod: Any,
    cache: Any,
) -> JsonDict:
    out_path = str(unit_bp_path(u))
    in_hash = qc_mod.compute_input_hash("bp", [u["src_path"]])
    hit = cache.check_hit(u["id"], "bp", input_hash=in_hash, output_path=out_path, min_bytes=1500, force=cfg.force)
    if hit is not None:
        log(f"[CACHE] P1 BP  {u['id']} ({hit.get('output_bytes', 0):,} B, 0 tok)")
        return {"status": "cached", "bytes": hit.get("output_bytes", 0), "tokens": 0, "model_used": hit.get("model_used", "")}

    pos_hint: list[str] = []
    if u["is_first_in_chapter"]:
        pos_hint.append(
            f"- **ABERTURA DO CAPÍTULO**: inclua Cold Open (4–5 parágrafos recebendo `{ch['prev_chapter']}` no cenário do Cap. {ch['ch_num']} / Ato {act['act_roman']})."
        )
    if u["is_last_in_chapter"]:
        pos_hint.append(
            f"- **FECHO DO CAPÍTULO**: inclua Coda Final reconectando ao tema central e abrindo ponte para `{ch['next_chapter']}` (ZERO 'Em conclusão' / CTA)."
        )
    pos_block = "\n".join(pos_hint) if pos_hint else "- **UNIDADE INTERMEDIÁRIA**: defina Gancho de Entrada vindo da unidade anterior e Costura Deslizante puxando a seguinte."

    prompt = f"""Você é o Arquiteto Narrativo e Médico Editor-Chefe de um tratado enciclopédico em áudio/teleprompter de Refração e Óptica Ocular (PT-BR).

### Espinha Dorsal Constante e Cenário Obrigatório:
{spine_and_scenario_block(global_spine, ssot_map, ch, act, u)}

### Arquivos que você DEVE ler antes de escrever:
1. Conteúdo extraído deste JSON do `.cache`: `{u['src_path']}` ({u['words']} palavras; origem `{u['cache_path']}`)
2. `{SSOT_DIR / 'universal_antipattern.md'}`

### Missão (Pipeline 1/4 — Micro-Blueprint da Unidade `{u['id']}`)
Crie o blueprint narrativo enxuto e cirúrgico APENAS para este arquivo do `.cache` e salve em `{out_path}` com `write_file(Overwrite=True)`.
Use `search_web` de forma cirúrgica (1 a 3 buscas no máximo) só se precisar confirmar datas, pioneiros ou ensaios clínicos citados nesta unidade. NUNCA invente datas ou números.

### Posição no Capítulo / Ato:
{pos_block}

### Seções obrigatórias de `{out_path}` (Markdown interno para guiar S1, S2 e S3):
1. **Ancoragem de Cenário & Fronteira**: cena concreta desta unidade dentro do cenário do Ato {act['act_roman']} / Cap. {ch['ch_num']} (sem reciclar exemplos genéricos) + erratas se houver.
2. **Tese Implícita e Dupla Hélice (`veritassium-telling`)**: Fita A (dilemas clínicos/históricos verificados) + Fita B (primeiros princípios + 2–3 analogias estruturantes concretas; Zero LaTeX/Mermaid).
3. **Lente Elementar & Escala Humana**: contrastes entre escolas (Escola Brasileira / Souza-Dias × EUA × Europa), conversões de escala humana e steelman técnico.
4. **Dossiê NER & Lacunas Epistêmicas (`cresmo-gap-filler`)**: figuras/ensaios verificados e engrenagens intermediárias que S1 precisa preencher.
5. **Mapa de Slides e Costuras (`teleprompter-telling`)**:
   - Título `##` principal (se `is_new_h2={u['is_new_h2']}`, 3–6 palavras, sem número, sem ponto, sem símbolos).
   - 5 a 8 títulos `###` de slide (3–6 palavras, sem número/ponto/símbolo; ~1 a cada 350–500 palavras finais).
   - **Gancho de Entrada** (recebendo `{u['prev_section']}`), **Gancho de Saída / Costura Deslizante** (puxando `{u['next_section']}`) e **Âncoras de Memória Acústica** (*planta e colhe*).

Após salvar `{out_path}`, responda em 1 linha confirmando o caminho e tamanho."""

    before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
    log(f"[START] P1 BP  {u['id']} ({Path(str(u['cache_path'])).name}, {u['words']:,}w)")
    res = await run_agy_turn(prompt, cfg, qm, qc_mod, label=f"P1_BP_{u['id']}", model=cfg.model_bp)
    if not res.ok:
        log(f"[ERR]   P1 BP  {u['id']}: {res.error}")
        return {"status": "failed", "error": res.error, "tokens": res.total_tokens, "model_used": res.model_used}
    found = recover_file(out_path, res.conversation_id, f"{u['id']}_bp", before_mt)
    sz = os.path.getsize(found) if found else 0
    if sz < 1200:
        log(f"[ERR]   P1 BP  {u['id']}: blueprint too small ({sz} B)")
        return {"status": "failed", "error": f"Blueprint too small ({sz} B)", "tokens": res.total_tokens, "model_used": res.model_used}
    bp_words = len(Path(found).read_text(encoding="utf-8").split()) if found else 0
    cache.write_entry(
        u["id"],
        "bp",
        input_hash=in_hash,
        output_path=out_path,
        model_used=res.model_used,
        conversation_id=res.conversation_id,
        tokens=res.total_tokens,
        words=bp_words,
        quality_ok=True,
    )
    log(f"[DONE]  P1 BP  {u['id']}: {sz:,} B [{res.model_used}] ({res.duration_seconds:.0f}s, {res.total_tokens:,} tok)")
    return {"status": "ok", "bytes": sz, "tokens": res.total_tokens, "model_used": res.model_used}


# =============================================================================
# PIPELINE 2: CRESMO EXPANSION (S1)
# =============================================================================
async def run_s1(
    global_spine: str,
    ssot_map: str,
    ch: JsonDict,
    act: JsonDict,
    u: JsonDict,
    cfg: RunConfig,
    qm: Any,
    qc_mod: Any,
    cache: Any,
) -> JsonDict:
    out_path = str(u["s1_path"])
    src_w = int(u["words"])
    min_words = max(1600, int(src_w * 1.05))
    bp_path = unit_bp_path(u)
    in_files: list[Any] = [u["src_path"]] + ([bp_path] if bp_path.exists() else [])
    in_hash = qc_mod.compute_input_hash("s1", in_files)
    hit = cache.check_hit(u["id"], "s1", input_hash=in_hash, output_path=out_path, min_words=min_words, force=cfg.force)
    if hit is not None:
        log(f"[CACHE] P2 S1  {u['id']} ({hit.get('words', 0):,}w, 0 tok)")
        return {"status": "cached", "words": hit.get("words", 0), "tokens": 0, "model_used": hit.get("model_used", "")}

    bp_line = f"2. Micro-blueprint desta unidade: `{bp_path}`\n" if bp_path.exists() else ""
    nums, acrs = extract_checklist(str(u["src_path"]))
    target_lo = int(src_w * 1.20)
    target_hi = int(src_w * 1.55)

    prompt = f"""Você é o agente `cresmo-gap-filler` + `cresmo-expander` atuando em um tratado enciclopédico de Refração e Óptica Ocular (PT-BR).

### Espinha Dorsal Constante e Cenário Obrigatório:
{spine_and_scenario_block(global_spine, ssot_map, ch, act, u)}

### Arquivos que você DEVE ler antes de escrever:
1. Unidade base do `.cache`: `{u['src_path']}` ({src_w} palavras; JSON original `{u['cache_path']}`)
{bp_line}3. `{SKILLS_DIR / 'cresmo-gap-filler' / 'SKILL.md'}`
4. `{SKILLS_DIR / 'cresmo-expander' / 'SKILL.md'}`
5. `{SKILLS_DIR / 'cresmo-style-guide' / 'SKILL.md'}`
6. `{SSOT_DIR / 'universal_antipattern.md'}`

### Missão (Pipeline 2/4 — Expansão Epistêmica e Factual Completa)
Expanda e adense `{u['id']}` (`{u['parent_trail']}`) e salve em `{out_path}` (`write_file(Overwrite=True)`; se >3.200 palavras, escreva parte 1 com `Overwrite=True` e parte 2 com `Append=True`).

### Regras Inegociáveis:
1. **ZERO OMISSÕES + ERRATAS**: preserve 100% de cada fato, número, ângulo, dioptria, milímetro, dose, fármaco, gene, ensaio e divergência entre escolas de `{u['src_path']}`.
   - Números-chave: `{', '.join(nums[:60])}`
   - Siglas/genes/ensaios: `{', '.join(acrs[:50])}`
2. **5 Eixos (`cresmo-gap-filler` + `cresmo-expander`)**: decomposição mecânica/cognitiva (A->B->C), lastro causal/primeiros princípios/datas (`YYYY`), genealogia e incentivos, epistemologia/ACH e micro-enriquecimento NER. Máximo 0–1 busca `search_web` só se faltar dado crítico.
3. **Formatação Estrita (`cresmo-style-guide` + `universal-antipattern`)**: Linha 1 = `##`/`###`; prosa contínua; ZERO tabelas, listas, LaTeX, blockquotes, `—`, `–`, antíteses binárias robóticas, frases paralelas e léxico/clichês banidos. Ao final, inclua `### Extra Info` (itens numerados em parágrafo contínuo) para a Fase 4 costurar inline.
4. **Extensão-alvo**: **{target_lo}–{target_hi} palavras** (mínimo rigoroso: {min_words} palavras).

Após salvar `{out_path}`, responda em 1 linha confirmando caminho e contagem de palavras."""

    before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
    log(f"[START] P2 S1  {u['id']} ({src_w:,}w -> {target_lo:,}-{target_hi:,}w)")
    res = await run_agy_turn(prompt, cfg, qm, qc_mod, label=f"P2_S1_{u['id']}", model=cfg.model_s1)
    total_tokens = res.total_tokens
    if not res.ok:
        log(f"[ERR]   P2 S1  {u['id']}: {res.error}")
        return {"status": "failed", "words": 0, "error": res.error, "tokens": total_tokens, "model_used": res.model_used}

    found = recover_file(out_path, res.conversation_id, str(u["id"]), before_mt)
    if not found:
        log(f"[ERR]   P2 S1  {u['id']}: output file missing")
        return {"status": "failed", "words": 0, "error": "Output file missing", "tokens": total_tokens, "model_used": res.model_used}

    txt = Path(found).read_text(encoding="utf-8")
    w = len(txt.split())
    miss_n, miss_a = check_coverage(txt, nums, acrs)
    if w < min_words or len(miss_a) >= 4 or len(miss_n) >= 14:
        log(f"[REPAIR] P2 S1 {u['id']}: {w}w (min {min_words}), miss_n={len(miss_n)}, miss_a={miss_a}")
        fix_p = (
            f"Seu arquivo `{out_path}` ficou com {w} palavras (mínimo {min_words}) e/ou omitiu:\n"
            f"- Siglas: {', '.join(miss_a) if miss_a else 'nenhuma'}\n"
            f"- Números (amostra): {', '.join(miss_n[:20]) if miss_n else 'nenhum'}\n"
            f"Releia `{u['src_path']}`, restaure e expanda diretamente em `{out_path}` até pelo menos {target_lo} palavras sem em-dashes."
        )
        before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
        res2 = await run_agy_turn(fix_p, cfg, qm, qc_mod, conversation_id=res.conversation_id, label=f"P2_S1_{u['id']}_fix", model=cfg.model_fix)
        total_tokens += res2.total_tokens
        recover_file(out_path, res2.conversation_id, str(u["id"]), before_mt)
        txt = Path(out_path).read_text(encoding="utf-8")
        w = len(txt.split())
        miss_n, miss_a = check_coverage(txt, nums, acrs)

    cache.write_entry(
        u["id"],
        "s1",
        input_hash=in_hash,
        output_path=out_path,
        model_used=res.model_used,
        conversation_id=res.conversation_id,
        tokens=total_tokens,
        words=w,
        quality_ok=(w >= min_words),
        metrics={"miss_n": len(miss_n), "miss_a": miss_a},
    )
    log(f"[DONE]  P2 S1  {u['id']}: {w:,}w [{res.model_used}] | miss_n={len(miss_n)} miss_a={len(miss_a)} ({total_tokens:,} tok)")
    return {"status": "ok", "src_words": src_w, "words": w, "miss_n": len(miss_n), "miss_a": miss_a, "tokens": total_tokens, "model_used": res.model_used}


# =============================================================================
# PIPELINE 3: ELEMENTAR + VERITASSIUM (S2)
# =============================================================================
async def run_s2(
    global_spine: str,
    ssot_map: str,
    ch: JsonDict,
    act: JsonDict,
    u: JsonDict,
    cfg: RunConfig,
    qm: Any,
    qc_mod: Any,
    cache: Any,
) -> JsonDict:
    in_path, out_path = str(u["s1_path"]), str(u["s2_path"])
    if not os.path.exists(in_path):
        return {"status": "failed", "error": "Missing S1", "words": 0, "tokens": 0}
    s1_w = len(Path(in_path).read_text(encoding="utf-8").split())
    min_words = max(1600, int(s1_w * 0.88))
    bp_path = unit_bp_path(u)
    in_files: list[Any] = [in_path] + ([bp_path] if bp_path.exists() else [])
    in_hash = qc_mod.compute_input_hash("s2", in_files)
    hit = cache.check_hit(u["id"], "s2", input_hash=in_hash, output_path=out_path, min_words=min_words, force=cfg.force)
    if hit is not None:
        log(f"[CACHE] P3 S2  {u['id']} ({hit.get('words', 0):,}w, 0 tok)")
        return {"status": "cached", "words": hit.get("words", 0), "tokens": 0, "model_used": hit.get("model_used", "")}

    bp_line = f"2. Micro-blueprint desta unidade: `{bp_path}`\n" if bp_path.exists() else ""
    nums, acrs = extract_checklist(str(u["src_path"]))
    target_lo = int(s1_w * 0.95)
    target_hi = int(s1_w * 1.15)
    pos_notes: list[str] = []
    if u["is_first_in_chapter"]:
        act_open = f" (Abertura do Ato {act['act_roman']}: {act['act_handoff_in']})" if u["is_first_in_act"] else ""
        pos_notes.append(
            f"- **PRIMEIRA UNIDADE DO CAPÍTULO**{act_open}: abra com o Cold Open (4–5 parágrafos recebendo `{ch['prev_chapter']}` no cenário do Cap. {ch['ch_num']})."
        )
    else:
        pos_notes.append(f"- **CONTINUAÇÃO**: receba diretamente o Gancho de Entrada vindo de `{u['prev_section']}`.")
    if u["is_last_in_chapter"]:
        act_close = f" (Fecho do Ato {act['act_roman']}: {act['act_handoff_out']})" if u["is_last_in_act"] else ""
        pos_notes.append(
            f"- **ÚLTIMA UNIDADE DO CAPÍTULO**{act_close}: feche com Coda Final reconectando ao Cold Open e preparando `{ch['next_chapter']}` (ZERO 'Em conclusão')."
        )
    else:
        pos_notes.append(f"- **CONTINUA NA PRÓXIMA**: feche com Costura Deslizante puxando `{u['next_section']}`.")

    in_note = " (ATENÇÃO: >46 KB — leia também com ByteOffset=46080!)" if os.path.getsize(in_path) > 45000 else ""

    prompt = f"""Você é o agente `elementar-telling` + `veritassium-telling` reorganizando uma unidade já expandida do tratado enciclopédico de Refração e Óptica Ocular (PT-BR).

### Espinha Dorsal Constante e Cenário Obrigatório:
{spine_and_scenario_block(global_spine, ssot_map, ch, act, u)}

### Arquivos que você DEVE ler antes de escrever:
1. Texto expandido (Pipeline 2): `{in_path}` ({s1_w} palavras){in_note}
{bp_line}3. `{SSOT_DIR / 'elementar_telling.md'}` (linhas 1–475)
4. `{SSOT_DIR / 'veritassium_telling.md'}`
5. `{SSOT_DIR / 'universal_antipattern.md'}`

### Missão (Pipeline 3/4 — Dupla Hélice + Elementar)
Reorganize `{u['id']}` (`{u['parent_trail']}`) e salve em `{out_path}` (`write_file(Overwrite=True)`; se >3.400w, parte 1 `Overwrite=True` + parte 2 `Append=True`).

### Posição no Capítulo e no Ato:
{chr(10).join(pos_notes)}

### Regras Inegociáveis:
1. **ZERO OMISSÕES (over-ride limite de blog)**: preserve 100% dos fatos, números, ângulos, doses, fármacos, genes, ensaios, autores, divergências e `Extra Info` de `{in_path}`. Siglas: `{', '.join(acrs[:50])}`.
2. **Dupla Hélice (`veritassium-telling`)**: entrelace Fita A (dilemas clínicos/históricos no cenário do Cap. {ch['ch_num']}) com Fita B (primeiros princípios) + Escada Analógica 4 degraus; ZERO LaTeX e ZERO Mermaid.
3. **Elementar**: Conversacional Escrito Polido (sem `tá`/`pra`/`né` ainda), conversões para escala humana, parágrafos leves (35–75w) + Hammer Sentences (3–8w), contrastes entre escolas em prosa contínua e Steelman técnico.
4. **Estrutura e Antipadrões**: sem bloco SEO, sem `[colchetes]`, sem canal/CTA; apenas headings `##`/`###` (3–6 palavras, sem número/ponto; 1 a cada 350–500w; comece com `##` se `is_new_h2={u['is_new_h2']}` senão `###`); mantenha acessórios restantes em `### Extra Info` ao final; ZERO `—`, `–`, tabelas, listas, antíteses binárias, frases paralelas, translationese e léxico banido.
5. **Extensão-alvo**: **{target_lo}–{target_hi} palavras** (mínimo rigoroso: {min_words} palavras).

Após salvar `{out_path}`, responda em 1 linha confirmando caminho e contagem de palavras."""

    before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
    log(f"[START] P3 S2  {u['id']} ({s1_w:,}w -> {target_lo:,}-{target_hi:,}w)")
    res = await run_agy_turn(prompt, cfg, qm, qc_mod, label=f"P3_S2_{u['id']}", model=cfg.model_s2)
    total_tokens = res.total_tokens
    if not res.ok:
        log(f"[ERR]   P3 S2  {u['id']}: {res.error}")
        return {"status": "failed", "words": 0, "error": res.error, "tokens": total_tokens, "model_used": res.model_used}

    found = recover_file(out_path, res.conversation_id, str(u["id"]), before_mt)
    if not found:
        log(f"[ERR]   P3 S2  {u['id']}: output file missing")
        return {"status": "failed", "words": 0, "error": "Output file missing", "tokens": total_tokens, "model_used": res.model_used}

    txt = Path(found).read_text(encoding="utf-8")
    w = len(txt.split())
    miss_n, miss_a = check_coverage(txt, nums, acrs)
    if w < min_words or len(miss_a) >= 4:
        log(f"[REPAIR] P3 S2 {u['id']}: {w}w (min {min_words}), miss_a={miss_a}")
        fix_p = (
            f"Seu arquivo `{out_path}` ficou com {w} palavras (mínimo {min_words}) e/ou omitiu siglas: "
            f"{', '.join(miss_a) if miss_a else 'nenhuma'}. Restaure tudo de `{in_path}` diretamente em `{out_path}` até {target_lo}+ palavras."
        )
        before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
        res2 = await run_agy_turn(fix_p, cfg, qm, qc_mod, conversation_id=res.conversation_id, label=f"P3_S2_{u['id']}_fix", model=cfg.model_fix)
        total_tokens += res2.total_tokens
        recover_file(out_path, res2.conversation_id, str(u["id"]), before_mt)
        txt = Path(out_path).read_text(encoding="utf-8")
        w = len(txt.split())
        miss_n, miss_a = check_coverage(txt, nums, acrs)

    cache.write_entry(
        u["id"],
        "s2",
        input_hash=in_hash,
        output_path=out_path,
        model_used=res.model_used,
        conversation_id=res.conversation_id,
        tokens=total_tokens,
        words=w,
        quality_ok=(w >= min_words),
        metrics={"miss_n": len(miss_n), "miss_a": miss_a},
    )
    log(f"[DONE]  P3 S2  {u['id']}: {w:,}w [{res.model_used}] | miss_n={len(miss_n)} miss_a={len(miss_a)} ({total_tokens:,} tok)")
    return {"status": "ok", "s1_words": s1_w, "words": w, "miss_n": len(miss_n), "miss_a": miss_a, "tokens": total_tokens, "model_used": res.model_used}


# =============================================================================
# PIPELINE 4: TELEPROMPTER TELLING (S3)
# =============================================================================
async def run_s3(
    global_spine: str,
    ssot_map: str,
    ch: JsonDict,
    act: JsonDict,
    u: JsonDict,
    cfg: RunConfig,
    qm: Any,
    qc_mod: Any,
    cache: Any,
) -> JsonDict:
    in_path, out_path = str(u["s2_path"]), str(u["s3_path"])
    if not os.path.exists(in_path):
        return {"status": "failed", "error": "Missing S2", "words": 0, "tokens": 0}
    s2_w = len(Path(in_path).read_text(encoding="utf-8").split())
    min_words = max(1600, int(s2_w * 0.95))
    bp_path = unit_bp_path(u)
    in_files: list[Any] = [in_path] + ([bp_path] if bp_path.exists() else [])
    in_hash = qc_mod.compute_input_hash("s3", in_files)
    hit = cache.check_hit(u["id"], "s3", input_hash=in_hash, output_path=out_path, min_words=min_words, force=cfg.force)
    if hit is not None:
        log(f"[CACHE] P4 S3  {u['id']} ({hit.get('words', 0):,}w, 0 tok)")
        return {"status": "cached", "words": hit.get("words", 0), "tokens": 0, "model_used": hit.get("model_used", "")}

    bp_line = f"2. Micro-blueprint desta unidade (slides, âncoras, costuras): `{bp_path}`\n" if bp_path.exists() else ""
    nums, acrs = extract_checklist(str(u["src_path"]))
    target_lo = int(s2_w * 1.05)
    target_hi = int(s2_w * 1.30)
    first_h = "##" if u["is_new_h2"] else "###"

    pos_notes: list[str] = []
    if u["is_first_in_chapter"]:
        pos_notes.append("- **PRIMEIRA UNIDADE**: Linha 1 = `##` de abertura (3–6 palavras, sem número/ponto) + Gancho Oral falado. ZERO saudação de canal.")
    else:
        pos_notes.append(f"- **CONTINUAÇÃO**: Linha 1 = `{first_h}` (3–6 palavras, sem número/ponto) + Placa de Trânsito Oral recebendo `{u['prev_section']}`.")
    if u["is_last_in_chapter"]:
        pos_notes.append(f"- **ÚLTIMA UNIDADE**: Aterrissagem Vocal Final (2–4 frases descendentes preparando `{ch['next_chapter']}`, ZERO CTA).")
    else:
        pos_notes.append(f"- **CONTINUA NA PRÓXIMA**: fecho descendente + tensão/pergunta puxando `{u['next_section']}`.")

    in_note = " (ATENÇÃO: >46 KB — leia também com ByteOffset=46080!)" if os.path.getsize(in_path) > 45000 else ""

    prompt = f"""Você é o engenheiro de oralidade `teleprompter-telling` (100% white-label, Modo 0 Neutro, PT-BR) produzindo o roteiro final pronto para TTS/VoiceStudio e vídeo com slides.

### Espinha Dorsal Constante e Cenário Obrigatório:
{spine_and_scenario_block(global_spine, ssot_map, ch, act, u)}

### Arquivos que você DEVE ler antes de escrever:
1. Texto narrativo (Pipeline 3): `{in_path}` ({s2_w} palavras){in_note}
{bp_line}3. `{SSOT_DIR / 'teleprompter_telling.md'}` (55 KB — leia linhas 1–245 e 246–363!)
4. `{SSOT_DIR / 'universal_antipattern.md'}`

### Missão (Pipeline 4/4 — Roteiro Teleprompter 100% Falável / TTS-Safe)
Converta `{in_path}` em roteiro contínuo falável e salve em `{out_path}` (`write_file(Overwrite=True)`; se >3.400w, parte 1 `Overwrite=True` + parte 2 `Append=True`).

### Posição no Capítulo e no Ato:
{chr(10).join(pos_notes)}

### Regras Inegociáveis:
1. **FIDELIDADE TOTAL**: preserve 100% de fatos, datas, números limpos (`1868`, `5,5`, `30`), ângulos, doses, genes, ensaios e divergências. Siglas (por extenso na 1ª menção): `{', '.join(acrs[:50])}`.
2. **COSTURA INLINE DE `Extra Info`**: incorpore todo `Extra Info` e termo técnico inline na 1ª menção. PROIBIDO seção `### Extra Info` ou dizer *"informação extra"*.
3. **HEADINGS DE SLIDE E ASSINATURA ACÚSTICA**: linhas isoladas `##`/`###` (PROIBIDO `#`), 3–6 palavras, sem número/ponto/dois-pontos/símbolos, 1 a cada ~300–550w, com Assinatura Acústica de 3 tempos (fecho descendente -> heading -> Placa de Trânsito Oral).
4. **PUREZA ABSOLUTA TTS (auditada por script)**:
   - PROIBIDO: `*`, `_`, `~~`, `` ` ``, `>`, `---`, `[`, `]`, `(risos)`, `[PAUSA]`, `¹²³`, listas, `|`, URLs, emojis, `;`, `—`, `–`, `/`, `&`, `->`, `~`, `=`, `≥`, `≤`, `<`, `Δ`, `°`, `±`, `×`, `µ`, `μ`, `$`, `%`, `+`, `º`, `ª`, `²`, `³`, razões `3:1` (`3 para 1`), `CA/A` (`CA sobre A`), ` - `.
   - Normalizar: `42%` -> `42 por cento`; `30Δ` -> `30 dioptrias prismáticas`; `+3,00 D` -> `mais 3 dioptrias`; `5,5 mm` -> `5,5 milímetros`; `23°` -> `23 graus`; `20/40` -> `20 por 40`; `EUA` -> `Estados Unidos`; `Dr.` -> `Doutor`; `etc.` -> `e por aí vai`; `vs.` -> `contra`; `III/IV/VI nervo` -> `terceiro/quarto/sexto nervo craniano`; `séc. XIX` -> `século 19`; datas ISO -> por extenso.
5. **7 PILARES DE ORALIDADE & TEXTURA VIVA (Modo 0 Neutro)**: desnominalização, `você`/`a gente`, espirais de desempacotamento, trio prioritário (diálogo `"professor"`, coloquialismos gauchescos leves/diminutivos com sobriedade em quadros graves, marcadores de compreensão rotacionados), contrações limpas (`pra`, `pro`, `tá`, `num`, `numa`; nunca `cê`/`vc`/`pq`/`tô`), ZERO `eh`/`hã`/palavras duplicadas, frases de 8–22w, parágrafos de 35–85w (NUNCA >120w).
6. **ZERO VAZAMENTO WHITE-LABEL & ANTIPADRÕES**: sem canal/apresentador/CTA/`neste vídeo`/`na tela`/`Elementar`/`Veritasium`, sem antíteses binárias, frases paralelas ou léxico banido.
7. **Extensão-alvo**: **{target_lo}–{target_hi} palavras** (mínimo rigoroso: {min_words} palavras).

Após salvar `{out_path}`, responda em 1 linha confirmando caminho e contagem de palavras."""

    before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
    log(f"[START] P4 S3  {u['id']} ({s2_w:,}w -> {target_lo:,}-{target_hi:,}w)")
    res = await run_agy_turn(prompt, cfg, qm, qc_mod, label=f"P4_S3_{u['id']}", model=cfg.model_s3)
    total_tokens = res.total_tokens
    if not res.ok:
        log(f"[ERR]   P4 S3  {u['id']}: {res.error}")
        return {"status": "failed", "words": 0, "error": res.error, "tokens": total_tokens, "model_used": res.model_used}

    found = recover_file(out_path, res.conversation_id, str(u["id"]), before_mt)
    if not found:
        log(f"[ERR]   P4 S3  {u['id']}: output file missing")
        return {"status": "failed", "words": 0, "error": "Output file missing", "tokens": total_tokens, "model_used": res.model_used}

    txt = Path(found).read_text(encoding="utf-8")
    w = len(txt.split())
    errs = check_tts_hygiene(txt)
    miss_n, miss_a = check_coverage(txt, nums, acrs)
    if w < min_words or len(errs) > 6 or len(miss_a) >= 3:
        log(f"[REPAIR] P4 S3 {u['id']}: {w}w (min {min_words}), errs={len(errs)}, miss_a={miss_a}")
        fix_p = (
            f"Pendências detectadas em `{out_path}` ({w}w, mínimo {min_words}):\n"
            f"- Erros TTS/estilo ({len(errs)}):\n{chr(10).join(errs[:25])}\n"
            f"- Siglas ausentes: {', '.join(miss_a) if miss_a else 'nenhuma'}\n"
            f"Corrija cirurgicamente em `{out_path}` com `edit_file` (e complete se faltaram palavras/siglas de `{in_path}`)."
        )
        before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
        res2 = await run_agy_turn(fix_p, cfg, qm, qc_mod, conversation_id=res.conversation_id, label=f"P4_S3_{u['id']}_fix", model=cfg.model_fix)
        total_tokens += res2.total_tokens
        recover_file(out_path, res2.conversation_id, str(u["id"]), before_mt)
        txt = Path(out_path).read_text(encoding="utf-8")
        w = len(txt.split())
        errs = check_tts_hygiene(txt)
        miss_n, miss_a = check_coverage(txt, nums, acrs)

    cache.write_entry(
        u["id"],
        "s3",
        input_hash=in_hash,
        output_path=out_path,
        model_used=res.model_used,
        conversation_id=res.conversation_id,
        tokens=total_tokens,
        words=w,
        quality_ok=(w >= min_words),
        metrics={"errs": len(errs), "miss_n": len(miss_n), "miss_a": miss_a},
    )
    log(f"[DONE]  P4 S3  {u['id']}: {w:,}w [{res.model_used}] | errs={len(errs)} miss_n={len(miss_n)} miss_a={len(miss_a)} ({total_tokens:,} tok)")
    return {"status": "ok", "s2_words": s2_w, "words": w, "errs": len(errs), "miss_a": miss_a, "tokens": total_tokens, "model_used": res.model_used}


# =============================================================================
# PER-`.CACHE`-JSON ORCHESTRATION: BP -> S1 -> S2 -> S3 -> EXPORT & AUDIT
# =============================================================================
async def run_one_cache_json(
    seq_idx: int,
    total_count: int,
    global_spine: str,
    ssot_map: str,
    ch: JsonDict,
    act: JsonDict,
    u: JsonDict,
    auditor: Any,
    cfg: RunConfig,
    sem: asyncio.Semaphore,
    qm: Any,
    qc_mod: Any,
    cache: Any,
) -> JsonDict:
    cache_name = Path(str(u["cache_path"])).name
    async with sem:
        log(
            f"\n=== [{seq_idx}/{total_count}] {cache_name} -> {u['id']} "
            f"(Ato {act['act_roman']} / Cap {ch['ch_num']} — {u['words']:,}w) ==="
        )
        report: JsonDict = {
            "seq": seq_idx,
            "cache_file": cache_name,
            "unit_id": u["id"],
            "ch_num": ch["ch_num"],
            "act": act["act_roman"],
            "src_words": u["words"],
        }

        if "bp" in cfg.stages:
            r_bp = await run_unit_blueprint(global_spine, ssot_map, ch, act, u, cfg, qm, qc_mod, cache)
            report["bp"] = r_bp
            await qm.report_stage_progress(
                f"BP {u['id']}",
                tokens=int(r_bp.get("tokens", 0)),
                from_cache=(r_bp["status"] == "cached"),
                model=str(r_bp.get("model_used") or cfg.model_bp),
            )
            if r_bp["status"] == "failed":
                return report

        if "s1" in cfg.stages:
            r_s1 = await run_s1(global_spine, ssot_map, ch, act, u, cfg, qm, qc_mod, cache)
            report["s1"] = r_s1
            await qm.report_stage_progress(
                f"S1 {u['id']}",
                tokens=int(r_s1.get("tokens", 0)),
                from_cache=(r_s1["status"] == "cached"),
                model=str(r_s1.get("model_used") or cfg.model_s1),
            )
            if r_s1["status"] == "failed":
                return report

        if "s2" in cfg.stages:
            r_s2 = await run_s2(global_spine, ssot_map, ch, act, u, cfg, qm, qc_mod, cache)
            report["s2"] = r_s2
            await qm.report_stage_progress(
                f"S2 {u['id']}",
                tokens=int(r_s2.get("tokens", 0)),
                from_cache=(r_s2["status"] == "cached"),
                model=str(r_s2.get("model_used") or cfg.model_s2),
            )
            if r_s2["status"] == "failed":
                return report

        if "s3" in cfg.stages:
            r_s3 = await run_s3(global_spine, ssot_map, ch, act, u, cfg, qm, qc_mod, cache)
            report["s3"] = r_s3
            await qm.report_stage_progress(
                f"S3 {u['id']}",
                tokens=int(r_s3.get("tokens", 0)),
                from_cache=(r_s3["status"] == "cached"),
                model=str(r_s3.get("model_used") or cfg.model_s3),
            )
            if r_s3["status"] == "failed":
                return report

        if "audit" in cfg.stages and os.path.exists(str(u["s3_path"])):
            OUT_UNITS_DIR.mkdir(parents=True, exist_ok=True)
            LOGS_DIR.mkdir(parents=True, exist_ok=True)
            final_unit_path = OUT_UNITS_DIR / f"{u['id']}-teleprompter.md"
            audit_path = LOGS_DIR / f"audit_{u['id']}.json"
            audit_in_hash = qc_mod.compute_input_hash("audit", [u["s3_path"], u["src_path"]])
            audit_hit = cache.check_hit(
                u["id"],
                "audit",
                input_hash=audit_in_hash,
                output_path=final_unit_path,
                min_bytes=100,
                force=cfg.force,
            )
            if audit_hit is not None and audit_path.exists():
                audit_res = json.loads(audit_path.read_text(encoding="utf-8"))
                report["output_path"] = str(final_unit_path)
                report["audit"] = {k: v for k, v in audit_res.items() if k != "issues"}
                log(f"[CACHE] AUDIT  {final_unit_path.name} ({audit_res.get('words', 0):,}w | issues={audit_res.get('total_issues', 0)})")
            else:
                s3_txt = Path(str(u["s3_path"])).read_text(encoding="utf-8").strip() + "\n"
                final_unit_path.write_text(s3_txt, encoding="utf-8")

                audit_res = auditor.audit_text(
                    s3_txt,
                    Path(str(u["src_path"])).read_text(encoding="utf-8"),
                    u["id"],
                )
                audit_path.write_text(json.dumps(audit_res, ensure_ascii=False, indent=2), encoding="utf-8")
                cache.write_entry(
                    u["id"],
                    "audit",
                    input_hash=audit_in_hash,
                    output_path=final_unit_path,
                    words=int(audit_res.get("words", 0)),
                    quality_ok=True,
                    metrics={
                        "total_issues": audit_res.get("total_issues", 0),
                        "missing_acronyms": audit_res.get("missing_acronyms", []),
                    },
                )
                report["output_path"] = str(final_unit_path)
                report["audit"] = {k: v for k, v in audit_res.items() if k != "issues"}
                log(
                    f"[READY] {final_unit_path.name} ({audit_res['words']:,}w | "
                    f"headings={audit_res['headings']} | issues={audit_res['total_issues']} | "
                    f"miss_acronyms={len(audit_res['missing_acronyms'])})"
                )

        return report


async def run_pipeline(cfg: RunConfig) -> JsonDict:
    prep = _load_sibling_module(PREPARE_SCRIPT, "prepare_manifest")
    auditor = _load_sibling_module(ASSEMBLE_SCRIPT, "assemble_and_audit")
    qc_mod = _load_sibling_module(QUOTA_CACHE_SCRIPT, "quota_and_cache")

    if not MANIFEST_PATH.exists():
        prep.build_manifest(refresh_ssot=cfg.refresh_ssot)
    elif cfg.refresh_ssot and not cfg.dry_run:
        prep.sync_ssot(refresh=True, force=cfg.force_refresh_ssot)

    manifest: JsonDict = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    global_spine: str = str(manifest["global_spine"])
    ssot_map: str = str(manifest["ssot_map"])
    acts_by_num: dict[int, JsonDict] = {int(a["act_num"]): a for a in manifest["acts"]}
    ch_set = parse_chapter_set(cfg.chapters)

    queue: list[tuple[JsonDict, JsonDict, JsonDict]] = []
    for ch in manifest["chapters"]:
        if ch_set is not None and int(ch["ch_idx"]) not in ch_set:
            continue
        act = acts_by_num[int(ch["act_num"])]
        for u in ch["units"]:
            if matches_cache_filter(u, cfg.cache_filter):
                queue.append((ch, act, u))

    if cfg.start_at > 1:
        queue = queue[cfg.start_at - 1 :]
    if cfg.limit is not None:
        queue = queue[: cfg.limit]

    if not queue:
        raise ValueError("No `.cache/*.json` units matched the provided filters.")

    cache = qc_mod.StageCache(STAGE_CACHE_DIR, mode=cfg.cache_mode)
    policy_cfg = qc_mod.QuotaPolicyConfig(
        policy=cfg.quota_policy,
        fallback_models=cfg.fallback_models,
        max_retries=cfg.max_retries,
        backoff_base_sec=cfg.backoff_base_sec,
        backoff_max_sec=cfg.backoff_max_sec,
        quota_min_pct=cfg.quota_min_pct,
    )
    qm = qc_mod.QuotaManager(agy_bin=AGY_BIN, policy_cfg=policy_cfg, log_fn=log)

    log(
        f"[INIT] Mode=per-cache-JSON | Backend=agy ({AGY_BIN}) | "
        f"Models(bp={cfg.model_bp}, s1={cfg.model_s1}, s2={cfg.model_s2}, s3={cfg.model_s3}, fix={cfg.model_fix}) | "
        f"QuotaPolicy={cfg.quota_policy} (max_retries={cfg.max_retries}, backoff={cfg.backoff_base_sec:g}..{cfg.backoff_max_sec:g}s) | "
        f"Cache={cfg.cache_mode} ({STAGE_CACHE_DIR.name}/) | "
        f"Queue={len(queue)}/{manifest['total_units']} JSONs | Stages={sorted(cfg.stages)} | "
        f"Concurrency={cfg.concurrency} | Heartbeat={cfg.heartbeat_sec}s | RefreshSSOT={cfg.refresh_ssot} | DryRun={cfg.dry_run}"
    )

    if cfg.dry_run:
        for i, (ch, act, u) in enumerate(queue, start=1):
            def _st(st_name: str, path: Path) -> str:
                if cache.read_entry(u["id"], st_name) is not None and path.exists():
                    return "C "
                return "OK" if path.exists() else ".."

            flags = (
                f"BP={_st('bp', unit_bp_path(u))} "
                f"S1={_st('s1', Path(str(u['s1_path'])))} "
                f"S2={_st('s2', Path(str(u['s2_path'])))} "
                f"S3={_st('s3', Path(str(u['s3_path'])))}"
            )
            print(
                f"  {i:3d}. {Path(str(u['cache_path'])).name:18s} -> {u['id']:26s} | "
                f"Ato {act['act_roman']:3s} Cap {ch['ch_num']} | {u['words']:4,d}w | {flags}"
            )
        return {"dry_run": True, "queue": len(queue)}

    qm.precheck_usage()
    llm_stages_count = len([s for s in ("bp", "s1", "s2", "s3") if s in cfg.stages])
    qm.set_total_stages(len(queue) * llm_stages_count)

    BLUEPRINTS_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_UNITS_DIR.mkdir(parents=True, exist_ok=True)

    sem = asyncio.Semaphore(cfg.concurrency)
    results = list(
        await asyncio.gather(
            *(
                run_one_cache_json(i, len(queue), global_spine, ssot_map, ch, act, u, auditor, cfg, sem, qm, qc_mod, cache)
                for i, (ch, act, u) in enumerate(queue, start=1)
            )
        )
    )

    summary: JsonDict = {
        "mode": "per-cache-json",
        "model": cfg.model,
        "quota_policy": cfg.quota_policy,
        "cache_mode": cfg.cache_mode,
        "stage_models": {
            "bp": cfg.model_bp,
            "s1": cfg.model_s1,
            "s2": cfg.model_s2,
            "s3": cfg.model_s3,
            "fix": cfg.model_fix,
        },
        "stages": sorted(cfg.stages),
        "processed": len(results),
        "results": results,
    }
    report_path = LOGS_DIR / f"run_summary_{time.strftime('%Y%m%d_%H%M%S')}.json"
    report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"\n[COMPLETE] {len(results)} `.cache` JSONs processados. Resumo: {report_path}")
    return summary


def parse_args() -> RunConfig:
    parser = argparse.ArgumentParser(
        description="Standalone CLI runner executing all 4 narration pipelines per `.cache/*.json` file via `agy` CLI."
    )
    parser.add_argument(
        "--cache-files",
        "--units",
        dest="cache_files",
        type=str,
        default="",
        help="Comma-separated `.cache` filenames or unit IDs (e.g. '1_1_1__b1.json,1_1_1__b2.json' or 'ch01_u01_1_1_1__b1')",
    )
    parser.add_argument(
        "--chapters",
        type=str,
        default="all",
        help="Optional chapter filter for `.cache` JSONs: '01', '1-3', or 'all' (default: all)",
    )
    parser.add_argument("--start-at", type=int, default=1, help="1-based start offset in the selected `.cache` queue (default: 1)")
    parser.add_argument("--limit", type=int, default=None, help="Optional max number of `.cache` JSONs to process in this run")
    parser.add_argument(
        "--stages",
        type=str,
        default=",".join(DEFAULT_STAGES),
        help="Comma-separated pipelines per JSON: bp,s1,s2,s3,audit (default: all 5)",
    )
    parser.add_argument("--concurrency", type=int, default=2, help="Concurrent `.cache` JSON files running in parallel (default: 2)")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help=f"Fallback Antigravity model ID (default: {DEFAULT_MODEL})")
    parser.add_argument("--model-bp", type=str, default=DEFAULT_STAGE_MODELS["bp"], help=f"Model for BP stage (default: {DEFAULT_STAGE_MODELS['bp']})")
    parser.add_argument("--model-s1", type=str, default=DEFAULT_STAGE_MODELS["s1"], help=f"Model for S1 stage (default: {DEFAULT_STAGE_MODELS['s1']})")
    parser.add_argument("--model-s2", type=str, default=DEFAULT_STAGE_MODELS["s2"], help=f"Model for S2 stage (default: {DEFAULT_STAGE_MODELS['s2']})")
    parser.add_argument("--model-s3", type=str, default=DEFAULT_STAGE_MODELS["s3"], help=f"Model for S3 stage (default: {DEFAULT_STAGE_MODELS['s3']})")
    parser.add_argument("--model-fix", type=str, default=DEFAULT_STAGE_MODELS["fix"], help=f"Model for auto-repair turns (default: {DEFAULT_STAGE_MODELS['fix']})")
    parser.add_argument(
        "--quota-policy",
        type=str,
        choices=("fallback-then-wait", "wait-only", "backoff-only", "fallback-then-backoff"),
        default="fallback-then-wait",
        help="Quota exhaustion strategy: fallback-then-wait (default), wait-only, backoff-only, or fallback-then-backoff",
    )
    parser.add_argument(
        "--fallback-models",
        type=str,
        default="",
        help="Comma-separated fallback models overriding defaults (use 'none' to disable fallback)",
    )
    parser.add_argument("--max-retries", type=int, default=4, help="Max transient/backoff retries per model (default: 4)")
    parser.add_argument("--backoff-base", type=float, default=15.0, help="Initial exponential backoff seconds (default: 15.0)")
    parser.add_argument("--backoff-max", type=float, default=180.0, help="Max exponential backoff seconds (default: 180.0)")
    parser.add_argument("--quota-min-pct", type=float, default=2.0, help="Remaining %% threshold in `agy usage` to treat bucket as exhausted (default: 2.0)")
    parser.add_argument(
        "--cache-mode",
        type=str,
        choices=("strict", "relaxed", "off"),
        default="strict",
        help="Stage `.cache/` mode: strict (content-hashed inputs, default), relaxed (trust existing valid outputs), off",
    )
    parser.add_argument("--timeout", type=str, default="25m", help="Per-turn `agy --print-timeout` (default: 25m)")
    parser.add_argument("--heartbeat", type=int, default=45, help="Seconds between [ALIVE] progress logs (0 disables; default: 45)")
    parser.add_argument("--no-refresh-ssot", action="store_true", help="Skip refreshing the 4 SSOT docs live from Google Docs")
    parser.add_argument("--force-refresh-ssot", action="store_true", help="Force live SSOT pull even if cached `ssot/` is < 6h old")
    parser.add_argument("--force", action="store_true", help="Re-run stages even when `.cache/` or outputs already exist")
    parser.add_argument("--dry-run", action="store_true", help="List `.cache` JSON queue and stage status without calling agy")
    ns = parser.parse_args()

    cache_filter = frozenset(x.strip() for x in ns.cache_files.split(",") if x.strip())
    stages = frozenset(s.strip().lower() for s in ns.stages.split(",") if s.strip())
    invalid = stages - set(DEFAULT_STAGES)
    if invalid:
        raise SystemExit(f"Invalid stage(s): {sorted(invalid)}. Valid: {list(DEFAULT_STAGES)}")

    fb_raw = ns.fallback_models.strip()
    if fb_raw.lower() == "none":
        fallback_models: tuple[str, ...] | None = ()
    elif fb_raw:
        fallback_models = tuple(m.strip() for m in fb_raw.split(",") if m.strip())
    else:
        fallback_models = None

    return RunConfig(
        chapters=ns.chapters.strip(),
        cache_filter=cache_filter,
        start_at=max(1, ns.start_at),
        limit=ns.limit if ns.limit is None else max(1, ns.limit),
        stages=stages,
        concurrency=max(1, ns.concurrency),
        model=ns.model.strip(),
        model_bp=ns.model_bp.strip(),
        model_s1=ns.model_s1.strip(),
        model_s2=ns.model_s2.strip(),
        model_s3=ns.model_s3.strip(),
        model_fix=ns.model_fix.strip(),
        timeout=ns.timeout.strip(),
        heartbeat_sec=max(0, ns.heartbeat),
        refresh_ssot=not ns.no_refresh_ssot,
        force_refresh_ssot=ns.force_refresh_ssot,
        force=ns.force,
        dry_run=ns.dry_run,
        quota_policy=ns.quota_policy,
        fallback_models=fallback_models,
        max_retries=max(0, ns.max_retries),
        backoff_base_sec=max(1.0, ns.backoff_base),
        backoff_max_sec=max(5.0, ns.backoff_max),
        quota_min_pct=max(0.0, ns.quota_min_pct),
        cache_mode=ns.cache_mode,
    )


def _terminate_active_procs() -> None:
    for proc in list(_ACTIVE_PROCS):
        if proc.returncode is None:
            try:
                proc.terminate()
            except ProcessLookupError:
                pass


def main() -> None:
    cfg = parse_args()
    try:
        asyncio.run(run_pipeline(cfg))
    except KeyboardInterrupt:
        _terminate_active_procs()
        log("[INTERRUPTED] Encerrado pelo usuário; todo progresso já salvo em disco será retomado na próxima execução.")
        sys.exit(130)
    except subprocess.CalledProcessError as exc:
        if exc.returncode == -signal.SIGINT:
            _terminate_active_procs()
            log("[INTERRUPTED] Subprocesso interrompido via SIGINT; rode novamente para retomar.")
            sys.exit(130)
        raise


if __name__ == "__main__":
    main()
