"""Phases 2–4 Workflow (`run_workflow`): Run Cresmo -> Elementar/Veritassium -> Teleprompter on `.cache` units.

Architecture mirrors Strabismus v3 (`wf_run_chapter.py`), upgraded for the 147 `.cache/*.json`
units with constant 5-Act `GLOBAL_SPINE`, Act-level narrative scenarios, Chapter-level thematic
contexts, territorial boundaries (`do_not_reexplain`), and automatic coverage + TTS hygiene repair.

Run via `run_workflow`:
    ScriptPath: ".../playground/strabismus_handbook/narration_pipeline/wf_run_chapter.py"
    Args:
      {"ch_num": "01", "stages": ["s1", "s2", "s3"], "concurrency": 4}
      {"ch_num": "01", "stages": ["s1", "s2", "s3"], "unit_ids": ["ch01_u01_1_1_1__b1"]}  # smoke test 1 unit
"""

import asyncio
import glob
import json
import os
import re
import shutil
import subprocess

BRAIN_ROOT = "/home/stangler/.gemini/antigravity/brain"
PIPELINE_DIR = "/home/stangler/gamer_d/Fausto Stangler/Documentos/Python/PES/playground/strabismus_handbook/narration_pipeline"
MANIFEST_PATH = os.path.join(PIPELINE_DIR, "manifest.json")
PREPARE_SCRIPT = os.path.join(PIPELINE_DIR, "prepare_manifest.py")
SSOT_DIR = os.path.join(PIPELINE_DIR, "ssot")
BP_SLICES_DIR = os.path.join(PIPELINE_DIR, "bp_slices")
SKILLS_DIR = "/home/stangler/gamer_d/Fausto Stangler/Documentos/Python/PES/.agents/skills"

if not os.path.exists(MANIFEST_PATH):
    subprocess.run(["python3", PREPARE_SCRIPT], check=True)

MANIFEST = json.load(open(MANIFEST_PATH, encoding="utf-8"))
GLOBAL_SPINE = MANIFEST["global_spine"]
ACTS_BY_NUM = {a["act_num"]: a for a in MANIFEST["acts"]}

CH_NUM = str(args.get("ch_num", "01")).zfill(2)
CONCURRENCY = int(args.get("concurrency", 4))
STAGES = set(args.get("stages", ["s1", "s2", "s3"]))
UNIT_FILTER = set(args.get("unit_ids", []))
FORCE = bool(args.get("force", False))

CH = next((c for c in MANIFEST["chapters"] if c["ch_num"] == CH_NUM), None)
if CH is None:
    raise ValueError(f"Chapter {CH_NUM} not found in manifest.json")
ACT = ACTS_BY_NUM[CH["act_num"]]

BP_SHARED = os.path.join(BP_SLICES_DIR, f"ch{CH_NUM}_bp_shared.md")
if not os.path.exists(BP_SHARED) and os.path.exists(CH["blueprint_path"]):
    subprocess.run(["python3", PREPARE_SCRIPT, "--slice-blueprint", CH_NUM], check=False)

HAS_BLUEPRINT = os.path.exists(BP_SHARED)
BP_SHARED_NOTE = (
    " (ATENÇÃO: >46 KB — leia também com ByteOffset=46080!)"
    if HAS_BLUEPRINT and os.path.getsize(BP_SHARED) > 45000
    else ""
)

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


def spine_and_scenario_block(u: dict) -> str:
    """Shared constant spine + Act/Chapter scenario block injected into S1, S2, and S3."""
    return (
        f"- **Espinha Dorsal Constante (5 Atos / 15 Capítulos)**: {GLOBAL_SPINE}\n"
        f"- **Ato {ACT['act_roman']} — {ACT['act_title']}**: {ACT['act_scenario']}\n"
        f"- **Cenário do Cap. {CH['ch_num']} ({CH['title']})**: {CH['thematic_context']}\n"
        f"- **Anti-Repetição de Cenário**: ancore analogias, cenas e exemplos clínicos EXCLUSIVAMENTE no cenário do Ato {ACT['act_roman']} / Cap. {CH['ch_num']} (PROIBIDO reciclar o mesmo exemplo genérico de outros capítulos).\n"
        f"- **Fronteira Territorial (NÃO reexplicar do zero)**: {CH['do_not_reexplain']} — use apenas remissão breve na fala quando precisar citar.\n"
        f"- **Vizinhança imediata**: anterior=`{u['prev_section']}` | atual=`{u['parent_trail']}` ({'; '.join(u['leaves'])}) | seguinte=`{u['next_section']}`."
    )


def extract_checklist(src_path: str) -> tuple[list[str], list[str]]:
    txt = open(src_path, encoding="utf-8").read()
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


