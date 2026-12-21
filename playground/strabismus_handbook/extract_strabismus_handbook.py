#!/usr/bin/env python3
"""Standalone CLI extractor for the Pediatric Ophthalmology & Strabismus Encyclopedic Handbook (PT-BR).

Runs outside the IDE (terminal or tmux). Automatically:
- Loads chapter/topic/subtopic hierarchy dynamically from `mind_map.json` (extracted from NotebookLM).
- Injects dynamic per-chapter editorial backbone into every NotebookLM prompt:
  1. Strict Anti-Redundancy & Cross-Reference Discipline (`chapter_scope` + `do_not_reexplain`).
  2. Progressive Longitudinal Clinical-Surgical Case Spine (`case_stage`) with 3-layer didactic progression.
  3. Anti-generic clinical-surgical rigor (exact mechanisms, measurements, and school/dosage contrasts).
- Seeds cache from already-written `## X.Y` sections in `OUT_DIR` (skips completed nodes).
- Checks NotebookLM rolling quota via `nlm usage --json` and sleeps until `resets_at` if exhausted.
- Strips any stray LaTeX, numeric citations (`[1]`, `[2, 3]`), and NotebookLM follow-up footers.
- Assembles all chapter Markdown files + `00_INDEX.md` and runs a final audit.

Usage:
    python3 extract_strabismus_handbook.py
    python3 extract_strabismus_handbook.py --workers 3
    python3 extract_strabismus_handbook.py --force   # re-extract everything from scratch
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

NB_ID = "48e08d1e-edaa-4b8e-a695-7e675ee8480b"
OUT_DIR = Path("/home/stangler/gamer_d/Fausto Stangler/Documentos/Python/PES/playground/strabismus_handbook")
MIND_MAP_FILE = OUT_DIR / "mind_map.json"
CACHE_DIR = OUT_DIR / ".cache"
NLM_BIN = shutil.which("nlm") or os.path.expanduser("~/.local/bin/nlm")

QUOTA_LOCK = threading.Lock()
LAST_USAGE_CHECK = 0.0

PROMPT_TEMPLATE = """Contexto: Capítulo "{chapter_num}. {chapter_title}" → Tópico "{prefix} {topic}".
Subtópicos obrigatórios: {leaves}.

Com base ESTRITAMENTE nas fontes do caderno, redija uma seção enciclopédica de tratado médico em Oftalmologia Pediátrica e Estrabismo (estilo Von Noorden & Campos / AAO BCSC / CBO) em Português do Brasil, mantendo termos técnicos consagrados em inglês/latim (ex.: crowding, PACT, SPCT, overminus, hang-back, skew deviation, null point, stretched scar, CEMAS, PEDIG, ROP, strawberry lesion), cobrindo TODOS os subtópicos em profundidade máxima.

ESCOPO E ANTI-REDUNDÂNCIA (CRÍTICO):
- Escopo exclusivo do Cap. {chapter_num}: {chapter_scope}
- PROIBIDO reexplicar do zero temas de outros capítulos ({do_not_reexplain}). Use referência cruzada breve em prosa (ex.: "conforme Capítulo 01") e retorne imediatamente ao mecanismo deste tópico.
- PROIBIDO repetir definições básicas de capítulos anteriores ou tópicos irmãos.

ESPINHA DORSAL CLÍNICO-CIRÚRGICA (ZERO FADIGA DE ABERTURA):
- Fio condutor: raciocínio clínico-cirúrgico de um Serviço de Referência em Estrabismo e Oftalmopediatria, evoluindo da propedêutica e neurofisiologia ao diagnóstico nosológico, manejo conservador e cirurgia.
- Estágio do Cap. {chapter_num}: {case_stage}
- Para "{prefix} {topic}", abra com UM dilema clínico, achado semiológico ou decisão cirúrgica ESPECÍFICA deste estágio — NUNCA repita introduções genéricas de consultório.
- Teça cada subtópico em 3 camadas progressivas em prosa:
  1. **Camada Básica (Concreto):** abra no dilema/gargalo clínico concreto deste estágio, mostrando por que o conceito é indispensável.
  2. **Camada Formal (Universal):** generalize para mecanismos fisiopatológicos, neuroanatômicos, biomecânicos, ópticos e classificatórios das fontes.
  3. **Camada Técnica Máxima (Clínico-Cirúrgica):** execução passo a passo de testes e cirurgias, valores críticos (Δ, °, mm, idades/janelas, U, h/dia), diagnósticos diferenciais, contraindicações, complicações, pitfalls e ensaios multicêntricos (PEDIG, PAT, CITT-ART).

