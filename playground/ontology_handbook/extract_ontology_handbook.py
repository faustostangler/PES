#!/usr/bin/env python3
"""Standalone CLI extractor for the Ontology & Semantic Layer Encyclopedic Handbook (PT-BR).

Follows the adjusted `extract_strabismus_handbook.py` / `software_platform_ai_handbook` pattern:
- Injects dynamic per-chapter editorial backbone into every NotebookLM prompt:
  1. Strict Anti-Redundancy & Cross-Reference Discipline (`chapter_scope` + `do_not_reexplain`).
  2. Progressive Longitudinal Case Spine (`case_stage` — Hospital Oftalmológico) with 3-layer didactic progression.
  3. Anti-generic technical rigor (exact mechanisms, W3C specs, logical properties, and modeling contrasts).
- Compact prompt template sized safely under NotebookLM's validated character budget (<= 5,500 chars).
- Reads the 6 chapters and 18 Level-2 topics for notebook `335c5f16-ed50-462d-97b8-83073354a706`,
  queries NotebookLM via `nlm` CLI with rolling quota protection, strips LaTeX/numeric citations/footers,
  and assembles Markdown chapter files + `00_INDEX.md`.

Usage:
    python3 extract_ontology_handbook.py
    python3 extract_ontology_handbook.py --workers 3
    python3 extract_ontology_handbook.py --force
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

NB_ID = "335c5f16-ed50-462d-97b8-83073354a706"
OUT_DIR = Path("/home/stangler/gamer_d/Fausto Stangler/Documentos/Python/PES/playground/ontology_handbook")
CACHE_DIR = OUT_DIR / ".cache"
NLM_BIN = shutil.which("nlm") or os.path.expanduser("~/.local/bin/nlm")

QUOTA_LOCK = threading.Lock()
LAST_USAGE_CHECK = 0.0

PROMPT_TEMPLATE = """Contexto: Capítulo "{chapter_num}. {chapter_title}" → Tópico "{prefix} {topic}".
Subtópicos obrigatórios: {leaves}.

Com base ESTRITAMENTE nas fontes do caderno, redija uma seção enciclopédica de tratado técnico em Engenharia de Ontologias, Camadas Semânticas, Grafos de Conhecimento e IA Agêntica em Português do Brasil, mantendo termos consagrados em inglês/grego/W3C (ex.: RDF, RDFS, OWL, SHACL, SPARQL, Cypher, TBox, RBox, ABox, OWA, CWA, GraphRAG, MCP, PROV-O, R2RML, RML, SNOMED CT, LOINC, RxNorm, TUSS, FHIR, openEHR, BFO, DOLCE, SUMO, Protégé), cobrindo TODOS os subtópicos em profundidade máxima.

ESCOPO E ANTI-REDUNDÂNCIA (CRÍTICO):
- Escopo exclusivo do Cap. {chapter_num}: {chapter_scope}
- PROIBIDO reexplicar do zero temas de outros capítulos ({do_not_reexplain}). Use referência cruzada breve em prosa (ex.: "conforme Capítulo 02") e retorne imediatamente ao mecanismo deste tópico.
- PROIBIDO repetir definições básicas de capítulos anteriores ou tópicos irmãos.

ESPINHA DORSAL LONGITUDINAL (ZERO FADIGA DE ABERTURA):
- Fio condutor: evolução arquitetural da camada semântica de um **Hospital Oftalmológico** (ambulatórios de glaucoma/estrabismo/retina/catarata, PIO/OCT/campimetria, lateralidade OD/OE, centro cirúrgico, farmácia, TISS/TUSS, prontuário e agentes de IA).
- Estágio do Cap. {chapter_num}: {case_stage}
- Para "{prefix} {topic}", abra com UM gargalo arquitetural, ambiguidade clínica ou decisão de modelagem ESPECÍFICA deste estágio — NUNCA repita apresentações genéricas do hospital.
- Teça cada subtópico em 3 camadas progressivas em prosa:
  1. **Camada Básica (Concreto):** abra no problema/gargalo específico deste estágio, mostrando por que o conceito é indispensável.
  2. **Camada Formal (Universal):** generalize para teoria formal, especificações W3C, lógica de descrição, semântica operacional e decidibilidade das fontes.
  3. **Camada Técnica Máxima (Produção):** desça ao detalhe operacional no Hospital Oftalmológico (triplas Turtle, axiomas OWL, shapes SHACL, consultas SPARQL/Cypher, R2RML/RML, códigos SNOMED CT/LOINC/RxNorm/TUSS, Named Graphs/PROV-O, guardrails MCP), cobrindo trade-offs, modos de falha e pitfalls.