def recover_file(expected_path: str, res: dict | None, conv_id: str | None, stem: str, before_mtime: float = 0.0) -> str | None:
    os.makedirs(os.path.dirname(expected_path), exist_ok=True)
    if os.path.exists(expected_path) and os.path.getsize(expected_path) > 1000 and os.path.getmtime(expected_path) > before_mtime:
        return expected_path
    candidates: list[str] = []
    if isinstance(res, dict) and res.get("path"):
        rp = res["path"]
        if os.path.exists(rp) and os.path.getsize(rp) > 1000:
            candidates.append(rp)
    if conv_id:
        cdir = os.path.join(BRAIN_ROOT, conv_id)
        for p in glob.glob(os.path.join(cdir, "**", f"*{stem}*.md"), recursive=True):
            if ".system_generated" not in p and os.path.getsize(p) > 1000:
                candidates.append(p)
        if not candidates:
            for p in glob.glob(os.path.join(cdir, "**", "*.md"), recursive=True):
                if ".system_generated" not in p and os.path.getsize(p) > 3000:
                    candidates.append(p)
    if candidates:
        best = max(set(candidates), key=lambda p: (os.path.getmtime(p), os.path.getsize(p)))
        if os.path.abspath(best) != os.path.abspath(expected_path):
            shutil.copy2(best, expected_path)
            log(f"[RECOVER] Copied {best} -> {expected_path} ({os.path.getsize(best)} B)")
        return expected_path
    if os.path.exists(expected_path) and os.path.getsize(expected_path) > 1000:
        return expected_path
    return None


SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string"},
        "path": {"type": "string"},
        "words": {"type": "integer"},
    },
    "required": ["status", "path", "words"],
}