RIGOR CLÍNICO (ANTI-GENÉRICO):
- PROIBIDO afirmações vagas ("melhora o alinhamento", "reduz risco") sem mecanismo exato, limiares numéricos ou condições de validade extraídos das fontes.
- Contraste em prosa divergências de conduta, nomenclatura (clássica vs. CEMAS) ou tabelas de dosagem entre escolas das fontes.

ESTILO E ESTRUTURA:
- Comece IMEDIATAMENTE por `### {prefix}.1 <Subtópico>`, depois `### {prefix}.2`, etc. (`#### {prefix}.1.1` só se indispensável).
- Corpo 100% em prosa contínua e fluida, articulando causa-efeito, raciocínio clínico e trade-offs.
- PROIBIDO listas com marcadores, listas numeradas soltas, fichas técnicas, tabelas Markdown ou frases fragmentadas.
- PROIBIDO introdução antes do primeiro cabeçalho, conclusão/resumo final, despedida, sugestões ou perguntas.
- PROIBIDO LaTeX (sem \\(, \\[, $, \\frac, \\Delta, \\kappa). Use Unicode e prosa simples (ex.: 10Δ, 45°, +3,00 D, A = E - κ, ≥ 20/100).
- PROIBIDO citações numéricas como [1] ou [2, 3]. Cite autores/estudos organicamente (ex.: segundo o PEDIG, conforme Parks)."""

CHAPTER_META: dict[str, dict[str, str]] = {
    "01": {
        "filename": "01_avaliacao_e_semiologia_ocular.md",
        "case_stage": "Propedêutica pediátrica inicial: anamnese perinatal/pós-natal/familiar (prematuridade, ROP, fototerapia), triagem neonatal (TRV/Teste do Olhinho), testes de dução/forças e mensuração da acuidade visual (optótipos, Teller, PVE).",
        "chapter_scope": "Semiologia e propedêutica oftalmológica pediátrica: anamnese infantil, triagem neonatal, testes diagnósticos iniciais e avaliação da acuidade visual pré-verbal e verbal.",
        "do_not_reexplain": "anatomia/leis oculomotoras (Cap. 02), fisiologia binocular/adaptações (Cap. 03), nosologia tumoral/infecciosa/vascular (Cap. 04), cirurgia e terapias (Cap. 05)",
    },
    "02": {
        "filename": "02_fisiologia_e_mecanica_oculomotora.md",
        "case_stage": "Biomecânica e neurofisiologia oculomotora: ação e inervação dos músculos extrínsecos (retos horizontais, verticais, oblíquos; III, IV e VI pares), Leis de Hering e Sherrington e dinâmica de versões, vergências e sacádicos.",
        "chapter_scope": "Anatomia funcional dos músculos extraoculares, inervação craniana, leis motoras de Hering/Sherrington e fisiologia dos movimentos oculares (versões, vergências, sacádicos).",
        "do_not_reexplain": "técnica de exame semiológico/AV (Cap. 01), visão binocular/supressão/ambliopia/CRA (Cap. 03), patologias orbitárias/tumorais (Cap. 04), técnica cirúrgica muscular (Cap. 05)",
    },
    "03": {
        "filename": "03_visao_binocular_e_adaptacoes.md",
        "case_stage": "Análise neurosensorial binocular: funções visuais escotópica e fotópica, mecanismos de fusão sensorial e vergencial e adaptações patológicas ao desalinhamento (supressão cortical, ambliopia e CRA).",
        "chapter_scope": "Fisiologia sensorial (escotópica/fotópica), mecanismos de fusão binocular e adaptações sensoriais ao estrabismo (supressão, ambliopia, correspondência retiniana anômala).",
        "do_not_reexplain": "testes semiológicos de AV/TRV (Cap. 01), mecânica muscular e leis motoras (Cap. 02), tumores/infecções/lesões vasculares (Cap. 04), protocolos de oclusão/cicloplegia/cirurgia (Cap. 05)",
    },
    "04": {
        "filename": "04_condicoes_clinicas_e_patologias.md",
        "case_stage": "Diagnóstico nosológico e diferencial em oftalmopediatria de referência: tumores/malformações (retinoblastoma, glioma do nervo óptico, rabdomiossarcoma), infecções/inflamações (celulite pré-septal, orbitária, uveíte pediátrica) e doenças vasculares (hemangioma infantil, linfangioma orbitário).",
        "chapter_scope": "Nosologia, fisiopatologia, quadro clínico, sinais de alarme, neuroimagem/estadiamento e diagnóstico diferencial de tumores, infecções/inflamações e anomalias vasculares pediátricas.",
        "do_not_reexplain": "triagem geral neonatal/TRV passo a passo (Cap. 01), biomecânica oculomotora básica (Cap. 02), fisiologia binocular/ambliopia (Cap. 03), técnica cirúrgica de estrabismo/catarata (Cap. 05)",
    },
    "05": {
        "filename": "05_tecnicas_cirurgicas_e_tratamentos.md",
        "case_stage": "Intervenção cirúrgica e manejo terapêutico: cirurgia de estrabismo (recessão, ressecção, suturas ajustáveis), cirurgia de catarata pediátrica (limpeza do eixo visual e prevenção de privação) e terapias clínicas (oclusão e cicloplégicos).",
        "chapter_scope": "Técnicas cirúrgicas de estrabismo e catarata pediátrica, dosagens, indicações, complicações e protocolos clínicos de oclusão e cicloplegia.",
        "do_not_reexplain": "semiologia/exame inicial (Cap. 01), anatomia/leis oculomotoras básicas (Cap. 02), neurobiologia da ambliopia/CRA (Cap. 03), diagnóstico oncológico/infeccioso (Cap. 04)",
    },
}


def _slugify(text: str) -> str:
    """Create ASCII-safe filename slug from a Portuguese chapter title."""
    repl = str.maketrans("áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ", "aaaaeeioooucaaaaeeiooouc")
    slug = re.sub(r"[^a-z0-9]+", "_", text.translate(repl).lower()).strip("_")
    return slug or "capitulo"


def _flatten_leaves(node: dict, prefix: str) -> str:
    """Serialize Level-3+ descendants of a Level-2 mind map node."""
    children = node.get("children", [])
    if not children:
        return node["name"].strip()
    parts: list[str] = []
    for idx, child in enumerate(children, start=1):
        sub_prefix = f"{prefix}.{idx}"
        grandchildren = [gc["name"].strip() for gc in child.get("children", [])]
        if grandchildren:
            parts.append(f"{sub_prefix} {child['name'].strip()} ({'; '.join(grandchildren)})")
        else:
            parts.append(f"{sub_prefix} {child['name'].strip()}")
    return "; ".join(parts)


def load_chapters() -> tuple[str, list[dict]]:
    """Load chapters and nodes dynamically from `mind_map.json` combined with `CHAPTER_META`."""
    assert MIND_MAP_FILE.exists(), f"Missing mind map file: {MIND_MAP_FILE}"
    tree = json.loads(MIND_MAP_FILE.read_text(encoding="utf-8"))
    root_title = tree.get("name", "Oftalmologia Pediátrica e Estrabismo").strip()
    chapters: list[dict] = []
    for ch_idx, ch_node in enumerate(tree.get("children", []), start=1):
        ch_num = f"{ch_idx:02d}"
        ch_title = ch_node["name"].strip()
        meta = CHAPTER_META.get(ch_num, {})
        filename = meta.get("filename") or f"{ch_num}_{_slugify(ch_title)}.md"
        nodes: list[tuple[str, str, str]] = []
        for n_idx, l2 in enumerate(ch_node.get("children", []), start=1):
            prefix = f"{ch_idx}.{n_idx}"
            topic = l2["name"].strip()
            leaves = _flatten_leaves(l2, prefix)
            nodes.append((prefix, topic, leaves))
        chapters.append(
            {
                "num": ch_num,
                "title": ch_title,
                "filename": filename,
                "case_stage": meta.get("case_stage", f"Etapa clínica e técnica dedicada a {ch_title}."),
                "chapter_scope": meta.get("chapter_scope", ch_title),
                "do_not_reexplain": meta.get("do_not_reexplain", "conceitos detalhados em outros capítulos"),
                "nodes": nodes,
            }
        )
    return root_title, chapters


def check_and_wait_quota(force: bool = False) -> None:
    """Check rolling quota via `nlm usage --json` and sleep until resets_at if exhausted."""
    global LAST_USAGE_CHECK
    with QUOTA_LOCK:
        now = time.time()
        if not force and (now - LAST_USAGE_CHECK) < 60:
            return
        LAST_USAGE_CHECK = now
        r = subprocess.run([NLM_BIN, "usage", "--json"], capture_output=True, text=True)
        if r.returncode != 0:
            return
        try:
            data = json.loads(r.stdout)
        except Exception:
            return
        windows = data.get("windows", [])
        rolling = next((w for w in windows if w.get("window") == "rolling"), None)
        if not rolling:
            return
        rem = float(rolling.get("percent_remaining", 100.0))
        if rem <= 1.5 or (force and rem <= 8.0):
            resets_at = rolling.get("resets_at", "")
            wait_sec = 1800
            if resets_at:
                try:
                    dt = datetime.fromisoformat(resets_at.replace("Z", "+00:00"))
                    delta = (dt - datetime.now(timezone.utc)).total_seconds()
                    wait_sec = max(60, int(delta) + 45)
                except Exception:
                    pass
            print(
                f"\n[QUOTA] Rolling remaining={rem:.2f}%. Sleeping {wait_sec // 60}m {wait_sec % 60}s until reset ({resets_at})...",
                flush=True,
            )
            time.sleep(wait_sec)
            LAST_USAGE_CHECK = 0.0
            print("[QUOTA] Resuming extraction after rolling window reset!", flush=True)


def strip_latex(text: str) -> str:
    """Remove all LaTeX delimiters and convert math/ophthalmology commands to clean Unicode."""
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1) / (\2)", text)
    text = re.sub(r"\\text\{([^{}]+)\}", r"\1", text)
    text = re.sub(r"\\mathrm\{([^{}]+)\}", r"\1", text)
    text = re.sub(r"\\mathbf\{([^{}]+)\}", r"\1", text)
    replacements = [
        (r"\Delta", "Δ"),
        (r"\kappa", "κ"),
        (r"\lambda", "λ"),
        (r"\alpha", "α"),
        (r"\beta", "β"),
        (r"^\circ", "°"),
        (r"\circ", "°"),
        (r"\cdot", "·"),
        (r"\times", "×"),
        (r"\approx", "≈"),
        (r"\pm", "±"),
        (r"\leq", "≤"),
        (r"\geq", "≥"),
        (r"\le", "≤"),
        (r"\ge", "≥"),
        (r"\neq", "≠"),
        (r"\to", "→"),
        (r"\%", "%"),
        ("{,}", ","),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    text = re.sub(r"\\{1,2}\[", "", text)
    text = re.sub(r"\\{1,2}\]", "", text)
    text = re.sub(r"\\{1,2}\(", "", text)
    text = re.sub(r"\\{1,2}\)", "", text)
    text = re.sub(r"\$\$(.*?)\$\$", lambda m: m.group(1).strip(), text, flags=re.S)
    text = re.sub(r"\$([^$\n]+?)\$", r"\1", text)
    return text


def strip_citations(text: str) -> str:
    """Remove NotebookLM inline numeric citations like [1], [2, 3], [1-4]."""
    text = re.sub(r"\s*\[\d+(?:\s*[-–,]\s*\d+)*\]", "", text)
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)
    return text


def clean_response(text: str, prefix: str) -> str:
    """Normalize headings, drop intros/outros, and remove LaTeX and numeric citations."""
    text = text.strip()
    lines = text.splitlines()

    # 1. Drop any intro lines before the first heading
    first_h = next((i for i, l in enumerate(lines) if re.match(r"^#{2,5}\s+", l.strip())), None)
    if first_h is not None and first_h > 0:
        lines = lines[first_h:]

    # 2. Drop trailing NotebookLM follow-up/summary lines
    drop_re = re.compile(
        r"^(\s*(🔍|💡|👉|📚|📖|📋|📘|---)\s*|"
        r"\s*(em resumo|em conclusão|em suma|para concluir|podemos aprofundar|se quiser|"
        r"gostaria que|quer que|posso detalhar|para aprofundar|caso deseje|espero que))",
        re.I,
    )
    while lines:
        last = lines[-1].strip()
        if not last or drop_re.match(last) or (last.endswith("?") and len(last) < 280):
            lines.pop()
        else:
            break

    # 3. Ensure subheadings start at ### <prefix>.<k> (and #### for deeper levels)
    cleaned: list[str] = []
    sub_idx = 0
    for l in lines:
        m = re.match(r"^(#{1,5})\s+(.*)$", l)
        if m:
            hashes, title = m.group(1), m.group(2).strip()
            # Avoid duplicating leading numbering if already present
            if re.match(rf"^{re.escape(prefix)}\.\d+\.\d+\b", title):
                cleaned.append(f"#### {title}")
            elif re.match(rf"^{re.escape(prefix)}\.\d+\b", title):
                sub_idx += 1
                cleaned.append(f"### {title}")
            elif len(hashes) <= 3:
                sub_idx += 1
                title_clean = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", title).strip()
                cleaned.append(f"### {prefix}.{sub_idx} {title_clean}")
            else:
                cleaned.append(f"#### {title}")
        else:
            cleaned.append(l)

    out = "\n".join(cleaned).strip()
    out = strip_latex(out)
    out = strip_citations(out)
    return out


def cache_path_for(prefix: str) -> Path:
    return CACHE_DIR / f"{prefix.replace('.', '_')}.json"


def seed_cache_from_existing_md(chapters: list[dict]) -> int:
    """Populate `.cache/*.json` from already-written `## X.Y` sections on disk."""
    seeded = 0
    for ch in chapters:
        md_path = OUT_DIR / ch["filename"]
        if not md_path.exists():
            continue
        content = md_path.read_text(encoding="utf-8")
        # Split on Level-2 headings `## X.Y ...`
        matches = list(re.finditer(r"^##\s+(\d+\.\d+)\s+(.+)$", content, flags=re.MULTILINE))
        for idx, m in enumerate(matches):
            prefix = m.group(1).strip()
            topic = m.group(2).strip()
            start = m.end()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
            body = content[start:end].strip()
            cpath = cache_path_for(prefix)
            if len(body) >= 300 and not cpath.exists():
                cleaned_body = strip_citations(strip_latex(body))
                cpath.write_text(
                    json.dumps(
                        {"ok": True, "prefix": prefix, "topic": topic, "body": cleaned_body, "seeded": True},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                seeded += 1
    return seeded


def query_one(ch: dict, prefix: str, topic: str, leaves: str, force: bool = False) -> tuple[str, str]:
    cpath = cache_path_for(prefix)
    if not force and cpath.exists():
        try:
            cached = json.loads(cpath.read_text(encoding="utf-8"))
            if cached.get("ok") and cached.get("body"):
                print(f"  [CACHE] {prefix} {topic}", flush=True)
                return (prefix, cached["body"])
        except Exception:
            pass

    prompt = PROMPT_TEMPLATE.format(
        chapter_num=ch["num"],
        chapter_title=ch["title"],
        prefix=prefix,
        topic=topic,
        leaves=leaves,
        chapter_scope=ch["chapter_scope"],
        do_not_reexplain=ch["do_not_reexplain"],
        case_stage=ch["case_stage"],
    )

    last_err = ""
    quota_re = re.compile(r"(quota|rate.?limit|429|exhausted|too many requests|resource_exhausted|limit reached)", re.I)

    for attempt in range(8):
        check_and_wait_quota(force=False)
        print(f"  [QUERY] {prefix} {topic} (attempt {attempt + 1})...", flush=True)
        r = subprocess.run(
            [
                NLM_BIN,
                "query",
                "notebook",
                NB_ID,
                prompt,
                "--new-conversation",
                "--timeout",
                "240",
                "--json",
            ],
            capture_output=True,
            text=True,
        )
        if r.returncode == 0:
            try:
                res = json.loads(r.stdout)
                ans = res.get("value", {}).get("answer") or res.get("answer") or res.get("response") or ""
            except Exception:
                ans = r.stdout
            if ans.strip() and not quota_re.search(ans[:300]):
                body = clean_response(ans, prefix)
                cpath.write_text(
                    json.dumps(
                        {"ok": True, "prefix": prefix, "topic": topic, "body": body},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                words = len(body.split())
                print(f"  [OK]    {prefix} {topic} ({words} words)", flush=True)
                return (prefix, body)
            last_err = ans.strip()[:250]
        else:
            last_err = (r.stderr or r.stdout).strip()[:250]

        if quota_re.search(last_err):
            print(f"  [LIMIT] {prefix}: {last_err}", flush=True)
            check_and_wait_quota(force=True)
        else:
            wait = 5 * (attempt + 1)
            print(f"  [RETRY] {prefix} in {wait}s: {last_err}", flush=True)
            time.sleep(wait)

    return (prefix, f"[ERRO após tentativas: {last_err}]")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract Pediatric Ophthalmology & Strabismus Handbook via nlm CLI.")
    parser.add_argument("--workers", type=int, default=3, help="Concurrent nlm queries (default: 3)")
    parser.add_argument("--force", action="store_true", help="Ignore cache and re-extract all nodes")
    args = parser.parse_args()

    root_title, chapters = load_chapters()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if not args.force:
        seeded = seed_cache_from_existing_md(chapters)
        if seeded:
            print(f"[INIT] Seeded {seeded} already-extracted sections from existing .md files.", flush=True)

    total_nodes = sum(len(ch["nodes"]) for ch in chapters)
    print(f"[INIT] Notebook={NB_ID} | Chapters={len(chapters)} | Total nodes={total_nodes} | Workers={args.workers}", flush=True)

    index_lines = [
        f"# {root_title} — Tratado Enciclopédico (Handbook)\n",
        f"Extraído em Português do Brasil ({len(chapters)} capítulos, {total_nodes} nós de Nível 2, prosa contínua, sem LaTeX, sem citações numéricas) a partir do mind map e das fontes do notebook **{root_title}**.\n",
        "| Cap. | Arquivo | Nós (Nível 2) | Palavras | Tamanho |",
        "| :-: | :--- | :-: | :-: | :-: |",
    ]

    total_ok = 0
    total_err = 0
    total_words = 0

    for ch in chapters:
        ch_num = ch["num"]
        ch_title = ch["title"]
        nodes = ch["nodes"]
        print(f"\n=== Capítulo {ch_num}: {ch_title} ({len(nodes)} nós) ===", flush=True)

        results_map: dict[str, str] = {}
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {
                ex.submit(query_one, ch, prefix, topic, leaves, args.force): prefix
                for prefix, topic, leaves in nodes
            }
            for fut in as_completed(futs):
                prefix, body = fut.result()
                results_map[prefix] = body
                if body.startswith("[ERRO"):
                    total_err += 1
                else:
                    total_ok += 1

        # Assemble ordered chapter markdown
        md_lines = [f"# {ch_num} {ch_title}\n"]
        for prefix, topic, _ in nodes:
            md_lines.append(f"\n## {prefix} {topic}\n\n{results_map[prefix]}\n")

        full_md = "\n".join(md_lines).strip() + "\n"
        out_path = OUT_DIR / ch["filename"]
        out_path.write_text(full_md, encoding="utf-8")

        words = len(full_md.split())
        kb = len(full_md.encode("utf-8")) / 1024
        total_words += words
        index_lines.append(
            f"| **{ch_num}** | [{ch_num} — {ch_title}](./{ch['filename']}) | {len(nodes)} | {words:,} | {kb:.0f} KB |"
        )
        print(f"  [SAVED] {out_path.name} ({words:,} words, {kb:.0f} KB)", flush=True)

    index_path = OUT_DIR / "00_INDEX.md"
    index_path.write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    # Final audit across all chapter files
    latex_hits = 0
    cite_hits = 0
    for ch in chapters:
        txt = (OUT_DIR / ch["filename"]).read_text(encoding="utf-8")
        latex_hits += len(re.findall(r"(\\\(|\\\[|\$\$)", txt))
        cite_hits += len(re.findall(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", txt))

    print(
        f"\nALL DONE! ok={total_ok}/{total_nodes} | err={total_err} | total_words={total_words:,} | "
        f"latex_hits={latex_hits} | citation_hits={cite_hits} | index={index_path}",
        flush=True,
    )


if __name__ == "__main__":
    main()