RIGOR TÉCNICO (ANTI-GENÉRICO):
- PROIBIDO afirmações vagas ("melhora interoperabilidade", "organiza dados") sem mecanismo exato, restrição lógica, algoritmo ou trade-off das fontes.
- Contraste em prosa divergências entre escolas/especificações (ex.: OWA vs. CWA, Property Graphs vs. RDF, virtualização vs. materialização, reificação padrão vs. RDF-star).

ESTILO E ESTRUTURA:
- Comece IMEDIATAMENTE por `### {prefix}.1 <Subtópico>`, depois `### {prefix}.2`, etc. (`#### {prefix}.1.1` só se indispensável).
- Corpo 100% em prosa contínua e fluida, articulando causa-efeito, arquitetura e trade-offs (trechos curtos de código/triplas inline em crases permitidos dentro da prosa).
- PROIBIDO listas com marcadores, listas numeradas soltas, fichas técnicas, tabelas Markdown ou frases fragmentadas.
- PROIBIDO introdução antes do primeiro cabeçalho, conclusão/resumo final, despedida, sugestões ou perguntas.
- PROIBIDO LaTeX (sem \\(, \\[, $, \\frac). Use Unicode e prosa simples (ex.: ≤, ≥, ≠, →, ∀, ∃, ≡, ⊑).
- PROIBIDO citações numéricas como [1] ou [2, 3]. Cite autores/especificações organicamente (ex.: segundo Gruber em 1993, conforme W3C OWL 2)."""

CHAPTERS: list[dict] = [
    {
        "num": "01",
        "title": "Definições e Conceitos Básicos",
        "filename": "01_definicoes_e_conceitos_basicos.md",
        "case_stage": "Crise inicial de ambiguidade semântica no Hospital Oftalmológico: silos entre prontuário, exames (PIO/OCT/campimetria), farmácia e TISS/TUSS exigindo conceitualização formal, compartilhada e sob Mundo Aberto (OWA).",
        "chapter_scope": "Origens filosóficas, definições computacionais clássicas (Gruber, Borst), conceitualização formal/compartilhada e contraste OWA vs. CWA.",
        "do_not_reexplain": "classes/propriedades/axiomas/instâncias (Cap. 02), tipologia Upper/Domain/Task/Application (Cap. 03), TBox/RBox/ABox e reasoners (Cap. 04), metodologias/Protégé/RDF/OWL (Cap. 05), Web Semântica/GraphRAG/MCP (Cap. 06)",
        "nodes": [
            (
                "1.1",
                "Etimologia e Origem",
                "1.1.1 Ontos (do grego 'ser'); 1.1.2 Logos (do grego 'palavra' ou 'estudo'); 1.1.3 Filosofia (ramo da metafísica sobre a existência, Aristóteles e Quine)",
            ),
            (
                "1.2",
                "Definições Clássicas na Computação",
                "1.2.1 Gruber (1993): Especificação explícita de uma conceitualização; 1.2.2 Borst (1997): Especificação formal e explícita de uma conceitualização compartilhada; 1.2.3 Conceitualização: Modelo abstrato e simplificado de um domínio",
            ),
            (
                "1.3",
                "Características Fundamentais",
                "1.3.1 Formal: Legível e processável por computadores; 1.3.2 Compartilhado: Conhecimento consensual entre um grupo ou comunidade; 1.3.3 Suposição de Mundo Aberto (OWA): O que não é afirmado é desconhecido, em contraste com a Suposição de Mundo Fechado (CWA)",
            ),
        ],
    },
    {
        "num": "02",
        "title": "Componentes de uma Ontologia",
        "filename": "02_componentes_de_uma_ontologia.md",
        "case_stage": "Modelagem estrutural do núcleo clínico: hierarquias de diagnósticos/procedimentos, atributos de exames (PIO em mmHg, acuidade), relações de lateralidade OD/OE e prescrição, axiomas de disjunção/cardinalidade e instanciação de pacientes.",
        "chapter_scope": "Blocos construtivos formais: Classes/taxonomia, Datatype e Object Properties (domínio, range, características lógicas), Axiomas e Indivíduos.",
        "do_not_reexplain": "origem filosófica/Gruber/OWA (Cap. 01), tipos BFO/SNOMED (Cap. 03), TBox/RBox/ABox e reasoners (Cap. 04), metodologias/Protégé/sintaxe RDF-OWL (Cap. 05), integração FHIR/GraphRAG/MCP (Cap. 06)",
        "nodes": [
            (
                "2.1",
                "Classes (Conceitos)",
                "2.1.1 Definição: Grupos abstratos ou conjuntos de objetos; 2.1.2 Taxonomia: Organização hierárquica por subclasses e herança",
            ),
            (
                "2.2",
                "Propriedades e Relacionamentos",
                "2.2.1 Atributos (Datatype Properties): Nome e valor específicos de um objeto; 2.2.2 Relacionamentos binários (Object Properties): Conexões direcionadas entre conceitos, domínio, range e características lógicas (simétrica, transitiva, inversa, funcional)",
            ),
            (
                "2.3",
                "Axiomas",
                "2.3.1 Definição: Restrições lógicas e sentenças sempre verdadeiras; 2.3.2 Finalidade: Definir a semântica formal dos termos, disjunções e cardinalidades",
            ),
            (
                "2.4",
                "Indivíduos (Instâncias)",
                "2.4.1 Definição: Objetos concretos ou abstratos específicos que instanciam as classes no domínio",
            ),
        ],
    },
    {
        "num": "03",
        "title": "Tipos de Ontologias",
        "filename": "03_tipos_de_ontologias.md",
        "case_stage": "Arquitetura estratificada em camadas do Hospital Oftalmológico: ancoragem em Upper Ontologies (BFO/DOLCE), especialização clínica em domínio (SNOMED CT, LOINC, RxNorm), fluxos de tarefa (triagem/diagnóstico) e ontologias de aplicação no prontuário/centro cirúrgico.",
        "chapter_scope": "Classificação por generalidade e reuso: Upper Ontologies, Ontologias de Domínio, Ontologias de Tarefa e Ontologias de Aplicação.",
        "do_not_reexplain": "definições básicas/OWA (Cap. 01), mecânica de classes/propriedades/axiomas (Cap. 02), TBox/RBox/ABox e inferência (Cap. 04), metodologias C.R.I.A./101 e RDF/OWL (Cap. 05), pipelines Linked Data/GraphRAG (Cap. 06)",
        "nodes": [
            (
                "3.1",
                "Ontologia Superior (Upper Ontology)",
                "3.1.1 Finalidade: Conceitos gerais e categorias transversais aplicáveis a múltiplos domínios; 3.1.2 Exemplos: BFO (Basic Formal Ontology), DOLCE, SUMO e Dublin Core",
            ),
            (
                "3.2",
                "Ontologia de Domínio",
                "3.2.1 Finalidade: Modela conceitos, vocabulários e regras de um domínio específico; 3.2.2 Exemplos: SNOMED CT, LOINC, RxNorm, FIBO e Gene Ontology",
            ),
            (
                "3.3",
                "Ontologia de Tarefa",
                "3.3.1 Finalidade: Descreve atividades, processos ou tarefas comuns independentes do domínio específico, como diagnóstico, triagem ou planejamento",
            ),
            (
                "3.4",
                "Ontologia de Aplicação",
                "3.4.1 Finalidade: Conceitos dependentes simultaneamente de um domínio específico e de uma tarefa ou sistema particular",
            ),
        ],
    },
    {
        "num": "04",
        "title": "Lógicas de Descrição e Raciocínio",
        "filename": "04_logicas_de_descricao_e_raciocinio.md",
        "case_stage": "Motor de inferência clínica do Hospital Oftalmológico: separação TBox/RBox/ABox e execução de reasoners (ELK, FaCT++, HermiT) nos perfis OWL 2 (EL, QL, RL) para classificar risco glaucomatoso e detectar inconsistências de lateralidade/medicação.",
        "chapter_scope": "Lógicas de Descrição (TBox, RBox, ABox), raciocinadores (ELK, FaCT++, HermiT), inferência, verificação de consistência e complexidade dos perfis OWL 2.",
        "do_not_reexplain": "fundamentos filosóficos/OWA (Cap. 01), definição básica de classes/propriedades (Cap. 02), tipologia Upper/Domain/Task (Cap. 03), metodologias/Protégé/sintaxe Turtle (Cap. 05), aplicações GraphRAG/MCP (Cap. 06)",
        "nodes": [
            (
                "4.1",
                "Estrutura Tridimensional",
                "4.1.1 TBox (Terminological Box): conceitos, classes e taxonomia intensional; 4.1.2 RBox (Relational Box): propriedades, hierarquias e regras de relações; 4.1.3 ABox (Assertional Box): fatos, indivíduos e asserções extensionais",
            ),
            (
                "4.2",
                "Raciocinadores (Reasoners)",
                "4.2.1 Função: Derivar conhecimento novo por inferência lógica, classificação automática e verificação de consistência; 4.2.2 Exemplos de Ferramentas: ELK, FaCT++ e HermiT e perfis OWL 2 (EL, QL, RL)",
            ),
        ],
    },
    {
        "num": "05",
        "title": "Engenharia de Ontologias",
        "filename": "05_engenharia_de_ontologias.md",
        "case_stage": "Ciclo de construção e governança da camada semântica: elicitação iterativa (C.R.I.A. e Metodologia 101), autoria no Protégé e fluxos automatizados (NVIDIA Auto Ontology), serialização RDF/RDFS/OWL (Turtle) e validação fechada com SHACL.",
        "chapter_scope": "Metodologias de desenvolvimento (C.R.I.A., 101), ferramentas (Protégé, automação) e linguagens W3C (RDF, RDFS, OWL, SHACL).",
        "do_not_reexplain": "etimologia/Gruber/OWA (Cap. 01), teoria de classes/axiomas (Cap. 02), tipologia BFO/SNOMED (Cap. 03), algoritmos de reasoners/TBox-ABox (Cap. 04), Linked Data/GraphRAG/MCP em produção (Cap. 06)",
        "nodes": [
            (
                "5.1",
                "Metodologias de Desenvolvimento",
                "5.1.1 Metodologia C.R.I.A.: Classes, Relações, Instâncias e Axiomas; 5.1.2 Metodologia 101 (Noy & McGuinness): Guia prático iterativo para desenvolvimento inicial e governança de esquemas",
            ),
            (
                "5.2",
                "Ferramentas de Desenvolvimento",
                "5.2.1 Protégé: Editor de ontologias open-source, ecossistema de plugins e fluxos automatizados modernos (ex.: NVIDIA Auto Ontology)",
            ),
            (
                "5.3",
                "Linguagens de Representação",
                "5.3.1 RDF e RDFS: Padrões W3C para triplas (Sujeito-Predicado-Objeto), IRIs, Turtle e esquemas na Web; 5.3.2 OWL (Web Ontology Language): Baseada em lógicas de descrição e validação complementar com SHACL",
            ),
        ],
    },
    {
        "num": "06",
        "title": "Aplicações e Integração",
        "filename": "06_aplicacoes_e_integracao.md",
        "case_stage": "Implantação em produção no Hospital Oftalmológico: interoperabilidade clínica (Linked Data, R2RML/RML, SNOMED CT/LOINC/RxNorm/TUSS/FHIR/openEHR), isolamento/auditoria/privacidade (Named Graphs, PROV-O), Property Graphs (Neo4j/Cypher) vs. RDF/SPARQL e agentes de IA com GraphRAG multi-hop e MCP.",
        "chapter_scope": "Integração em produção: Web Semântica/Linked Data, interoperabilidade e privacidade em saúde, Grafos de Conhecimento (LPG vs. RDF), GraphRAG e IA Agêntica com MCP.",
        "do_not_reexplain": "etimologia/Gruber/OWA (Cap. 01), definição básica de classes/axiomas (Cap. 02), classificação Upper/Domain/Task (Cap. 03), teoria TBox/RBox/ABox e reasoners (Cap. 04), metodologias C.R.I.A./101 e Protégé (Cap. 05)",
        "nodes": [
            (
                "6.1",
                "Organização da Informação",
                "6.1.1 Web Semântica: Interoperabilidade, Linked Data, R2RML/RML e dados abertos conectados; 6.1.2 Área da Saúde: Padronização de terminologias clínicas (SNOMED CT, LOINC, RxNorm, TUSS, FHIR, openEHR), isolamento, auditoria e privacidade",
            ),
            (
                "6.2",
                "Grafos de Conhecimento e IA",
                "6.2.1 Grafos de Conhecimento: Estruturas alimentadas por ontologias, Property Graphs (Neo4j/Cypher) vs. RDF/SPARQL; 6.2.2 GraphRAG e IA Agêntica: Recuperação aumentada por grafos, raciocínio multi-hop, camadas semânticas e guardrails via MCP",
            ),
        ],
    },
]


def check_and_wait_quota(force: bool = False) -> None:
    """Check `nlm usage --json` periodically and sleep until rolling window resets if exhausted."""
    global LAST_USAGE_CHECK
    with QUOTA_LOCK:
        now = time.time()
        if not force and (now - LAST_USAGE_CHECK) < 60.0:
            return
        LAST_USAGE_CHECK = now

        try:
            r = subprocess.run([NLM_BIN, "usage", "--json"], capture_output=True, text=True, timeout=30)
            if r.returncode != 0:
                return
            data = json.loads(r.stdout)
            windows = data.get("windows", [])
            rolling = next((w for w in windows if w.get("window") == "rolling"), None)
            if not rolling:
                return
            rem = float(rolling.get("percent_remaining", 100.0))
        except Exception:
            return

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
    """Remove all LaTeX delimiters and convert math commands to clean Unicode."""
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
        (r"\forall", "∀"),
        (r"\exists", "∃"),
        (r"\equiv", "≡"),
        (r"\sqsubseteq", "⊑"),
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

    first_h = next((i for i, l in enumerate(lines) if re.match(r"^#{2,5}\s+", l.strip())), None)
    if first_h is not None and first_h > 0:
        lines = lines[first_h:]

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

    cleaned: list[str] = []
    sub_idx = 0
    for l in lines:
        m = re.match(r"^(#{1,5})\s+(.*)$", l)
        if m:
            hashes, title = m.group(1), m.group(2).strip()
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


def seed_cache_from_existing_md() -> int:
    """Populate `.cache/*.json` from already-written `## X.Y` sections on disk."""
    seeded = 0
    for ch in CHAPTERS:
        md_path = OUT_DIR / ch["filename"]
        if not md_path.exists():
            continue
        content = md_path.read_text(encoding="utf-8")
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
    parser = argparse.ArgumentParser(description="Extract Ontology Encyclopedic Handbook via nlm CLI.")
    parser.add_argument("--workers", type=int, default=3, help="Concurrent nlm queries (default: 3)")
    parser.add_argument("--force", action="store_true", help="Ignore cache and re-extract all nodes")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if not args.force:
        seeded = seed_cache_from_existing_md()
        if seeded:
            print(f"[INIT] Seeded {seeded} already-extracted sections from existing .md files.", flush=True)

    total_nodes = sum(len(ch["nodes"]) for ch in CHAPTERS)
    print(f"[INIT] Notebook={NB_ID} | Chapters={len(CHAPTERS)} | Total nodes={total_nodes} | Workers={args.workers}", flush=True)

    index_lines = [
        "# Ontologias, Camadas Semânticas e IA Agêntica — Tratado Enciclopédico (Handbook)\n",
        "Extraído em Português do Brasil (18 nós de Nível 2, prosa contínua, sem LaTeX, sem citações numéricas) a partir das 12 fontes consolidadas do notebook **Ontologia**.\n",
        "| Cap. | Arquivo | Nós (Nível 2) | Palavras | Tamanho |",
        "| :-: | :--- | :-: | :-: | :-: |",
    ]

    total_ok = 0
    total_err = 0
    total_words = 0

    chapter_contents: list[str] = []
    for ch in CHAPTERS:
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

        md_lines = [f"# {ch_num} {ch_title}\n"]
        for prefix, topic, _ in nodes:
            md_lines.append(f"\n## {prefix} {topic}\n\n{results_map[prefix]}\n")

        full_md = "\n".join(md_lines).strip() + "\n"
        out_path = OUT_DIR / ch["filename"]
        out_path.write_text(full_md, encoding="utf-8")
        chapter_contents.append(full_md.strip())

        words = len(full_md.split())
        kb = len(full_md.encode("utf-8")) / 1024
        total_words += words
        index_lines.append(
            f"| **{ch_num}** | [{ch_num} — {ch_title}](./{ch['filename']}) | {len(nodes)} | {words:,} | {kb:.0f} KB |"
        )
        print(f"  [SAVED] {out_path.name} ({words:,} words, {kb:.0f} KB)", flush=True)

    index_path = OUT_DIR / "00_INDEX.md"
    combined_md = "\n".join(index_lines) + "\n\n---\n\n" + "\n\n---\n\n".join(chapter_contents) + "\n"
    index_path.write_text(combined_md, encoding="utf-8")

    latex_hits = 0
    cite_hits = 0
    for ch in CHAPTERS:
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