async def run_s1(u: dict, sem: asyncio.Semaphore) -> dict:
    out_path = u["s1_path"]
    src_w = u["words"]
    min_words = max(1600, int(src_w * 1.05))
    if not FORCE and os.path.exists(out_path):
        w = len(open(out_path, encoding="utf-8").read().split())
        if w >= min_words:
            log(f"[SKIP] S1 {u['id']} ({w}w)")
            return {"id": u["id"], "status": "skipped", "words": w}

    bp_slice = os.path.join(BP_SLICES_DIR, f"{u['id']}_bp.md")
    bp_read_lines = (
        f"2. Blueprint compartilhado do capítulo (Seções 0–6, fatos verificados, erratas, analogias): `{BP_SHARED}`{BP_SHARED_NOTE}\n"
        f"3. Bloco exclusivo desta unidade no blueprint: `{bp_slice}`\n"
        if HAS_BLUEPRINT
        else "2. *(Blueprint ainda não gerado: siga rigorosamente a Espinha Dorsal, o Cenário do Ato/Capítulo e a Vizinhança abaixo.)*\n"
    )
    nums, acrs = extract_checklist(u["src_path"])
    target_lo = int(src_w * 1.20)
    target_hi = int(src_w * 1.55)

    prompt = f"""Você é o agente `cresmo-gap-filler` + `cresmo-expander` atuando em um tratado enciclopédico de Oftalmologia Pediátrica e Estrabismo (PT-BR).

### Espinha Dorsal e Cenário Obrigatório:
{spine_and_scenario_block(u)}

### Arquivos que você DEVE ler antes de escrever:
1. Unidade base do `.cache`: `{u['src_path']}` ({src_w} palavras; cache original: `{u['cache_path']}`)
{bp_read_lines}4. `{SKILLS_DIR}/cresmo-gap-filler/SKILL.md`
5. `{SKILLS_DIR}/cresmo-expander/SKILL.md`
6. `{SKILLS_DIR}/cresmo-style-guide/SKILL.md`
7. `{SSOT_DIR}/universal_antipattern.md`

### Missão (Fase 2 — Expansão Epistêmica e Factual Completa)
Expanda e adense a unidade `{u['id']}` (`{u['parent_trail']}`) e salve em `{out_path}`.
Use `write_file(Overwrite=True)`. Se ultrapassar ~3.200 palavras, escreva a primeira metade com `Overwrite=True` e a segunda com `Append=True` para evitar truncamento.

### Regras Inegociáveis:
1. **ZERO OMISSÕES + ERRATAS**: preserve 100% de cada fato, número, porcentagem, ângulo, dioptria, milímetro, dose, fármaco, gene, síndrome, ensaio clínico, atribuição autoral e divergência entre escolas presentes em `{u['src_path']}` (aplicando erratas do blueprint se houver).
   - Números-chave que NÃO podem sumir: `{', '.join(nums[:60])}`
   - Siglas/genes/ensaios que NÃO podem sumir: `{', '.join(acrs[:50])}`
2. **Expansão Profunda nos 5 Eixos (`cresmo-gap-filler` + `cresmo-expander`)**:
   - **A (Decomposição Mecânica/Cognitiva)**: defina conceitos ontologicamente e preencha todas as engrenagens intermediárias (A -> B -> C) de anatomia, biomecânica, física óptica, neurobiologia e farmacologia.
   - **B (Lastro Causal e Trade-offs)**: conecte a determinantes profundos, primeiros princípios, regimes institucionais e datas exatas (`YYYY` ou `YYYY-MM-DD`).
   - **C (Genealogia e Incentivos)**: recupere precursores, linhagem intelectual, descobertas paralelas e por que erros clínicos se repetem.
   - **D (Epistemologia e ACH)**: separe fatos de primeira ordem de modelos interpretativos; exponha hipóteses concorrentes e divergências entre escolas.
   - **E (Micro-enriquecimento NER)**: aprofunde apenas os NERs atribuídos a `{u['id']}` no blueprint (não repita mini-biografias de outras unidades).
3. **Economia de Busca**: o blueprint e o cache já reúnem o acervo primário; faça no máximo 0–1 busca `search_web` só se faltar dado crítico. NUNCA invente datas, números ou citações.
4. **Formatação Estrita (`cresmo-style-guide` + `universal-antipattern`)**:
   - Linha 1 = `##` ou `###` (ZERO YAML, ZERO `---`, ZERO comentário antes/depois).
   - Prosa narrativa contínua: ZERO tabelas, ZERO listas (`*`, `-`, `1.`), ZERO LaTeX (`$`, `$$`, `\\frac`), ZERO blockquotes (`>`), ZERO `—` e ZERO `–`.
   - Negrito `**...**` só na 1ª ocorrência de conceitos-chave; itálico `_..._` para termos estrangeiros/títulos.
   - ZERO antíteses binárias robóticas (`não é apenas X, mas sim Y`), ZERO frases paralelas (`deixa de ser X e vira Y`), ZERO léxico/clichês banidos (`forjar`, `moldar`, `abrigar`, `fardo`, `travar`, `tecer`, `orquestrar`, `tapeçaria`, `arquitetura` metafórico, `fatura` não-financeiro, `fissura` abstrato, `autópsia` metafórico, `catalisar`, `holístico`, `paradigma`, `sinergia`, `desvelar`, `intrínseco`, `robusto`, `crucial`, `mergulhar fundo`, `em última análise`, `vale ressaltar`, `no cenário atual`).
   - Ao final, inclua `### Extra Info` com itens numerados (parágrafo contínuo) para notas/biografias secundárias que a Fase 4 costurará inline.
5. **Extensão-alvo**: entre **{target_lo} e {target_hi} palavras** (mínimo rigoroso: {min_words} palavras).

Ao terminar, chame `finish` com JSON `status`, `path`, `words`."""

    async with sem:
        a = agent(role=f"S1 {u['id']}", workspace="inherit")
        try:
            before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
            log(f"[START] S1 {u['id']} ({src_w}w -> {target_lo}-{target_hi}w)")
            res = await a(prompt, SCHEMA)
            found = recover_file(out_path, res, a.conversation_id, u["id"], before_mt)
            if not found:
                raise RuntimeError("Output file missing after S1")
            txt = open(found, encoding="utf-8").read()
            w = len(txt.split())
            miss_n, miss_a = check_coverage(txt, nums, acrs)
            if w < min_words or len(miss_a) >= 4 or len(miss_n) >= 14:
                log(f"[REPAIR] S1 {u['id']}: {w}w (min {min_words}), miss_n={len(miss_n)}, miss_a={miss_a}")
                fix_p = (
                    f"Seu arquivo `{res.get('path', out_path)}` ficou com {w} palavras (mínimo {min_words}) e/ou omitiu itens do cache:\n"
                    f"- Siglas ausentes: {', '.join(miss_a) if miss_a else 'nenhuma'}\n"
                    f"- Números ausentes (amostra): {', '.join(miss_n[:20]) if miss_n else 'nenhum'}\n"
                    f"Releia `{u['src_path']}`, restaure e expanda os pontos faltantes diretamente no arquivo mantendo zero em-dashes e atingindo ao menos {target_lo} palavras. Chame `finish` com `status`, `path`, `words`."
                )
                before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
                res = await a(fix_p, SCHEMA)
                recover_file(out_path, res, a.conversation_id, u["id"], before_mt)
                txt = open(out_path, encoding="utf-8").read()
                w = len(txt.split())
                miss_n, miss_a = check_coverage(txt, nums, acrs)
            log(f"[DONE] S1 {u['id']}: {w}w | miss_n={len(miss_n)} miss_a={len(miss_a)}")
            return {"id": u["id"], "status": "ok", "src_words": src_w, "words": w, "miss_n": len(miss_n), "miss_a": miss_a}
        except BudgetExceeded:
            raise
        except Exception as e:
            log(f"[ERR] S1 {u['id']}: {e}")
            w = len(open(out_path, encoding="utf-8").read().split()) if os.path.exists(out_path) else 0
            return {"id": u["id"], "status": "failed", "words": w, "error": str(e)}
        finally:
            del a


async def run_s2(u: dict, sem: asyncio.Semaphore) -> dict:
    in_path, out_path = u["s1_path"], u["s2_path"]
    if not os.path.exists(in_path):
        return {"id": u["id"], "status": "failed", "error": "Missing S1"}
    s1_w = len(open(in_path, encoding="utf-8").read().split())
    min_words = max(1600, int(s1_w * 0.88))
    if not FORCE and os.path.exists(out_path):
        w = len(open(out_path, encoding="utf-8").read().split())
        if w >= min_words:
            log(f"[SKIP] S2 {u['id']} ({w}w)")
            return {"id": u["id"], "status": "skipped", "words": w}

    bp_slice = os.path.join(BP_SLICES_DIR, f"{u['id']}_bp.md")
    nums, acrs = extract_checklist(u["src_path"])
    target_lo = int(s1_w * 0.95)
    target_hi = int(s1_w * 1.15)
    pos_notes: list[str] = []
    if u["is_first_in_chapter"]:
        act_open = f" (Abertura do Ato {ACT['act_roman']}: {ACT['act_handoff_in']})" if u["is_first_in_act"] else ""
        pos_notes.append(
            f"- **PRIMEIRA UNIDADE DO CAPÍTULO (`idx=0`)**{act_open}: abra com o **Cold Open do Capítulo** do blueprint (4–5 parágrafos cinematográficos/investigativos, ~220–320w, recebendo o bastão de `{CH['prev_chapter']}` no cenário do Cap. {CH['ch_num']}) ANTES de desenvolver a unidade."
        )
    else:
        pos_notes.append(
            f"- **CONTINUAÇÃO DO CAPÍTULO**: NÃO escreva abertura de capítulo; receba diretamente o **Gancho de Entrada** vindo de `{u['prev_section']}`."
        )
    if u["is_last_in_chapter"]:
        act_close = f" (Fecho do Ato {ACT['act_roman']}: {ACT['act_handoff_out']})" if u["is_last_in_act"] else ""
        pos_notes.append(
            f"- **ÚLTIMA UNIDADE DO CAPÍTULO**{act_close}: feche com a **Coda Final do Capítulo** reconectando ao Cold Open e abrindo a ponte para `{CH['next_chapter']}` (ZERO 'Em conclusão' / 'Em suma')."
        )
    else:
        pos_notes.append(
            f"- **CONTINUA NA PRÓXIMA UNIDADE**: feche com **Costura Deslizante (Gancho de Saída)** puxando naturalmente `{u['next_section']}`."
        )
    in_note = " (ATENÇÃO: >46 KB — leia também com ByteOffset=46080!)" if os.path.getsize(in_path) > 45000 else ""
    bp_read_lines = (
        f"2. Bloco desta unidade no blueprint: `{bp_slice}`\n"
        f"3. Blueprint compartilhado (analogias/conversões/Fita A): `{BP_SHARED}`{BP_SHARED_NOTE}\n"
        if HAS_BLUEPRINT
        else "2. *(Sem blueprint salvo: use a Espinha Dorsal e o Cenário do Ato/Capítulo abaixo.)*\n"
    )

    prompt = f"""Você é o agente `elementar-telling` + `veritassium-telling` reorganizando uma unidade já expandida do tratado enciclopédico de Oftalmologia Pediátrica e Estrabismo (PT-BR).

### Espinha Dorsal e Cenário Obrigatório:
{spine_and_scenario_block(u)}

### Arquivos que você DEVE ler antes de escrever:
1. Texto expandido (Fase 2): `{in_path}` ({s1_w} palavras){in_note}
{bp_read_lines}4. `{SSOT_DIR}/elementar_telling.md` (regras nas linhas 1–475)
5. `{SSOT_DIR}/veritassium_telling.md`
6. `{SSOT_DIR}/universal_antipattern.md`

### Missão (Fase 3 — Organização Narrativa Dupla Hélice + Elementar)
Reorganize `{u['id']}` (`{u['parent_trail']}`) e salve em `{out_path}` (`write_file(Overwrite=True)`; se >3.400 palavras, escreva parte 1 com `Overwrite=True` e parte 2 com `Append=True`).

### Posição no Capítulo e no Ato:
{chr(10).join(pos_notes)}

### Regras Inegociáveis:
1. **OVER-RIDE DO LIMITE DE BLOG & ZERO OMISSÕES**: limites de 2.000–5.500w de blog NÃO se aplicam aqui. Preserve 100% dos fatos, números, ângulos, doses, fármacos, genes, ensaios, datas, autores, divergências entre escolas e itens de `Extra Info` de `{in_path}`. Jamais resuma!
   - Siglas que NÃO podem sumir: `{', '.join(acrs[:50])}`
2. **Dupla Hélice Entrelaçada (`veritassium-telling`)**:
   - Entrelace continuamente **Fita A** (dilemas clínicos reais, sagas históricas, pioneiros, controvérsias no cenário do Cap. {CH['ch_num']}) com **Fita B** (primeiros princípios anatômicos/biomecânicos/ópticos/neurobiológicos).
   - **Escada Analógica em 4 Degraus** nos mecanismos difíceis. ZERO LaTeX e ZERO Mermaid (verbalize fórmulas e vetores).
3. **Engenharia Investigativa e Ritmo (`elementar-telling`)**:
   - **Conversacional Escrito Polido (PT-BR)**: nesta etapa ainda NÃO use contrações faladas (`tá`, `tô`, `pra`, `pro`, `né`, `tipo`, `meio que`).
   - **Conversão para Escala Humana** logo após medidas/razões/micrômetros abstratos.
   - **Parágrafos leves** (1–4 frases, ~35–75w) alternados com **Hammer Sentences / fechos aforísticos** (3–8w), sem cadência robótica.
   - Contrastes entre escolas em prosa contínua (ZERO tabelas) + **Steelman** técnico antes de criticar protocolos.
4. **Sem Bloco SEO e Sem Artefatos de Vídeo**:
   - Sem bloco SEO, sem `[colchetes]`, sem canal/apresentador/CTA.
   - Apenas cabeçalhos `##` / `###` (3–6 palavras, sem número, sem ponto; ~1 heading a cada 350–500w). Comece com `##` se `is_new_h2={u['is_new_h2']}` ou `###` caso contrário.
   - Incorpore `### Extra Info` organicamente na prosa; o acessório restante fica em `### Extra Info` ao final para a Fase 4 costurar inline.
5. **Anti-Translationese & Universal Antipattern**: ZERO `eventualmente`, `assumindo que`, `realizou que`, `suportar a teoria`; ZERO `—`, `–`, tabelas, listas, `---`, blockquotes, antíteses binárias robóticas, frases paralelas e léxico/clichês banidos.
6. **Extensão-alvo**: entre **{target_lo} e {target_hi} palavras** (mínimo rigoroso: {min_words} palavras).

Ao terminar, chame `finish` com JSON `status`, `path`, `words`."""

    async with sem:
        a = agent(role=f"S2 {u['id']}", workspace="inherit")
        try:
            before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
            log(f"[START] S2 {u['id']} ({s1_w}w -> {target_lo}-{target_hi}w)")
            res = await a(prompt, SCHEMA)
            found = recover_file(out_path, res, a.conversation_id, u["id"], before_mt)
            if not found:
                raise RuntimeError("Output file missing after S2")
            txt = open(found, encoding="utf-8").read()
            w = len(txt.split())
            miss_n, miss_a = check_coverage(txt, nums, acrs)
            if w < min_words or len(miss_a) >= 4:
                log(f"[REPAIR] S2 {u['id']}: {w}w (min {min_words}), miss_a={miss_a}")
                fix_p = (
                    f"Seu arquivo `{res.get('path', out_path)}` ficou com {w} palavras (mínimo {min_words}) e/ou omitiu siglas: "
                    f"{', '.join(miss_a) if miss_a else 'nenhuma'}. Restaure todos os fatos/detalhes omitidos de `{in_path}` "
                    f"até atingir pelo menos {target_lo} palavras sem resumir. Chame `finish` com `status`, `path`, `words`."
                )
                before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
                res = await a(fix_p, SCHEMA)
                recover_file(out_path, res, a.conversation_id, u["id"], before_mt)
                txt = open(out_path, encoding="utf-8").read()
                w = len(txt.split())
                miss_n, miss_a = check_coverage(txt, nums, acrs)
            log(f"[DONE] S2 {u['id']}: {w}w | miss_n={len(miss_n)} miss_a={len(miss_a)}")
            return {"id": u["id"], "status": "ok", "s1_words": s1_w, "words": w, "miss_n": len(miss_n), "miss_a": miss_a}
        except BudgetExceeded:
            raise
        except Exception as e:
            log(f"[ERR] S2 {u['id']}: {e}")
            w = len(open(out_path, encoding="utf-8").read().split()) if os.path.exists(out_path) else 0
            return {"id": u["id"], "status": "failed", "words": w, "error": str(e)}
        finally:
            del a


async def run_s3(u: dict, sem: asyncio.Semaphore) -> dict:
    in_path, out_path = u["s2_path"], u["s3_path"]
    if not os.path.exists(in_path):
        return {"id": u["id"], "status": "failed", "error": "Missing S2"}
    s2_w = len(open(in_path, encoding="utf-8").read().split())
    min_words = max(1600, int(s2_w * 0.95))
    if not FORCE and os.path.exists(out_path):
        w = len(open(out_path, encoding="utf-8").read().split())
        if w >= min_words:
            log(f"[SKIP] S3 {u['id']} ({w}w)")
            return {"id": u["id"], "status": "skipped", "words": w}

    bp_slice = os.path.join(BP_SLICES_DIR, f"{u['id']}_bp.md")
    nums, acrs = extract_checklist(u["src_path"])
    target_lo = int(s2_w * 1.05)
    target_hi = int(s2_w * 1.30)
    first_h = "##" if u["is_new_h2"] else "###"

    pos_notes: list[str] = []
    if u["is_first_in_chapter"]:
        pos_notes.append(
            "- **PRIMEIRA UNIDADE DO CAPÍTULO**: Linha 1 = título `##` de abertura (3–6 palavras, sem número, sem ponto), seguido imediatamente pelo Gancho Oral (Cold Open) falado no cenário deste capítulo/ato. ZERO saudação de canal/apresentador."
        )
    else:
        pos_notes.append(
            f"- **CONTINUAÇÃO DO CAPÍTULO**: Linha 1 = título `{first_h}` (3–6 palavras, sem número, sem ponto) seguido por **Placa de Trânsito Oral** recebendo naturalmente o gancho final de `{u['prev_section']}` (mesmo se todas as linhas `#` forem apagadas!)."
        )
    if u["is_last_in_chapter"]:
        pos_notes.append(
            f"- **ÚLTIMA UNIDADE DO CAPÍTULO**: feche com **Aterrissagem Vocal Final** (2–4 frases em cadência descendente clara reconectando à abertura e preparando a transição temática para `{CH['next_chapter']}`, ZERO CTA)."
        )
    else:
        pos_notes.append(
            f"- **CONTINUA NA PRÓXIMA UNIDADE**: feche com gancho oral de transição (fecho descendente + tensão/pergunta puxando `{u['next_section']}`) — nunca diga 'até o próximo vídeo' nem encerre o capítulo."
        )
    in_note = " (ATENÇÃO: >46 KB — leia também com ByteOffset=46080!)" if os.path.getsize(in_path) > 45000 else ""
    bp_line = f"2. Bloco desta unidade no blueprint (slides, âncoras, costuras): `{bp_slice}`\n" if HAS_BLUEPRINT else ""

    prompt = f"""Você é o engenheiro de oralidade `teleprompter-telling` (100% white-label, Modo 0 Neutro, PT-BR) produzindo o roteiro final pronto para TTS/VoiceStudio e edição de vídeo com slides.

### Espinha Dorsal e Cenário Obrigatório:
{spine_and_scenario_block(u)}

### Arquivos que você DEVE ler antes de escrever:
1. Texto narrativo (Fase 3): `{in_path}` ({s2_w} palavras){in_note}
{bp_line}3. `{SSOT_DIR}/teleprompter_telling.md` (55 KB — leia em duas partes: linhas 1–245 e 246–363!)
4. `{SSOT_DIR}/universal_antipattern.md`

### Missão (Fase 4 — Roteiro Teleprompter 100% Falável / TTS-Safe)
Converta `{in_path}` em roteiro contínuo de teleprompter 100% falável e salve em `{out_path}` (`write_file(Overwrite=True)`; se >3.400 palavras, escreva parte 1 com `Overwrite=True` e parte 2 com `Append=True`!).

### Posição no Capítulo e no Ato:
{chr(10).join(pos_notes)}

### Regras Inegociáveis:
1. **FIDELIDADE FACTUAL TOTAL & ZERO OMISSÕES**: preserve 100% de cada fato, data, número, porcentagem, ângulo, dose, fármaco, gene, ensaio clínico, autor, divergência e status epistêmico de `{in_path}`. Mantenha dígitos limpos (`1868`, `5,5`, `30`, `51`, `23`).
   - Siglas que NÃO podem sumir (diga por extenso na 1ª menção): `{', '.join(acrs[:50])}`
2. **COSTURA INLINE DE `Extra Info`**: incorpore TODO item relevante de `Extra Info` e todo termo técnico/estrangeiro **inline** na 1ª menção. **PROIBIDO** deixar seção `### Extra Info` ou glossário no final! Nunca diga *"informação extra"*.
3. **HEADINGS DE SLIDE E ASSINATURA ACÚSTICA**:
   - Linhas isoladas de `##` / `###` (e `####` só se estritamente necessário) são a **ÚNICA** marcação permitida. **PROIBIDO** `# ` (H1)!
   - Cada heading: **3 a 6 palavras**, SEM numeração (`1.1`, `1.`), SEM ponto final, SEM dois-pontos, SEM símbolos (`%`, `/`, `&`, `—`).
   - Cadência: **1 heading a cada ~300–550 palavras**!
   - **Assinatura Acústica de Fronteira em 3 tempos** em todo heading: (1) fecho descendente do bloco anterior, (2) linha isolada `##`/`###`, (3) Placa de Trânsito Oral abrindo o novo bloco.
4. **PUREZA ABSOLUTA TTS (auditada automaticamente por script!)**:
   - **PROIBIDO**: `*`, `_`, `~~`, `` ` ``, `>`, `---`, `[` ou `]`, `(risos)`, `[PAUSA]`, `¹²³`, listas (`- `, `* `, `1. `), tabelas `|`, URLs, emojis, `;` (use `.` ou `,`).
   - **PROIBIDO**: `—`, `–`, `/`, `&`, `->`, `~`, `=`, `≥`, `≤`, `<`, `>`, `Δ`, `°`, `±`, `×`, `µ`, `μ`, `$`, `R$`, `US$`, `%`, `+`, `º`, `ª`, `²`, `³`, `:` em razões (`3:1` -> `3 para 1`, `CA/A` -> `CA sobre A`), ` - ` (hífen com espaços).
   - **NORMALIZAÇÃO OBRIGATÓRIA**:
     - `42%` -> `42 por cento`; `30Δ` -> `30 dioptrias prismáticas`; `+3,00 D` -> `mais 3 dioptrias`; `5,5 mm` -> `5,5 milímetros`; `23°` -> `23 graus`; `20/40` -> `20 por 40`; `1.500 g` -> `1.500 gramas`; `0,5 m` -> `0,5 metro`; `100 µm` -> `100 micrômetros`; `ms` -> `milissegundos`; `Hz` -> `hertz`; `graus/s` -> `graus por segundo`; `2x` -> `duas vezes`.
     - `EUA` -> `Estados Unidos`; `nº` -> `número`; `art.` -> `artigo`; `Dr.` -> `Doutor`; `etc.` -> `e por aí vai`; `vs.` -> `contra`; `ex.` -> `por exemplo`; `séc. XIX` -> `século 19`; `St.` -> `Saint`; `aprox.` -> `aproximadamente`.
     - Ordinais/datas: `2023-11-30` -> `30 de novembro de 2023`; `14ª` -> `décima quarta`; `3º` -> `terceiro`; `III nervo` -> `terceiro nervo craniano`; `IV nervo` -> `quarto nervo craniano`; `VI nervo` -> `sexto nervo craniano`; `Zona I` -> `zona 1`; `tipo I` -> `tipo 1`; `séc. XX` -> `século 20`.
     - Fale citações naturalmente (`como explicam Lorenz e Brodsky`, sem parênteses acadêmicos).
5. **7 PILARES DE ORALIDADE & TEXTURA HUMANA VIVA (Modo 0 Neutro)**:
   - Desnominalização radical, sujeitos vivos (`você`, `a gente`), reduplicação pontual de sujeito, espirais de desempacotamento oral, teatralização pontual de atores/mecanismos no cenário do Cap. {CH['ch_num']}, escada causal no lugar de listas.
   - **Trio prioritário de textura viva (SSOT)**:
     1. Diálogo simulado / antecipação de objeção usando `"professor"` (*"Tá, professor, mas então..."*).
     2. Coloquialismos/gírias gauchescas leves e diminutivos afetivos/irônicos (*bah, mas bah, capaz, peleia, atucanado, entrevero, baita, tri, lida, aguentar o tirão, aguentar o tranco, detalhezinho, probleminha, coisinha, bonitinho, jeitinho, pontinho*) — naturais, sem caricatura, com sobriedade e empatia em quadros graves!
     3. Marcadores de compreensão em fechamentos (*faz sentido para você?, você está entendendo?, entendeu?, faz sentido?, tá claro para você?*, rotacionados com *né?, tá?, certo?, tá vendo?, percebe o padrão?*).
   - Contrações faladas limpas: `pra`, `pro`, `tá`, `tava`, `num`, `numa`, `a gente` (mantenha `você`; nunca `cê`, `vc`, `pq`, `tô`).
   - Rotacione marcadores sem repetir consecutivamente. ZERO `eh`, `hã`, palavras duplicadas (`a a`, `o o`).
   - **Ritmo acordeão e parágrafos TTS-safe**: frases respiráveis de **8 a 22 palavras**; parágrafos de **2 a 4 frases faladas (~35–85 palavras, NUNCA >120w)** separados por uma única linha em branco.
6. **ZERO VAZAMENTO WHITE-LABEL & UNIVERSAL ANTIPATTERN**:
   - ZERO canal, apresentador, CTA, `neste vídeo`, `na tela`, `inscreva-se`, `Elementar`, `Veritasium`, antíteses binárias robóticas, frases paralelas (`deixa de ser X e vira Y`), clichês/léxico banido, preâmbulo do assistente ou bloco de código.
7. **Extensão-alvo**: entre **{target_lo} e {target_hi} palavras** (mínimo rigoroso: {min_words} palavras).

Ao terminar, chame `finish` com JSON `status`, `path`, `words`."""

    async with sem:
        a = agent(role=f"S3 {u['id']}", workspace="inherit")
        try:
            before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
            log(f"[START] S3 {u['id']} ({s2_w}w -> {target_lo}-{target_hi}w)")
            res = await a(prompt, SCHEMA)
            found = recover_file(out_path, res, a.conversation_id, u["id"], before_mt)
            if not found:
                raise RuntimeError("Output file missing after S3")
            txt = open(found, encoding="utf-8").read()
            w = len(txt.split())
            errs = check_tts_hygiene(txt)
            miss_n, miss_a = check_coverage(txt, nums, acrs)
            if w < min_words or len(errs) > 6 or len(miss_a) >= 3:
                log(f"[REPAIR] S3 {u['id']}: {w}w (min {min_words}), errs={len(errs)}, miss_a={miss_a}")
                fix_p = (
                    f"A auditoria automática detectou pendências em `{res.get('path', out_path)}` ({w} palavras, mínimo {min_words}):\n"
                    f"- Erros TTS/estilo ({len(errs)}):\n{chr(10).join(errs[:25])}\n"
                    f"- Siglas ausentes: {', '.join(miss_a) if miss_a else 'nenhuma'}\n"
                    f"Corrija TODOS esses pontos cirurgicamente com `edit_file` (e complete se faltaram palavras/siglas em relação a `{in_path}`), depois chame `finish` com `status`, `path`, `words`."
                )
                before_mt = os.path.getmtime(out_path) if os.path.exists(out_path) else 0.0
                res = await a(fix_p, SCHEMA)
                recover_file(out_path, res, a.conversation_id, u["id"], before_mt)
                txt = open(out_path, encoding="utf-8").read()
                w = len(txt.split())
                errs = check_tts_hygiene(txt)
                miss_n, miss_a = check_coverage(txt, nums, acrs)
            log(f"[DONE] S3 {u['id']}: {w}w | errs={len(errs)} miss_n={len(miss_n)} miss_a={len(miss_a)}")
            return {"id": u["id"], "status": "ok", "s2_words": s2_w, "words": w, "errs": len(errs), "miss_a": miss_a}
        except BudgetExceeded:
            raise
        except Exception as e:
            log(f"[ERR] S3 {u['id']}: {e}")
            w = len(open(out_path, encoding="utf-8").read().split()) if os.path.exists(out_path) else 0
            return {"id": u["id"], "status": "failed", "words": w, "error": str(e)}
        finally:
            del a


units_to_run = [u for u in CH["units"] if not UNIT_FILTER or u["id"] in UNIT_FILTER]
if not units_to_run:
    raise ValueError(f"No units matched filter {UNIT_FILTER} in chapter {CH_NUM}")

sem = asyncio.Semaphore(CONCURRENCY)
out: dict = {"ch_num": CH_NUM, "act": ACT["act_roman"], "slug": CH["slug"], "units": len(units_to_run)}

if "s1" in STAGES:
    phase(f"Ch{CH_NUM} (Ato {ACT['act_roman']}) S1: Cresmo Expand ({len(units_to_run)} units)")
    out["s1"] = await parallel(units_to_run, lambda u: run_s1(u, sem))
    log(f"Ch{CH_NUM} S1 total: {sum(r.get('words', 0) for r in out['s1']):,}w")

if "s2" in STAGES:
    phase(f"Ch{CH_NUM} (Ato {ACT['act_roman']}) S2: Elementar + Veritassium ({len(units_to_run)} units)")
    out["s2"] = await parallel(units_to_run, lambda u: run_s2(u, sem))
    log(f"Ch{CH_NUM} S2 total: {sum(r.get('words', 0) for r in out['s2']):,}w")

if "s3" in STAGES:
    phase(f"Ch{CH_NUM} (Ato {ACT['act_roman']}) S3: Teleprompter ({len(units_to_run)} units)")
    out["s3"] = await parallel(units_to_run, lambda u: run_s3(u, sem))
    log(f"Ch{CH_NUM} S3 total: {sum(r.get('words', 0) for r in out['s3']):,}w")

print(json.dumps(out, ensure_ascii=False, indent=2))
