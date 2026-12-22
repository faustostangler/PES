#!/usr/bin/env python3
"""Standalone CLI extractor for exhaustive knowledge mining of the Visual Optics & Refraction Handbook (PT-BR).

Two-layer NotebookLM prompt architecture aligned with the Strabismus handbook model
(Stage 1: Exhaustive Source Extraction prior to editorial rewriting):
- Layer 1 (`nlm chat configure --goal custom --response-length longer`, max 10,000 chars):
  Persists static treatise governance in NotebookLM's notebook-level system instructions:
  `GLOBAL_SPINE` (5 Acts across 16 chapters generated from `CHAPTER_META` SSOT + anti-repetitive-example
  contextualization rule), full 16-chapter `SSOT_MAP` (canonical concept ownership including Physical/Geometric Optics
  Caps. 01–03 vs. Clinical/Dispensing Caps. 06–07 & 10, Propaedeutics Cap. 06 vs. Prescription/
  Pediatrics Caps. 07–09, untouchable HBO Atropine authorial protocol in Cap. 09, Brazilian
  Regulatory/Visual-Fitness gap honesty in Cap. 14, Historical/Obsolete Quarantine in Cap. 15,
  and Integrative Appendix in Cap. 16), exhaustive factual mining rigor, and continuous prose.
- Layer 2 (per-query `PROMPT_TEMPLATE`, compact <= 3,200 chars):
  Carries compact `spine_context` (current Act + previous/current/next chapter, avoiding Layer-1
  `GLOBAL_SPINE` duplication), the chapter's specific `thematic_context`, exact parent trail,
  native heading depth (`##` L2, `###` L3, `####` L4, `#####` L5), local neighborhood (`prev`,
  `next`, `sibling_groups`, `sibling_leaves`), `do_not_reexplain`, balanced leaf budget, and
  dedicated task modes (HBO atropine, myopia synthesis, numerical tables/tolerances, Brazilian
  regulatory guard, Cap. 15 legacy quarantine, HBO analogy mode, and domain-tailored clinical/
  optical/regulatory/historical case modes).
- Recursive depth-aware slicing (`handbook/indice-v4.json`: 16 chapters, heterogeneous L2/L3/L4/L5
  depth with mixed-depth parents, canonical positional numbering resistant to merge collisions):
  Preserves exact pre-order interleaving, partitions theory vs. didactic case vs. HBO analogy runs,
  groups contiguous same-depth leaves (1–4 per query, auto-splitting 5+ into balanced batches of
  2–3), applies semantic slices (`9.6.1`), and enforces fail-fast rule validation.
- Consolidates all chapter outputs into `handbook/<num>_<slug>.md` + `handbook/00_INDEX.md`,
  with post-assembly exact-depth (`L2`–`L5`) leaf-coverage audit and fail-fast on invalid requests.

Usage:
    python3 extract_refraction_nlm_handbook.py --dry-run
    python3 extract_refraction_nlm_handbook.py --show-system-prompt
    python3 extract_refraction_nlm_handbook.py --show-prompt 9.6.1__b2
    python3 extract_refraction_nlm_handbook.py --task 9.4              # single-task smoke test
    python3 extract_refraction_nlm_handbook.py --chapters 1-2 --workers 3
    python3 extract_refraction_nlm_handbook.py --workers 3
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any

NB_ID = "13750025-040b-4d3c-9722-7266047d7766"
BASE_DIR = Path("/home/stangler/gamer_d/Fausto Stangler/Documentos/Python/PES/playground/refraction_handbook")
OUT_DIR = BASE_DIR / "handbook"
MIND_MAP_FILE = OUT_DIR / "indice-v4.json"
CACHE_DIR = OUT_DIR / ".cache"
NLM_BIN = shutil.which("nlm") or os.path.expanduser("~/.local/bin/nlm")

QUOTA_LOCK = threading.Lock()
LAST_USAGE_CHECK = 0.0

INTERNAL_NUM_RE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.*)$")
LEAF_DOTTED_NUM_RE = re.compile(r"^(\d+\.\d+(?:\.\d+)*)\.?\s+(.*)$")
CASE_LEAF_RE = re.compile(r"^(?:casos?(?:\s|:)|exemplos?\s+históricos?\b)", re.I)
ANALOGY_LEAF_RE = re.compile(r"^analogias?\s+hbo\b", re.I)
MAX_SYSTEM_PROMPT_CHARS = 9500
MAX_QUERY_PROMPT_CHARS = 3200

# Smart slicing configuration to prevent response-budget compression:
CUSTOM_LEAF_SLICES: dict[str, tuple[int, ...]] = {
    # Semantic alignment (prevent automatic (2,1) / (2,2,1) from splitting paired topics)
    "1.1.3": (2, 1, 1),    # (ERG+EOG); (PEV); (visual field topography isolated)
    "2.3.1": (1, 2, 2),    # (laser architecture); (thermal+excimer); (plasma+PDT)
    "6.1__g2": (1, 2, 2),  # (dynamic retinoscopy); (autorefractor+pitfalls); (kerato/topo+pitfalls)
    "6.3": (1, 2, 2),      # (indications/technique); (cyclopentolate+tropicamide); (atropine+phenylephrine)
    "9.8": (1, 2, 2),      # (META-PM/staphyloma); (PSR+glaucoma); (MTM+myopic CNV)
    "12.2.2": (1, 2),      # (SMILE/KLEx isolated); (AK/LRI + CK/Kamra)
    "13.3": (1, 2),        # (telescopes isolated); (filters/AVD + school adaptation)
    # Anti-compression on very dense leaves / large normative tables
    "8.2.1": (1, 1),       # (isoametropias <4y AAO vs SBOP); (anisometropias)
    "11.2": (2, 1, 1),     # (soft+RGP); (keratoconus/scleral/hybrid/post-sx); (presbyopia+Ortho-K)
    "12.4.5": (1, 1, 1),   # (post-LVC); (toric/posterior astigmatism); (sulcus/piggyback/silicone)
    "14.5.2": (1, 1),      # (RBAC 67 VA by class); (correction/post-sx/color/monocular/phorias)
}
DEFAULT_MAX_LEAVES_PER_QUERY = 2
MAX_SINGLE_CASE_LEAVES = 2  # didactic case leaves batched up to 2/query
MAX_ANALOGY_LEAVES = 3      # atomic HBO analogy leaves batched up to 3/query

HBO_ATROPINE_LEAVES: frozenset[str] = frozenset({"9.4.3", "9.6.1.3", "9.6.1.4"})
MYOPIA_SYNTHESIS_LEAVES: frozenset[str] = frozenset({"9.6.1.5", "9.7.3.3"})
NUMERIC_TABLE_GROUPS: frozenset[str] = frozenset(
    {
        "1.2.1",   # correspondência das 6 grandezas radiométricas e fotométricas (SI)
        "1.4.4",   # escalas equivalentes Snellen/MAR/logMAR/decimal
        "4.3.2",   # valores normativos de Morgan e Scheiman & Wick
        "7.3.1",   # tabela etária de reserva acomodativa × distância (50/33/25 cm)
        "8.1.4.2", # esquemas cicloplégicos pediátricos comparados (AAO/CEHJ/SBOP)
        "8.2.1",   # limiares dióptricos pediátricos <4a (AAO 2026 vs. SBOP/CBO 2016)
        "8.3.2",   # critérios diagnósticos de ambliopia (AAO 2022 Tabela 1)
        "8.4",     # rastreio por instrumentos e critérios numéricos AAPOS 2021 (8.4.2)
        "9.7.3",   # ranking numérico NMA axial 1 ano (Schmidt 2025 — 74 ECRs)
        "10.1.2",  # tabela comparativa de materiais ópticos (CR-39, Trivex, poli, alto índice / Abbe)
        "10.6.1",  # normas ISO e tolerâncias ópticas (OMS 2025 / ANSI Z80.1 / BS EN ISO)
        "12.1.1",  # matriz de risco ectasia, RSB, Randleman (2008) e Chamon & Schor (2003)
        "12.4.3",  # arquitetura e métricas das fórmulas contemporâneas de LIO
        "12.4.4",  # evidência comparativa e estratificação em olhos extremos
        "14.5.2",  # requisitos oftalmológicos comparados RBAC 67 por classe
    }
)

REQUIRED_CHAPTER_META_KEYS: tuple[str, ...] = (
    "act",
    "short_label",
    "filename",
    "thematic_context",
    "do_not_reexplain",
)

CHAPTER_META: dict[str, dict[str, str]] = {
    "01": {
        "act": "Ato I",
        "short_label": "Psicofísica/Fotometria/Cores/AV",
        "filename": "01_fundamentos_da_visao_e_psicofisica.md",
        "thematic_context": "Psicofísica visual, fotometria, colorimetria e sala de optotipos: resolução espaço-temporal, ERG/PVE, grandezas fotométricas, contraste, CIE XYZ/visão cromática e escalas Snellen/ETDRS/M/Jaeger.",
        "do_not_reexplain": "lasers (Cap. 02), óptica geométrica (Cap. 03), binocularidade (Cap. 04), triagem infantil (Cap. 08), baixa visão (Cap. 13), legado (Cap. 15)",
    },
    "02": {
        "act": "Ato I",
        "short_label": "Física/Ondulatória/Lasers",
        "filename": "02_fisica_da_luz_e_lasers.md",
        "thematic_context": "Bancada de física óptica e fotobiologia: fótons, espectro eletromagnético, fontes luminosas/fototransdução, difração/interferência/polarização/espalhamento, lasers oftálmicos e light hazards.",
        "do_not_reexplain": "optotipos (Cap. 01), dioptros/lentes (Cap. 03), RLRL clínica na miopia (Cap. 09), revestimentos de óculos (Cap. 10), cirurgia refrativa (Cap. 12)",
    },
    "03": {
        "act": "Ato I",
        "short_label": "Óptica Geométrica/Aberrações",
        "filename": "03_optica_geometrica_e_aberracoes.md",
        "thematic_context": "Bancada de óptica geométrica e frente de onda: reflexão, Snell, Abbe, prismas/Prentice, dioptros, lentes finas/espessas/Gullstrand, Sturm/transposição, distância vértice, SM/telescópios e Zernike/PSF/MTF.",
        "do_not_reexplain": "psicofísica (Cap. 01), lasers (Cap. 02), anatomia ocular (Cap. 04), JCC subjetivo (Cap. 06), montagem comercial (Cap. 10), baixa visão clínica (Cap. 13)",
    },
    "04": {
        "act": "Ato II",
        "short_label": "Óptica Fisiológica/Acomodação/Binocular/DES",
        "filename": "04_optica_fisiologica_binocular_e_des.md",
        "thematic_context": "Óptica fisiológica, binocularidade não estrábica e ergonomia digital: Gullstrand/eixos, acomodação (Duane/Hofstetter/lag), AC-A/Morgan, Duane-White-Wick/CITT, Sheard/Percival/Mallett/slab-off, diplopia e DES/TFOS.",
        "do_not_reexplain": "geometria elementar (Cap. 03), nosologia de ametropias (Cap. 05), retinoscopia/cicloplegia (Cap. 06), prescrição adulta (Cap. 07), filtro azul comercial (Cap. 10)",
    },
    "05": {
        "act": "Ato II",
        "short_label": "Ametropias/Aniseiconia",
        "filename": "05_erros_refrativos_e_aniseiconia.md",
        "thematic_context": "Nosologia refrativa: emetropização, história natural, miopia, hipermetropia, astigmatismo/Javal/vetores, anisometropia, aniseiconia/Lei de Knapp e diagnóstico diferencial de astenopia/cefaleias.",
        "do_not_reexplain": "geometria de Sturm/SM (Cap. 03), vergências/DES (Cap. 04), propedêutica (Cap. 06), prescrição adulta (Cap. 07), ambliopia/PEDIG (Cap. 08), controle de miopia (Cap. 09)",
    },
    "06": {
        "act": "Ato III",
        "short_label": "Propedêutica/Cicloplegia",
        "filename": "06_propedeutica_refratometrica_e_cicloplegia.md",
        "thematic_context": "Consultório propedêutico e farmacologia diagnóstica: retinoscopia estática/dinâmica, autorrefração, ceratometria/topografia/tomografia/biometria, subjetiva em dois passos/JCC/bicromático/balanço, cicloplegia e instrumentos.",
        "do_not_reexplain": "Zernike puro (Cap. 03), Morgan/acomodação (Cap. 04), prescrição adulta (Cap. 07), esquemas pediátricos (Cap. 08), atropina miopia (Cap. 09), cálculo de LIO (Cap. 12)",
    },
    "07": {
        "act": "Ato III",
        "short_label": "Prescrição Adulto/Presbiopia",
        "filename": "07_prescricao_adultos_e_presbiopia.md",
        "thematic_context": "Ambulatório de prescrição do adulto e presbiopia: princípios clínicos, receita/DP-DNP, miopia/hipermetropia/astigmatismo adultos, presbiopia/adições/altas ametropias, situações especiais e insatisfação.",
        "do_not_reexplain": "execução de JCC/retinoscopia (Cap. 06), pediatria/ambliopia (Cap. 08), controle de miopia (Cap. 09), materiais/tolerâncias laboratoriais (Cap. 10), comunicação/erro médico (Cap. 16)",
    },
    "08": {
        "act": "Ato III",
        "short_label": "Pediatria/Ambliopia/Rastreio",
        "filename": "08_pediatria_ambliopia_e_rastreio.md",
        "thematic_context": "Oftalmopediatria refrativa, ambliopia baseada em evidências e rastreio escolar: exame por idade, Brückner, cicloplegia infantil, limiares AAO/SBOP/CEHJ, PEDIG ATS 1–20, OMS/AAPOS, deficiência visual evitável e diretrizes/evidências (PECI/Olhar Brasil).",
        "do_not_reexplain": "cicloplegia geral do adulto (Cap. 06), prescrição adulta (Cap. 07), controle de miopia (Cap. 09), baixa visão (Cap. 13), legislação brasileira (Cap. 14)",
    },
    "09": {
        "act": "Ato III",
        "short_label": "Controle de Miopia/Patológica",
        "filename": "09_controle_de_miopia_e_miopia_patologica.md",
        "thematic_context": "Controle de miopia e retina miópica: IMI/OMS/Flitcroft, luz/Brennan, IMI 2025/SBOP-SOBLEC/HBO, DIMS/HAL/CARE/DOT, LC/Ortho-K, atropina (HBO + ATOM2/LAMP/CHAMP), RLRL, terapia combinada/Schmidt 2025 e META-PM.",
        "do_not_reexplain": "física básica de luz (Cap. 02), miopia simples (Cap. 05), prescrição adulta (Cap. 07), ambliopia/rastreio (Cap. 08), cirurgia refrativa/fácica (Cap. 12)",
    },
    "10": {
        "act": "Ato IV",
        "short_label": "Lentes/Montagem/Tolerâncias",
        "filename": "10_lentes_oftalmicas_montagem_e_qualidade.md",
        "thematic_context": "Laboratório óptico e qualidade: materiais (CR-39/Trivex/poli/alto índice/Abbe), desenhos VS/bifocal/PAL/free-form, tratamentos/filtro azul (Cochrane 2023), armações, montagem, ISO/OMS 2025/ANSI e lensometria.",
        "do_not_reexplain": "derivação de Prentice/Abbe/SM (Cap. 03), DES clínico (Cap. 04), prescrição de grau (Cap. 07), lentes de miopia (Cap. 09), legislação sanitária brasileira (Cap. 14)",
    },
    "11": {
        "act": "Ato IV",
        "short_label": "LC",
        "filename": "11_lentes_de_contato.md",
        "thematic_context": "Contatologia clínica: óptica no plano corneano, demandas acomodativo-vergenciais, lente lacrimal (SAM/FAP), astigmatismo residual, materiais (Dk/t), gelatinosas/RGP/híbridas/esclerais, ceratocone, manutenção e complicações.",
        "do_not_reexplain": "distância vértice geral (Cap. 03), topografia básica (Cap. 06), LC para miopia (Cap. 09), cirurgia de ectasias (Cap. 12), marco jurídico CFM/STF (Cap. 14)",
    },
    "12": {
        "act": "Ato IV",
        "short_label": "Cirurgia Refrativa/Biometria LIO",
        "filename": "12_cirurgia_refrativa_e_biometria_lio.md",
        "thematic_context": "Cirurgia refrativa e biometria moderna de LIO: ectasia/CXL/ICRS, PRK/LASIK/SMILE, pIOL/RLE, biometria óptica/US, fórmulas modernas (BUII, EVO 2.0, Kane, Hill-RBF 3.0, PEARL-DGS, K6/Olsen/Hoffer QST) e pós-refrativa/tóricas.",
        "do_not_reexplain": "física de lasers (Cap. 02), ceratometria básica (Cap. 06), retina miópica (Cap. 09), LC em ceratocone (Cap. 11), SRK I/II históricas (Cap. 15)",
    },
    "13": {
        "act": "Ato IV",
        "short_label": "Baixa Visão/Reabilitação/O&M",
        "filename": "13_baixa_visao_e_reabilitacao.md",
        "thematic_context": "Baixa visão e reabilitação multiprofissional: definições OMS/CID/cegueira legal, avaliação funcional, ampliação (Kestenbaum/esferoprismáticos/lupas/CCTV), telescópios, filtros, adaptação escolar e O&M.",
        "do_not_reexplain": "psicofísica de optotipos (Cap. 01), óptica pura de telescópios (Cap. 03), ambliopia pediátrica (Cap. 08), enquadramento jurídico Lei 14.126/2021 (Cap. 14)",
    },
    "14": {
        "act": "Ato V",
        "short_label": "Legislação/Ética/Aptidão",
        "filename": "14_legislacao_etica_e_aptidao_visual.md",
        "thematic_context": "Direito médico, vigilância sanitária e aptidão visual no Brasil: Decretos 1932/34, Ato Médico, STF ADPF 131, CFM/CRM, RS/POA (Lei RS 16.564/2026), CTB/Lei 15.428/2026/CONTRAN 927, RBAC 67, Lei 14.126/2021 e NR-07.",
        "do_not_reexplain": "parâmetros ópticos de lentes (Cap. 10), clínica de baixa visão (Cap. 13), normas revogadas e regulamentos históricos de 1911 (Cap. 15)",
    },
    "15": {
        "act": "Ato V",
        "short_label": "Legado 1886–1911/Superado",
        "filename": "15_legado_historico_e_normas_revogadas.md",
        "thematic_context": "Quarentena histórica (1886–1911): tratados clássicos (Landolt, Morton, Parsons, Thorington, Parker, Souter, Scott), polegadas, esquiascopia primitiva, fármacos/condutas refutadas, cirurgias/fórmulas antigas e normas revogadas.",
        "do_not_reexplain": "condutas ou normas vigentes como recomendação atual (apenas contraste histórico breve remetendo aos Caps. 01–14)",
    },
    "16": {
        "act": "Ato V",
        "short_label": "Apêndice: Comunicação/Erro Médico",
        "filename": "16_apendice_comunicacao_e_erro_medico.md",
        "thematic_context": "Apêndice prático integrador: comunicação clínica transversal, posicionamento e eficiência no consultório (HBO X02–X03) e erro médico na refração e prescrição.",
        "do_not_reexplain": "derivações teóricas e fórmulas (Caps. 03/12/13), armadilhas de vértice/autorrefrator/ceratômetro/montagem/insatisfação (Caps. 03/06/07/10), casos clínicos (Caps. 03–15) e analogias temáticas já alocadas nos Capítulos 01–14",
    },
}


def build_global_spine(meta: dict[str, dict[str, str]]) -> str:
    """Derive the 5-Act GLOBAL_SPINE string directly from CHAPTER_META (SSOT)."""
    acts: dict[str, list[str]] = {}
    for ch_num, info in sorted(meta.items()):
        acts.setdefault(info["act"], []).append(f"{ch_num} {info['short_label']}")
    return " → ".join(f"{act} ({' → '.join(items)})" for act, items in acts.items()) + "."


def build_chapter_spine_context(ch_num: str, meta: dict[str, dict[str, str]]) -> str:
    """Build compact Layer-2 position context (current Act + adjacent chapters) without duplicating GLOBAL_SPINE."""
    ordered_nums = sorted(meta.keys())
    pos = ordered_nums.index(ch_num)
    cur = meta[ch_num]
    prev_label = f"{ordered_nums[pos - 1]} {meta[ordered_nums[pos - 1]]['short_label']}" if pos > 0 else "início"
    next_label = (
        f"{ordered_nums[pos + 1]} {meta[ordered_nums[pos + 1]]['short_label']}"
        if pos + 1 < len(ordered_nums)
        else "fim"
    )
    return f"{cur['act']} | ant={prev_label} | atual={ch_num} {cur['short_label']} | prox={next_label}"


GLOBAL_SPINE = build_global_spine(CHAPTER_META)

SSOT_MAP = (
    "Cap. 01: psicofísica visual, resolução espaço-temporal, fotometria/radiometria, adaptação luminosa, sensibilidade ao contraste, visão cromática/colorimetria, acuidade visual, optotipos e sistemas de notação; "
    "Cap. 02: natureza quântica, espectro eletromagnético, fontes de luz, fototransdução, difração/interferência/polarização/espalhamento, lasers oftálmicos e riscos luminosos (light hazards); "
    "Cap. 03: óptica geométrica, reflexão/refração plana, prismas e regra de Prentice, dioptros curvos, lentes finas/espessas/Gullstrand, conoide de Sturm/transposição, distância vértice, magnificação (SM/telescópios) e aberrações/frente de onda; "
    "Cap. 04: anatomia óptica ocular/modelos esquemáticos/eixos, fisiologia e tolerância acomodativa, convergência/AC-A/normas de Morgan/confiabilidade, distúrbios binoculares e acomodativos não estrábicos (Duane-White-Wick/CITT), critérios prismáticos (Sheard/Percival/Mallett/slab-off), diplopia e fadiga ocular digital (DES/TFOS); "
    "Cap. 05: emetropização, história natural, ametropias esféricas e astigmáticas, anisometropia, aniseiconia/Lei de Knapp e astenopia/cefaleias oculares; "
    "Cap. 06: caixa de ferramentas propedêutica (retinoscopia estática/dinâmica, autorrefração, ceratometria/topografia/tomografia/biometria, subjetiva em dois passos/cercamento 2:1/JCC/bicromático/balanço binocular, farmacologia cicloplégica/midriática e instrumentação); "
    "Cap. 07: prescrição clínica em adultos (princípios, receita médica, miopia/hipermetropia/astigmatismo), presbiopia/adições/altas ametropias, situações especiais e resolução de insatisfação; "
    "Cap. 08: oftalmopediatria refrativa (exame por faixa etária, cicloplegia infantil), limiares AAO/SBOP/CEHJ, ambliopia (PEDIG ATS 1–20), rastreio populacional (OMS/AAPOS), deficiência visual evitável e diretrizes/evidências (PECI, Olhar Brasil, coortes/ensaios); "
    "Cap. 09: controle de miopia (IMI/OMS/CID-11, alta miopia infantil Flitcroft, patogênese/luz/Brennan, paradigma assistencial IMI 2025/SBOP-SOBLEC 2024/protocolo autoral HBO, lentes DIMS/HAL/CARE/DOT, LC/Ortho-K, atropina 0,005%–0,05% com posição HBO preservada e síntese ATOM2/LAMP/CHAMP, RLRL, terapias combinadas/NMA Schmidt 2025) e miopia patológica (META-PM/PSR/glaucoma/MTM/NVC); "
    "Cap. 10: lentes oftálmicas (materiais/Abbe, desenhos VS/bifocal/progressiva/free-form, tratamentos/filtro azul Cochrane 2023), armações, manufatura/montagem, padrões/tolerâncias (ISO/OMS 2025/ANSI Z80.1/BS EN ISO), óculos prontos e conferência/lensometria; "
    "Cap. 11: lentes de contato (óptica aplicada, lente lacrimal/SAM-FAP, materiais, adaptação gelatinosa/RGP/híbrida/escleral, ceratocone, manutenção e complicações); "
    "Cap. 12: cirurgia refrativa corneana (pré-operatório/ectasia/CXL/ICRS, excimer/SMILE/complicações), cirurgia intraocular (pIOL/RLE) e biometria/cálculo de LIO moderno (BUII, EVO 2.0, Kane, Hill-RBF 3.0, PEARL-DGS, pós-refrativa/tóricas/piggyback); "
    "Cap. 13: baixa visão (definições funcionais/OMS/cegueira legal), ampliação planejada (Kestenbaum/lupas/CCTV), telescópios/filtros/adaptação escolar e orientação e mobilidade (O&M); "
    "Cap. 14: legislação brasileira, exercício profissional/STF ADPF 131, ética CFM/CRM, vigilância sanitária RS/POA (Lei RS 16.564/2026), aptidão visual veicular (CTB/Lei 15.428/2026/CONTRAN 927), aeronáutica (RBAC 67), visão monocular (Lei 14.126/2021) e saúde ocupacional (NR-07/PCMSO); "
    "Cap. 15: quarentena histórica (tratados clássicos 1886–1911, metrologia em polegadas, instrumentos/fármacos/condutas obsoletas, normas revogadas ou superadas — sempre como valor documental, nunca recomendação clínica vigente); "
    "Cap. 16: apêndice integrador (comunicação clínica transversal/posicionamento/economia informacional HBO X02–X03 e erro médico na refração e prescrição)."
)

# LAYER 1: Persistent NotebookLM custom system instructions (`nlm chat configure --goal custom --response-length longer`)
SYSTEM_PROMPT = f"""Você atua como motor de EXTRAÇÃO EXAUSTIVA DE CONTEÚDO das fontes deste caderno para construir a base factual de um tratado enciclopédico brasileiro em Refração e Óptica Ocular (PT-BR, padrão CBO Refratometria Ocular / AAO BCSC Section 3 Clinical Optics / IMI / SBOP-SOBLEC / curso HBO). O material extraído será reescrito editorialmente depois; priorize completude máxima das informações das fontes, rigor técnico/óptico/quantitativo/clínico/jurídico, rastreabilidade por folha e disciplina territorial entre capítulos.

ESPINHA DORSAL ÚNICA DA OBRA E CONTEXTUALIZAÇÃO TEMÁTICA (ANTI-REPETIÇÃO DE EXEMPLOS):
- Progressão da obra: {GLOBAL_SPINE}
- REGRA CRÍTICA DE VARIEDADE E CONTEXTO: NUNCA recicle o mesmo exemplo genérico ao longo do tratado. Ancore exemplos, equações e casos concretos na unidade temática informada em cada consulta (psicofísica/optotipos Cap. 01, física/lasers Cap. 02, óptica geométrica Cap. 03, óptica fisiológica/binocular/DES Cap. 04, nosologia refrativa Cap. 05, bancada propedêutica Cap. 06, prescrição adulta Cap. 07, pediatria/ambliopia Cap. 08, controle de miopia/retina miópica Cap. 09, laboratório/tolerâncias Cap. 10, contatologia Cap. 11, cirurgia refrativa/biometria LIO Cap. 12, baixa visão/O&M Cap. 13, normas brasileiras Cap. 14, historiografia 1886–1911 Cap. 15, comunicação/QA Cap. 16), priorizando exemplos reais das fontes.

MAPA DE PROPRIEDADE CANÔNICA (SSOT — DISCIPLINA TERRITORIAL):
- {SSOT_MAP}
- ÓPTICA FÍSICA/GEOMÉTRICA (CAPS. 01–03) VS. CLÍNICA/DISPENSAÇÃO (CAPS. 06–07, 10): Derivações de Snell, Prentice, Gullstrand, distância vértice, SM e Zernike pertencem aos Caps. 01–03; nos capítulos clínicos e de lentes, aplique com remissão breve sem rederivar.
- PROPEDÊUTICA/CICLOPLEGIA (CAP. 06) VS. PRESCRIÇÃO/PEDIATRIA (CAPS. 07–09): Técnica instrumental passo a passo e farmacologia cicloplégica básica pertencem ao Cap. 06; nos Caps. 07–09, foque em limiares decisórios, prescrição e protocolos específicos.
- PROTOCOLO HBO NA ATROPINA (CAP. 09: 9.4.3, 9.6.1.3, 9.6.1.4): Preserve a posição do curso do Hospital Banco de Olhos (aula 44a+b: atropina 0,01% ou 0,015%, 1 gota/noite até ~20–21 anos, progressão ≥ 0,50 D/ano ou comprimento axial ≥ 26 mm, prescrição magistral obrigatória e termo de consentimento) como referência própria complementada por SBOP/SOBLEC 2024, IMI 2025 e ensaios (ATOM2, LAMP, CHAMP).
- QUARENTENA HISTÓRICA / LEGADO (CAP. 15): Nenhum fármaco, limiar, técnica ou norma superada (tratados 1886–1911, atropina refrativa prolongada, homatropina-cocaína, subcorreção miópica, SRK I/II, RK, Olhar Brasil binocular, ANSI Z80.1-2015, Risco I do varejo óptico no RS pré-Lei 16.564/2026) pode aparecer como recomendação vigente nos Caps. 01–14; no Cap. 15, trate exclusivamente sob viés histórico/documental declarando a superação atual.
- HONESTIDADE DE LACUNAS NORMATIVAS (CAPS. 10 E 14): Nunca invente dados ausentes nas fontes do caderno (como ISO/ABNT).

EXAUSTIVIDADE FACTUAL E RIGOR TÉCNICO:
- Use ESTRITAMENTE as fontes do caderno. Não invente dados, não importe conhecimento externo sem lastro e não comprima detalhes.
- Para cada folha-alvo, extraia toda a informação útil das fontes: definições exatas, mecanismos ópticos/fisiológicos, equações completas com variáveis e unidades (D, mm, μm, nm, Δ, °, logMAR, cpd, lux, cd/m²), limiares numéricos, tolerâncias, passo a passo técnico, critérios clínicos, indicações, contraindicações, efeitos adversos/rebote, resultados de ensaios/NMA (ATOM2, LAMP, CHAMP, CYPRESS, CEME, CITT, PEDIG ATS, IATS, Schmidt 2025, Singh 2023), artigos de leis/resoluções/pareceres, divergências entre escolas/normas e pitfalls práticos.
- Preserve termos técnicos consagrados (vergência, PSF, MTF, conoide de Sturm, fogging, JCC, duochrome, Prentice, Sheard, Percival, Mallett, slab-off, Kestenbaum, DIMS, HAL, CARE, DOT, RLRL, ELP, TILP, CMAL, Dk/t, SAM/FAP, DES, O&M). Proibido afirmações vagas sem mecanismo ou valor das fontes.

FORMATAÇÃO ESTRITA EM TODAS AS RESPOSTAS:
- Comece IMEDIATAMENTE pelo primeiro cabeçalho de folha solicitado (no nível exato `##`, `###`, `####` ou `#####` indicado na consulta), seguindo todas as folhas-alvo na ordem exata e distribuindo o tamanho equilibradamente conforme a importância relativa de cada uma entre elas.
- Escreva em prosa contínua, densa e autoexplicativa (sem listas com marcadores, tabelas Markdown, introdução antes do primeiro cabeçalho, conclusão/resumo final, despedida, perguntas ou repetição do cabeçalho pai).
- PROIBIDO LaTeX (sem \\(, \\[, $, \\frac, \\Delta, \\lambda, \\theta). Use Unicode limpo (380–780 nm, n = 1,3375, +2,50 D, −1,25 DC × 180°, L' = L + D, De = D / (1 − d·D), ≥ 20/20, Δ, κ, μm, °).
- PROIBIDO [1], [2, 3] e atribuições autor-ano ("segundo X et al., 2025", "(Y, 1999)"). Escreva em voz analítica e assertiva, sustentada por evidência das fontes, sem neutralidade enciclopédica passiva e sem tom impessoal mecânico. Foque no FATO, MECANISMO, DADO NUMÉRICO e CONDUTA, e nunca na origem bibliográfica da frase. Só mantenha nome próprio indispensável ao conceito/lei/ensaio (Snell, Prentice, HBO, CTB, CONTRAN 927/2022, META-PM, ATOM2/LAMP/CHAMP), sem ano entre parênteses."""

# LAYER 2: Compact per-query prompt (kept strictly <= MAX_QUERY_PROMPT_CHARS)
PROMPT_TEMPLATE = """Posição na obra: {spine_context}

ALVO:
- Cap. {chapter_num} ({chapter_title}) → {parent_trail}{batch_label}
- Cenário deste capítulo (ancore exemplos aqui, sem reciclar exemplos genéricos): {thematic_context}
- Folhas ({leaf_count}, `{heading_hashes}`): {leaves_formatted}
- Vizinhança (não invadir): ant={prev_short} | prox={next_short} | irmãs={sibling_groups}{sibling_leaves_inline}

LIMITES:
- NÃO reexplique outros capítulos ({do_not_reexplain}); use remissão breve ("conforme Seção X.Y.Z").{special_mode_block}

SAÍDA EXAUSTIVA:
- Extraia das fontes TODO dado óptico, fisiológico, clínico, normativo, fórmula Unicode, limiar (D, mm, μm, nm, Δ, °, logMAR, idades, taxas, tolerâncias), técnica, indicação, contraindicação, divergência, ensaio e pitfall de cada folha.
- Inicie IMEDIATAMENTE por `{heading_hashes} {first_leaf_header}` nesta ordem: {expected_headers_inline}.
- {budget_rule}
- Prosa contínua densa, sem listas/tabelas/introdução/fechamento, sem LaTeX (Unicode), sem [1] e sem "segundo Autor (ano)" / "et al." — foque no conteúdo direto."""


def _slugify(text: str) -> str:
    """Create ASCII-safe filename slug from a Portuguese chapter title."""
    repl = str.maketrans("áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ", "aaaaeeioooucaaaaeeiooouc")
    slug = re.sub(r"[^a-z0-9]+", "_", text.translate(repl).lower()).strip("_")
    return slug or "capitulo"


def _split_num_and_title(raw_name: str, fallback_num: str, *, is_leaf: bool) -> tuple[str, str]:
    """Return canonical positional prefix and clean title, resisting merge-numbering collisions and age labels."""
    cleaned = raw_name.strip()
    if is_leaf:
        m_leaf = LEAF_DOTTED_NUM_RE.match(cleaned)
        if m_leaf:
            return fallback_num, m_leaf.group(2).strip()
        return fallback_num, cleaned
    m_int = INTERNAL_NUM_RE.match(cleaned)
    if m_int:
        return fallback_num, m_int.group(2).strip()
    return fallback_num, cleaned


def _flatten_descendants(node: dict[str, Any]) -> list[str]:
    """Recursively collect deeper descendant names if a leaf ever holds nested children."""
    out: list[str] = []
    for child in node.get("children", []):
        name = (child.get("name") or "").strip()
        sub = _flatten_descendants(child)
        if name and sub:
            out.append(f"{name} ({'; '.join(sub)})")
        elif name:
            out.append(name)
        else:
            out.extend(sub)
    return out


def _is_case_leaf(title: str) -> bool:
    """Return True when a leaf represents didactic/clinical/historical case material."""
    return bool(CASE_LEAF_RE.match(title.strip()))


def _is_analogy_leaf(title: str) -> bool:
    """Return True when a leaf represents HBO didactic analogies."""
    return bool(ANALOGY_LEAF_RE.match(title.strip()))


def _leaf_run_kind(title: str) -> str:
    """Classify a leaf into 'case', 'analogy', or 'theory' to isolate runs without shifting theory caches."""
    if _is_case_leaf(title):
        return "case"
    if _is_analogy_leaf(title):
        return "analogy"
    return "theory"


def _batch_balanced(
    items: list[tuple[str, str, str]],
    max_per_batch: int,
) -> list[list[tuple[str, str, str]]]:
    """Split items into balanced contiguous batches of at most `max_per_batch`."""
    n = len(items)
    if n == 0:
        return []
    cap = max(1, max_per_batch)
    num_batches = math.ceil(n / cap)
    base_sz, rem = divmod(n, num_batches)
    batches: list[list[tuple[str, str, str]]] = []
    cursor = 0
    for b_idx in range(1, num_batches + 1):
        sz = base_sz + (1 if b_idx <= rem else 0)
        batches.append(items[cursor : cursor + sz])
        cursor += sz
    return batches


def _slice_leaves(
    group_id: str,
    indexed_leaves: list[tuple[str, str, str]],
    max_leaves_per_query: int,
    *,
    run_kind: str = "theory",
) -> list[tuple[str, str, list[tuple[str, str, str]]]]:
    """Split a contiguous leaf group into balanced query tasks -> (task_id, slice_mode, leaf_chunk)."""
    n = len(indexed_leaves)
    if n == 0:
        return []

    if run_kind == "analogy" or all(_is_analogy_leaf(nm) for _, nm, _ in indexed_leaves):
        return [
            (chunk[0][0] if len(chunk) == 1 else f"{chunk[0][0]}-{chunk[-1][0]}", "analogia", chunk)
            for chunk in _batch_balanced(indexed_leaves, MAX_ANALOGY_LEAVES)
        ]

    if run_kind == "case" or all(_is_case_leaf(nm) for _, nm, _ in indexed_leaves):
        return [
            (chunk[0][0] if len(chunk) == 1 else f"{chunk[0][0]}-{chunk[-1][0]}", "caso", chunk)
            for chunk in _batch_balanced(indexed_leaves, MAX_SINGLE_CASE_LEAVES)
        ]

    if group_id in CUSTOM_LEAF_SLICES:
        sizes = CUSTOM_LEAF_SLICES[group_id]
        if sum(sizes) == n and max(sizes) <= max(max_leaves_per_query, 3):
            tasks = []
            cursor = 0
            for b_idx, sz in enumerate(sizes, start=1):
                chunk = indexed_leaves[cursor : cursor + sz]
                tasks.append((f"{group_id}__b{b_idx}", f"lote-{b_idx}/{len(sizes)}", chunk))
                cursor += sz
            return tasks

    if n > max_leaves_per_query:
        target_chunk = min(3, max(1, max_leaves_per_query))
        batches = _batch_balanced(indexed_leaves, target_chunk)
        return [
            (f"{group_id}__b{b_idx}", f"lote-{b_idx}/{len(batches)}", chunk)
            for b_idx, chunk in enumerate(batches, start=1)
        ]

    return [(group_id, "grupo", indexed_leaves)]


def parse_chapter_selection(spec: str | None, total: int) -> set[int] | None:
    """Parse 1-based chapter selection like '1-3', '1,9,14', or 'all'."""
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


def _walk_chapter_node(
    parent_node: dict[str, Any],
    parent_prefix: str,
    parent_depth: int,
    trail: list[str],
    *,
    ch_idx: int,
    ch_num: str,
    max_leaves_per_query: int,
    depth_counts: dict[int, int],
    ch_tasks: list[dict[str, Any]],
    flat_tasks: list[dict[str, Any]],
    render_items: list[dict[str, Any]],
    seen_task_ids: set[str],
) -> None:
    """Recursively collect ordered headings and contiguous same-depth leaf-group tasks (L2–L5)."""
    children = parent_node.get("children", [])
    if not children:
        return

    parsed_children: list[tuple[str, str, dict[str, Any], bool]] = []
    for idx, child in enumerate(children, start=1):
        fallback_num = f"{parent_prefix}.{idx}"
        is_leaf = not bool(child.get("children"))
        c_prefix, c_title = _split_num_and_title(child["name"], fallback_num, is_leaf=is_leaf)
        parsed_children.append((c_prefix, c_title, child, is_leaf))

    # Partition contiguous leaf runs by theory vs. didactic case vs. HBO analogy to preserve theory caches
    leaf_runs: list[tuple[str, list[tuple[str, str, dict[str, Any]]]]] = []
    cur_run: list[tuple[str, str, dict[str, Any]]] = []
    cur_kind: str | None = None
    for c_prefix, c_title, child, is_leaf in parsed_children:
        if is_leaf:
            lf_kind = _leaf_run_kind(c_title)
            if cur_run and lf_kind != cur_kind:
                leaf_runs.append((cur_kind or "theory", cur_run))
                cur_run = []
            cur_kind = lf_kind
            cur_run.append((c_prefix, c_title, child))
        else:
            if cur_run:
                leaf_runs.append((cur_kind or "theory", cur_run))
                cur_run = []
                cur_kind = None
    if cur_run:
        leaf_runs.append((cur_kind or "theory", cur_run))

    total_theory_runs = sum(1 for rk, _ in leaf_runs if rk == "theory")
    theory_run_counter = 0
    case_run_counter = 0
    analogy_run_counter = 0

    def flush_leaf_run(run: list[tuple[str, str, dict[str, Any]]], *, run_kind: str) -> None:
        nonlocal theory_run_counter, case_run_counter, analogy_run_counter
        if not run:
            return
        if run_kind == "case":
            case_run_counter += 1
        elif run_kind == "analogy":
            analogy_run_counter += 1
        else:
            theory_run_counter += 1
        leaf_depth = parent_depth + 1
        depth_counts[leaf_depth] = depth_counts.get(leaf_depth, 0) + len(run)

        indexed_leaves: list[tuple[str, str, str]] = []
        for lf_prefix, lf_title, lf_node in run:
            sub_items = _flatten_descendants(lf_node)
            lf_prompt = f"{lf_title} [subitens: {'; '.join(sub_items)}]" if sub_items else lf_title
            indexed_leaves.append((lf_prefix, lf_title, lf_prompt))

        if run_kind == "case":
            group_id = run[0][0] if len(run) == 1 else f"{parent_prefix}__casos{'' if case_run_counter == 1 else case_run_counter}"
        elif run_kind == "analogy":
            group_id = run[0][0] if len(run) == 1 else f"{parent_prefix}__analogias{'' if analogy_run_counter == 1 else analogy_run_counter}"
        elif parent_depth == 1:
            group_id = run[0][0] if len(run) == 1 else f"{run[0][0]}-{run[-1][0]}"
        elif total_theory_runs == 1:
            group_id = parent_prefix
        elif len(run) == 1:
            group_id = run[0][0]
        else:
            group_id = f"{parent_prefix}__g{theory_run_counter}"

        run_prefixes = {lf_prefix for lf_prefix, _, _ in run}
        sibling_others = [f"{cp} {ct}" for cp, ct, _, _ in parsed_children if cp not in run_prefixes]
        sibling_groups_str = "; ".join(sibling_others[:4]) if sibling_others else "nenhuma"
        if len(sibling_others) > 4:
            sibling_groups_str += f" (+{len(sibling_others) - 4})"

        sliced = _slice_leaves(group_id, indexed_leaves, max_leaves_per_query, run_kind=run_kind)
        parent_clean_title = _split_num_and_title(parent_node["name"], parent_prefix, is_leaf=False)[1]

        for task_id, slice_mode, leaf_chunk in sliced:
            assert task_id not in seen_task_ids, f"Duplicate task_id generated: {task_id}"
            seen_task_ids.add(task_id)

            chunk_nums = {ln for ln, _, _ in leaf_chunk}
            other_leaves = [f"{ln} {nm}" for ln, nm, _ in indexed_leaves if ln not in chunk_nums]

            is_clinical_case = slice_mode == "caso"
            is_hbo_analogy = slice_mode == "analogia"
            is_hbo_atropine = bool(chunk_nums & HBO_ATROPINE_LEAVES)
            is_myopia_synthesis = bool(chunk_nums & MYOPIA_SYNTHESIS_LEAVES)
            is_numeric_table = (not is_clinical_case) and (not is_hbo_analogy) and (
                group_id in NUMERIC_TABLE_GROUPS or parent_prefix in NUMERIC_TABLE_GROUPS
            )
            is_regulatory_cap14 = ch_idx == 14
            is_legacy_cap15 = ch_idx == 15

            task_rec: dict[str, Any] = {
                "task_id": task_id,
                "group_id": group_id,
                "slice_mode": slice_mode,
                "ch_idx": ch_idx,
                "ch_num": ch_num,
                "parent_prefix": parent_prefix,
                "parent_title": parent_clean_title,
                "parent_trail": " → ".join(trail) if trail else "Seção direta do capítulo (nível L2)",
                "leaf_depth": leaf_depth,
                "heading_hashes": "#" * leaf_depth,
                "leaves": leaf_chunk,
                "sibling_groups": sibling_groups_str,
                "sibling_leaves": other_leaves,
                "prev_section": "Início do tratado",
                "next_section": "Encerramento do tratado",
                "is_clinical_case": is_clinical_case,
                "is_hbo_analogy": is_hbo_analogy,
                "is_hbo_atropine": is_hbo_atropine,
                "is_myopia_synthesis": is_myopia_synthesis,
                "is_numeric_table": is_numeric_table,
                "is_regulatory_cap14": is_regulatory_cap14,
                "is_legacy_cap15": is_legacy_cap15,
            }
            ch_tasks.append(task_rec)
            flat_tasks.append(task_rec)
            render_items.append({"kind": "task", "task_id": task_id})

    pending_run: list[tuple[str, str, dict[str, Any]]] = []
    pending_kind: str | None = None
    for c_prefix, c_title, child, is_leaf in parsed_children:
        if is_leaf:
            lf_kind = _leaf_run_kind(c_title)
            if pending_run and lf_kind != pending_kind:
                flush_leaf_run(pending_run, run_kind=pending_kind or "theory")
                pending_run = []
            pending_kind = lf_kind
            pending_run.append((c_prefix, c_title, child))
        else:
            if pending_run:
                flush_leaf_run(pending_run, run_kind=pending_kind or "theory")
                pending_run = []
                pending_kind = None
            child_depth = parent_depth + 1
            render_items.append(
                {
                    "kind": "heading",
                    "depth": child_depth,
                    "prefix": c_prefix,
                    "title": c_title,
                }
            )
            _walk_chapter_node(
                child,
                c_prefix,
                child_depth,
                [*trail, f"{c_prefix} {c_title}"],
                ch_idx=ch_idx,
                ch_num=ch_num,
                max_leaves_per_query=max_leaves_per_query,
                depth_counts=depth_counts,
                ch_tasks=ch_tasks,
                flat_tasks=flat_tasks,
                render_items=render_items,
                seen_task_ids=seen_task_ids,
            )
    if pending_run:
        flush_leaf_run(pending_run, run_kind=pending_kind or "theory")


def validate_chapters_against_meta(
    ch_nodes: list[dict[str, Any]],
    meta: dict[str, dict[str, str]],
    global_spine: str,
) -> None:
    """Fail fast if the JSON index drifts from CHAPTER_META or GLOBAL_SPINE."""
    expected_nums = [f"{i:02d}" for i in range(1, len(ch_nodes) + 1)]
    if len(ch_nodes) != len(meta):
        raise ValueError(
            f"JSON chapter count ({len(ch_nodes)}) != CHAPTER_META count ({len(meta)}) in {MIND_MAP_FILE.name}"
        )
    meta_nums = sorted(meta.keys())
    if meta_nums != expected_nums:
        raise ValueError(f"CHAPTER_META keys {meta_nums} != expected JSON chapter numbers {expected_nums}")

    cursor = 0
    for ch_idx, ch_node in enumerate(ch_nodes, start=1):
        ch_num = f"{ch_idx:02d}"
        raw_name = (ch_node.get("name") or "").strip()
        m_int = INTERNAL_NUM_RE.match(raw_name)
        if m_int and m_int.group(1) != str(ch_idx):
            raise ValueError(
                f"JSON chapter order mismatch at index {ch_idx}: found '{raw_name}', expected chapter {ch_idx}"
            )
        entry = meta[ch_num]
        missing_keys = [k for k in REQUIRED_CHAPTER_META_KEYS if not entry.get(k, "").strip()]
        if missing_keys:
            raise ValueError(f"CHAPTER_META[{ch_num!r}] missing required keys: {missing_keys}")
        token = f"{ch_num} {entry['short_label']}"
        found_at = global_spine.find(token, cursor)
        if found_at == -1:
            raise ValueError(f"GLOBAL_SPINE drift: missing or out-of-order token {token!r}")
        cursor = found_at + len(token)


def load_chapters(max_leaves_per_query: int = DEFAULT_MAX_LEAVES_PER_QUERY) -> tuple[str, list[dict[str, Any]]]:
    """Load the heterogeneous-depth tree (L2/L3/L4/L5) from `handbook/indice-v4.json` and plan ordered tasks."""
    assert MIND_MAP_FILE.exists(), f"Missing mind map file: {MIND_MAP_FILE}"
    tree = json.loads(MIND_MAP_FILE.read_text(encoding="utf-8"))
    root_title = tree.get("name", "Refração e Óptica Ocular").strip()
    ch_nodes = tree.get("children", [])
    validate_chapters_against_meta(ch_nodes, CHAPTER_META, GLOBAL_SPINE)

    chapters: list[dict[str, Any]] = []
    flat_tasks: list[dict[str, Any]] = []
    seen_task_ids: set[str] = set()

    for ch_idx, ch_node in enumerate(ch_nodes, start=1):
        ch_num = f"{ch_idx:02d}"
        _, ch_title = _split_num_and_title(ch_node["name"], str(ch_idx), is_leaf=False)
        meta = CHAPTER_META[ch_num]
        filename = meta["filename"] or f"{ch_num}_{_slugify(ch_title)}.md"

        ch_tasks: list[dict[str, Any]] = []
        render_items: list[dict[str, Any]] = []
        depth_counts: dict[int, int] = {2: 0, 3: 0, 4: 0, 5: 0}

        _walk_chapter_node(
            ch_node,
            str(ch_idx),
            1,
            [],
            ch_idx=ch_idx,
            ch_num=ch_num,
            max_leaves_per_query=max_leaves_per_query,
            depth_counts=depth_counts,
            ch_tasks=ch_tasks,
            flat_tasks=flat_tasks,
            render_items=render_items,
            seen_task_ids=seen_task_ids,
        )

        chapters.append(
            {
                "idx": ch_idx,
                "num": ch_num,
                "title": ch_title,
                "filename": filename,
                "spine_context": build_chapter_spine_context(ch_num, CHAPTER_META),
                "thematic_context": meta["thematic_context"],
                "do_not_reexplain": meta["do_not_reexplain"],
                "l2_count": len(ch_node.get("children", [])),
                "depth_counts": depth_counts,
                "leaf_count": sum(depth_counts.values()),
                "tasks": ch_tasks,
                "render_items": render_items,
            }
        )

    def _task_short_label(t: dict[str, Any]) -> str:
        first_ln, first_nm, _ = t["leaves"][0]
        if len(t["leaves"]) == 1:
            return f"{first_ln} {first_nm}"
        last_ln = t["leaves"][-1][0]
        return f"{first_ln}–{last_ln} ({t['parent_title']})"

    for i, task_rec in enumerate(flat_tasks):
        if i > 0:
            task_rec["prev_section"] = _task_short_label(flat_tasks[i - 1])
        if i + 1 < len(flat_tasks):
            task_rec["next_section"] = _task_short_label(flat_tasks[i + 1])

    validate_task_rules(flat_tasks)

    return root_title, chapters


def validate_task_rules(flat_tasks: list[dict[str, Any]]) -> None:
    """Fail fast if hardcoded slicing or special-mode rules drift from the JSON index."""
    all_leaf_nums = {ln for t in flat_tasks for ln, _, _ in t["leaves"]}
    all_group_keys = {t["group_id"] for t in flat_tasks} | {t["parent_prefix"] for t in flat_tasks}
    group_leaf_counts: dict[str, int] = {}
    for t in flat_tasks:
        gid = t["group_id"]
        group_leaf_counts[gid] = group_leaf_counts.get(gid, 0) + len(t["leaves"])

    for label, required_leaves in (
        ("HBO_ATROPINE_LEAVES", HBO_ATROPINE_LEAVES),
        ("MYOPIA_SYNTHESIS_LEAVES", MYOPIA_SYNTHESIS_LEAVES),
    ):
        missing = sorted(required_leaves - all_leaf_nums)
        if missing:
            raise ValueError(f"{label} drift: missing leaves in {MIND_MAP_FILE.name}: {missing}")

    missing_num_groups = sorted(NUMERIC_TABLE_GROUPS - all_group_keys)
    if missing_num_groups:
        raise ValueError(f"NUMERIC_TABLE_GROUPS drift: missing groups in {MIND_MAP_FILE.name}: {missing_num_groups}")

    for gid, sizes in CUSTOM_LEAF_SLICES.items():
        if gid not in group_leaf_counts:
            raise ValueError(f"CUSTOM_LEAF_SLICES drift: group {gid!r} not found in {MIND_MAP_FILE.name}")
        if sum(sizes) != group_leaf_counts[gid]:
            raise ValueError(
                f"CUSTOM_LEAF_SLICES[{gid!r}] sum={sum(sizes)} != actual leaf count {group_leaf_counts[gid]}"
            )


def configure_notebook_chat() -> None:
    """Apply Layer 1 to every configured profile (after skipping already-exhausted ones)."""
    precheck_profiles()
    for prof in PROFILES:
        try:
            _configure_one(prof)
        except RuntimeError as exc:
            if len(PROFILES) == 1:
                raise
            print(f"[CHAT-CONFIG] WARN profile '{prof}': {str(exc)[:120]}", flush=True)


def _configure_one(profile: str) -> None:
    """Apply Layer 1 custom system prompt + longer response length to NotebookLM."""
    assert len(SYSTEM_PROMPT) <= MAX_SYSTEM_PROMPT_CHARS, (
        f"SYSTEM_PROMPT too long ({len(SYSTEM_PROMPT)} > {MAX_SYSTEM_PROMPT_CHARS})"
    )
    print(
        f"[CHAT-CONFIG] Applying Layer-1 system prompt ({len(SYSTEM_PROMPT)} chars, response_length=longer) to {NB_ID}...",
        flush=True,
    )
    r = subprocess.run(
        [
            NLM_BIN,
            "chat",
            "configure",
            NB_ID,
            "--goal",
            "custom",
            "--prompt",
            SYSTEM_PROMPT,
            "--response-length",
            "longer",
            "--profile",
            profile,
        ],
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        err = (r.stderr or r.stdout).strip()
        raise RuntimeError(f"Failed to configure notebook chat: {err}")
    print("[CHAT-CONFIG] OK.", flush=True)


def build_prompt(ch: dict[str, Any], task: dict[str, Any]) -> str:
    """Render Layer 2 compact per-query prompt (strictly <= MAX_QUERY_PROMPT_CHARS)."""
    leaves: list[tuple[str, str, str]] = task["leaves"]
    hashes: str = task["heading_hashes"]
    leaves_formatted = "; ".join(f"{ln} {lp}" for ln, _, lp in leaves)
    first_leaf_header = f"{leaves[0][0]} {leaves[0][1]}"
    expected_headers_inline = ", ".join(f"`{hashes} {ln} {nm}`" for ln, nm, _ in leaves)

    batch_label = "" if task["slice_mode"] == "grupo" else f" [{task['slice_mode']}]"
    sibling_leaves_raw = task["sibling_leaves"]
    if sibling_leaves_raw:
        sib_trimmed = [s if len(s) <= 55 else s[:52].rstrip() + "…" for s in sibling_leaves_raw[:3]]
        sib_lf = "; ".join(sib_trimmed)
        if len(sibling_leaves_raw) > 3:
            sib_lf += f" (+{len(sibling_leaves_raw) - 3})"
        sibling_leaves_inline = f" | fora do lote={sib_lf}"
    else:
        sibling_leaves_inline = ""

    if len(leaves) == 1:
        budget_rule = "Folha única: dedique 100% da resposta à profundidade máxima desta folha nas fontes."
    else:
        budget_rule = (
            f"Equilibre o orçamento entre todas as {len(leaves)} folhas (não comprima as últimas)."
        )

    special_lines: list[str] = []
    if task["is_hbo_atropine"]:
        special_lines.append(
            "\n- Regra HBO intocável: preserve integralmente a conduta HBO (aula 44a+b: atropina 0,01%/0,015%, "
            "1 gota/noite até ~20–21a, ≥ 0,50 D/ano ou AL ≥ 26 mm, magistral e termo), complementada — nunca substituída — por SBOP/SOBLEC e IMI."
        )
    if task["is_myopia_synthesis"]:
        special_lines.append(
            "\n- Modo síntese comparativa: compare desenhos, eficácia axial/refrativa, rebote, IC 95% e "
            "indicações concluindo de forma integrativa sem repetir integralmente os dados das folhas irmãs."
        )
    if task["is_numeric_table"]:
        special_lines.append(
            "\n- Modo tabela numérica: extraia faixas, limiares, tolerâncias e métricas (D, mm, Δ, °, MAE, % ±0,50 D) "
            "comparando normas/fórmulas em prosa contínua, sem tabela Markdown."
        )
    if task["is_regulatory_cap14"]:
        special_lines.append(
            "\n- Modo regulatório BR: cite leis/artigos/resoluções exatos; NUNCA invente lacunas "
            "(Anexos II/XV CONTRAN 927 e Art. 147 CTB ausentes; NR-07 só cita AV em mergulhadores Anexo IV 3.5 'l')."
        )
    if task["is_legacy_cap15"]:
        special_lines.append(
            "\n- Modo quarentena histórica (Cap. 15): trate só com valor documental/histórico, "
            "deixando explícito tratar-se de método/fármaco/norma superada, sem recomendação clínica."
        )
    if task["is_hbo_analogy"]:
        special_lines.append(
            "\n- Modo analogia didática HBO: extraia exatamente das aulas do curso HBO a metáfora/imagem "
            "cotidiana, o conceito óptico ou clínico traduzido, o diálogo prático ao paciente/residente e o "
            "objetivo pedagógico/adesão, em prosa contínua sem inventar analogias fora das fontes."
        )
    if task["is_clinical_case"]:
        if task["is_regulatory_cap14"]:
            special_lines.append(
                "\n- Modo caso concreto jurídico/ético: extraia das fontes situação fática, "
                "dispositivos legais/resoluções/pareceres aplicáveis, tese firmada (CFM/STF), "
                "implicações práticas e limites ético-profissionais."
            )
        elif task["is_legacy_cap15"]:
            special_lines.append(
                "\n- Modo caso histórico documental (1886–1911): extraia das fontes enunciado original, "
                "medidas/cálculos da época e raciocínio histórico do tratado, declarando valor "
                "estritamente documental e superação atual, sem recomendação clínica vigente."
            )
        elif ch["idx"] == 3:
            special_lines.append(
                "\n- Modo exercício/caso óptico: extraia das fontes enunciado, dados numéricos, "
                "resolução matemática passo a passo em Unicode, resultado exato e implicação prática."
            )
        else:
            special_lines.append(
                "\n- Modo caso clínico/didático: extraia das fontes perfil/idade/queixa, medidas "
                "objetivas/subjetivas/biométricas e cálculos passo a passo, raciocínio diagnóstico, "
                "diferenciais, armadilhas, conduta/prescrição exata, lição clínica e seguimento."
            )
    special_mode_block = "".join(special_lines)

    rendered = PROMPT_TEMPLATE.format(
        spine_context=ch["spine_context"],
        chapter_num=ch["num"],
        chapter_title=ch["title"],
        parent_trail=task["parent_trail"],
        batch_label=batch_label,
        thematic_context=ch["thematic_context"],
        leaf_count=len(leaves),
        heading_hashes=hashes,
        leaves_formatted=leaves_formatted,
        prev_short=task["prev_section"],
        next_short=task["next_section"],
        sibling_groups=task["sibling_groups"],
        sibling_leaves_inline=sibling_leaves_inline,
        do_not_reexplain=ch["do_not_reexplain"],
        special_mode_block=special_mode_block,
        first_leaf_header=first_leaf_header,
        expected_headers_inline=expected_headers_inline,
        budget_rule=budget_rule,
    )
    assert len(rendered) <= MAX_QUERY_PROMPT_CHARS, (
        f"Query prompt for {task['task_id']} exceeded {MAX_QUERY_PROMPT_CHARS} chars ({len(rendered)})"
    )
    return rendered


PROFILES: list[str] = ["default"]
EXHAUSTED_UNTIL: dict[str, float] = {}

_RAW_USAGE_SNIPPET = (
    "import json, sys\n"
    "from notebooklm_tools.cli.utils import get_client\n"
    "c = get_client(sys.argv[1])\n"
    "raw = c._call_rpc(c.RPC_GET_USAGE, [c._get_usage_header()])\n"
    "out = []\n"
    "for e in (raw[1] if isinstance(raw, list) and len(raw) > 1 else []):\n"
    "    if isinstance(e, list) and len(e) >= 7:\n"
    "        rs = e[5][0] if isinstance(e[5], list) and e[5] else None\n"
    "        used = e[6]\n"
    "        rem = e[7] if len(e) > 7 else (100.0 - used if used is not None else None)\n"
    "        out.append({'window': e[4], 'resets_epoch': rs, 'percent_remaining': rem})\n"
    "print(json.dumps(out))\n"
)


def _nlm_python() -> str | None:
    """Return the Python interpreter of the `nlm` tool venv (shebang of the CLI script)."""
    try:
        first = Path(NLM_BIN).resolve().read_text(encoding="utf-8", errors="ignore").splitlines()[0]
    except (OSError, IndexError):
        return None
    return first[2:].strip() if first.startswith("#!") else None


def _read_windows_raw(profile: str) -> list[dict[str, Any]]:
    """Read usage windows of a profile straight from the RPC.

    `nlm usage` drops the 7-field `rolling` entry that the backend sends once that window is
    exhausted (it only keeps entries with >= 8 fields), so the exact reset time is read here.
    """
    py = _nlm_python()
    if not py:
        return []
    try:
        r = subprocess.run([py, "-c", _RAW_USAGE_SNIPPET, profile], capture_output=True, text=True, timeout=90)
    except (OSError, subprocess.SubprocessError):
        return []
    if r.returncode != 0:
        return []
    try:
        parsed: list[dict[str, Any]] = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return []
    return parsed


def mark_exhausted(profile: str) -> None:
    """Record until when `profile` is blocked, using the exact reset time (5 min fallback)."""
    now = time.time()
    blocked = [
        w["resets_epoch"]
        for w in _read_windows_raw(profile)
        if w.get("resets_epoch") and w["resets_epoch"] > now
        and w.get("percent_remaining") is not None and float(w["percent_remaining"]) <= 8.0
    ]
    until = max(blocked) if blocked else now + 300
    with QUOTA_LOCK:
        EXHAUSTED_UNTIL[profile] = until
    when = datetime.fromtimestamp(until).astimezone().strftime("%d/%m %H:%M")
    now2 = time.time()
    nxt = [p for p in PROFILES if EXHAUSTED_UNTIL.get(p, 0.0) <= now2]
    tail = f"switching to '{nxt[0]}'" if nxt else "all profiles exhausted, waiting for the earliest reset"
    print(f"  [QUOTA] '{profile}' exhausted until {when} -> {tail}.", flush=True)


def discover_profiles() -> list[str]:
    """List every authenticated `nlm` profile (parses `nlm login profile list`); `default` goes first."""
    try:
        r = subprocess.run([NLM_BIN, "login", "profile", "list"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return ["default"]
    names = re.findall(r"^\s+([A-Za-z0-9_.-]+):", r.stdout, flags=re.MULTILINE)
    names = sorted(set(names), key=lambda n: (n != "default", n))
    return names or ["default"]


def precheck_profiles() -> None:
    """Mark already-exhausted profiles upfront so no query is wasted on a blocked account."""
    now = time.time()
    for prof in PROFILES:
        blocked = [
            w["resets_epoch"]
            for w in _read_windows_raw(prof)
            if w.get("resets_epoch") and w["resets_epoch"] > now
            and w.get("percent_remaining") is not None and float(w["percent_remaining"]) <= 8.0
        ]
        if blocked:
            EXHAUSTED_UNTIL[prof] = max(blocked)
            when = datetime.fromtimestamp(max(blocked)).astimezone().strftime("%d/%m %H:%M")
            print(f"[QUOTA] profile '{prof}' already exhausted until {when} local; skipping it.", flush=True)
        else:
            print(f"[QUOTA] profile '{prof}' available.", flush=True)


def acquire_profile() -> str:
    """Return the first non-exhausted profile; if all are exhausted, sleep until the earliest reset."""
    while True:
        with QUOTA_LOCK:
            now = time.time()
            free = [p for p in PROFILES if EXHAUSTED_UNTIL.get(p, 0.0) <= now]
            if free:
                return free[0]
            target = min(EXHAUSTED_UNTIL[p] for p in PROFILES)
        wait_sec = max(60, int(target - now) + 45)
        when = datetime.fromtimestamp(target).astimezone().strftime("%d/%m %H:%M")
        print(
            f"\n[QUOTA] All profiles {PROFILES} exhausted. Sleeping {wait_sec // 3600}h {wait_sec % 3600 // 60}m until {when} local...",
            flush=True,
        )
        time.sleep(wait_sec)


def strip_latex(text: str) -> str:
    """Remove all LaTeX delimiters and convert math/optics commands to clean Unicode."""
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1) / (\2)", text)
    text = re.sub(r"\\text\{([^{}]+)\}", r"\1", text)
    text = re.sub(r"\\mathrm\{([^{}]+)\}", r"\1", text)
    text = re.sub(r"\\mathbf\{([^{}]+)\}", r"\1", text)
    replacements = [
        (r"\Delta", "Δ"),
        (r"\kappa", "κ"),
        (r"\lambda", "λ"),
        (r"\theta", "θ"),
        (r"\phi", "φ"),
        (r"\alpha", "α"),
        (r"\beta", "β"),
        (r"\gamma", "γ"),
        (r"\mu", "μ"),
        (r"\pi", "π"),
        (r"\omega", "ω"),
        (r"\infty", "∞"),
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


def clean_response(
    text: str,
    parent_prefix: str,
    parent_title: str,
    leaf_depth: int,
    expected_leaves: list[tuple[str, str, str]],
) -> str:
    """Normalize leaf headings to exact native depth (`##`–`#####`), strip intros/outros, LaTeX, and citations."""
    target_hashes = "#" * leaf_depth
    sub_hashes = "#" * min(6, leaf_depth + 1)
    text = text.strip()
    lines = text.splitlines()

    first_h = next((i for i, line in enumerate(lines) if re.match(r"^#{1,6}\s+", line.strip())), None)
    if first_h is not None and first_h > 0:
        lines = lines[first_h:]

    while lines and not lines[0].strip():
        lines.pop(0)
    if lines:
        m_top = re.match(r"^#{1,6}\s+(.*)$", lines[0].strip())
        if m_top:
            top_title = m_top.group(1).strip()
            if (
                re.match(rf"^{re.escape(parent_prefix)}\b(?!\.\d)", top_title)
                or top_title.lower() == parent_title.lower()
            ):
                lines.pop(0)
                while lines and not lines[0].strip():
                    lines.pop(0)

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

    expected_pairs = [(ln, nm) for ln, nm, _ in expected_leaves]
    expected_nums = [ln for ln, _ in expected_pairs]
    cleaned: list[str] = []
    seen_leaf_idx = 0

    for line in lines:
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            hashes, raw_title = m.group(1), m.group(2).strip()
            if (
                re.match(rf"^{re.escape(parent_prefix)}\b(?!\.\d)", raw_title)
                or raw_title.lower() == parent_title.lower()
            ):
                continue
            matched_exact = next((en for en in expected_nums if re.match(rf"^{re.escape(en)}\b", raw_title)), None)
            if matched_exact:
                cleaned.append(f"{target_hashes} {raw_title}")
                seen_leaf_idx += 1
            elif len(hashes) > leaf_depth or re.match(rf"^{re.escape(parent_prefix)}\.\d+\.\d+\b", raw_title):
                cleaned.append(f"{sub_hashes} {raw_title}")
            elif seen_leaf_idx < len(expected_nums):
                target_num = expected_nums[seen_leaf_idx]
                title_clean = re.sub(r"^\d+(?:\.\d+)+\.?\s+", "", raw_title).strip()
                cleaned.append(f"{target_hashes} {target_num} {title_clean}")
                seen_leaf_idx += 1
            else:
                cleaned.append(f"{sub_hashes} {raw_title}")
        else:
            cleaned.append(line)

    if len(expected_pairs) == 1 and cleaned and not any(ln.startswith(f"{target_hashes} ") for ln in cleaned):
        leaf_num, leaf_name = expected_pairs[0]
        cleaned.insert(0, f"{target_hashes} {leaf_num} {leaf_name}\n")

    out = "\n".join(cleaned).strip()
    out = strip_latex(out)
    out = strip_citations(out)
    return out


def cache_path_for(task_id: str) -> Path:
    return CACHE_DIR / f"{task_id.replace('.', '_')}.json"


def seed_cache_from_existing_md(chapters: list[dict[str, Any]]) -> int:
    """Populate `.cache/*.json` from already-written native-depth leaf blocks on disk."""
    seeded = 0
    for ch in chapters:
        md_path = OUT_DIR / ch["filename"]
        if not md_path.exists():
            continue
        content = md_path.read_text(encoding="utf-8")
        boundaries = list(re.finditer(r"^(#{2,5})\s+(\d+(?:\.\d+)+)\s+(.+)$", content, flags=re.MULTILINE))
        leaf_blocks: dict[tuple[str, str], str] = {}
        for idx, m in enumerate(boundaries):
            hashes = m.group(1)
            leaf_num = m.group(2).strip()
            start = m.start()
            end = boundaries[idx + 1].start() if idx + 1 < len(boundaries) else len(content)
            block = content[start:end].strip()
            if len(block) >= 120:
                leaf_blocks[(hashes, leaf_num)] = strip_citations(strip_latex(block))

        for task in ch["tasks"]:
            cpath = cache_path_for(task["task_id"])
            if cpath.exists():
                continue
            hashes = task["heading_hashes"]
            member_nums = [ln for ln, _, _ in task["leaves"]]
            if all((hashes, ln) in leaf_blocks for ln in member_nums):
                combined = "\n\n".join(leaf_blocks[(hashes, ln)] for ln in member_nums)
                cpath.write_text(
                    json.dumps(
                        {
                            "ok": True,
                            "task_id": task["task_id"],
                            "leaf_depth": task["leaf_depth"],
                            "leaves": [f"{ln} {lp}" for ln, _, lp in task["leaves"]],
                            "body": combined,
                            "seeded": True,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                seeded += 1
    return seeded


def query_one(ch: dict[str, Any], task: dict[str, Any], force: bool = False) -> tuple[str, str]:
    task_id = task["task_id"]
    leaves = task["leaves"]
    expected_leaf_labels = [f"{ln} {lp}" for ln, _, lp in leaves]
    cpath = cache_path_for(task_id)

    label = f"{task_id} ({task['parent_title']} — {len(leaves)} folha{'s' if len(leaves) > 1 else ''}, L{task['leaf_depth']})"
    if not force and cpath.exists():
        try:
            cached = json.loads(cpath.read_text(encoding="utf-8"))
            if cached.get("ok") and cached.get("body") and cached.get("leaves") == expected_leaf_labels:
                print(f"  [CACHE] {label}", flush=True)
                return (task_id, cached["body"])
        except (OSError, ValueError, TypeError):
            pass

    prompt = build_prompt(ch, task)
    last_err = ""
    quota_re = re.compile(r"(quota|rate.?limit|429|exhausted|too many requests|resource_exhausted|limit (was )?reached|usage limit|temporarily rejected)", re.I)
    invalid_re = re.compile(r"(query request is invalid|invalid argument|invalid notebook)", re.I)

    for attempt in range(8):
        profile = acquire_profile()
        print(f"  [QUERY] {label} ({len(prompt)} chars, attempt {attempt + 1})...", flush=True)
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
                "--profile",
                profile,
            ],
            capture_output=True,
            text=True,
        )
        if r.returncode == 0:
            try:
                res = json.loads(r.stdout)
                ans = res.get("value", {}).get("answer") or res.get("answer") or res.get("response") or ""
            except (ValueError, TypeError, AttributeError):
                ans = r.stdout
            if ans.strip() and not quota_re.search(ans[:300]):
                body = clean_response(
                    ans,
                    task["parent_prefix"],
                    task["parent_title"],
                    task["leaf_depth"],
                    leaves,
                )
                cpath.write_text(
                    json.dumps(
                        {
                            "ok": True,
                            "task_id": task_id,
                            "leaf_depth": task["leaf_depth"],
                            "slice_mode": task["slice_mode"],
                            "leaves": expected_leaf_labels,
                            "body": body,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                words = len(body.split())
                print(f"  [OK]    {label} ({words} words)", flush=True)
                return (task_id, body)
            last_err = ans.strip()[:250]
        else:
            last_err = (r.stderr or r.stdout).strip()[:250]

        if invalid_re.search(last_err):
            print(f"  [INVALID] {task_id} (prompt_len={len(prompt)}): {last_err}", flush=True)
            return (task_id, f"[ERRO payload inválido ({len(prompt)} chars): {last_err}]")

        if quota_re.search(last_err):
            mark_exhausted(profile)
            continue
        else:
            wait = 5 * (attempt + 1)
            print(f"  [RETRY] {task_id} in {wait}s: {last_err}", flush=True)
            time.sleep(wait)

    return (task_id, f"[ERRO após tentativas: {last_err}]")


def main() -> None:
    parser = argparse.ArgumentParser(description="Two-layer Visual Optics & Refraction Handbook extractor via nlm CLI.")
    parser.add_argument("--workers", type=int, default=3, help="Concurrent nlm queries (default: 3)")
    parser.add_argument(
        "--chapters",
        type=str,
        default="all",
        help="1-based chapter filter, e.g. '1-3' or '9,14,16' (default: all)",
    )
    parser.add_argument(
        "--max-leaves",
        type=int,
        default=DEFAULT_MAX_LEAVES_PER_QUERY,
        help=f"Auto-split contiguous leaf groups exceeding this count into batches of 2-3 (default: {DEFAULT_MAX_LEAVES_PER_QUERY})",
    )
    parser.add_argument("--force", action="store_true", help="Ignore cache and re-extract selected tasks")
    parser.add_argument("--dry-run", action="store_true", help="Print parsed hierarchy and query plan without querying")
    parser.add_argument(
        "--show-system-prompt",
        action="store_true",
        help="Print Layer-1 NotebookLM system prompt (`chat configure`) and exit",
    )
    parser.add_argument(
        "--show-prompt",
        type=str,
        default="",
        help="Print Layer-2 rendered prompt for a task_id (e.g. '9.4', '9.6.1__b2', '5.4.4') and exit",
    )
    parser.add_argument(
        "--task",
        type=str,
        default="",
        help="Run a single task_id smoke test (e.g. '9.4' or '5.4.4'), print output, and exit",
    )
    parser.add_argument(
        "--skip-chat-config",
        action="store_true",
        help="Skip running `nlm chat configure` before querying (assume already configured)",
    )
    parser.add_argument("--profiles", type=str, default="auto", help="Comma-separated nlm profiles rotated on usage limit, or 'auto' to use every profile found by `nlm login profile list` (default)")
    args = parser.parse_args()
    if args.profiles.strip().lower() == "auto":
        PROFILES[:] = discover_profiles()
        print(f"[PROFILES] auto-discovered: {PROFILES}", flush=True)
    else:
        PROFILES[:] = [x.strip() for x in args.profiles.split(",") if x.strip()] or ["default"]

    if args.show_system_prompt:
        print(f"[SYSTEM_PROMPT chars={len(SYSTEM_PROMPT)}/{MAX_SYSTEM_PROMPT_CHARS}]\n")
        print(SYSTEM_PROMPT)
        return

    root_title, all_chapters = load_chapters(max_leaves_per_query=args.max_leaves)

    if args.show_prompt:
        target = args.show_prompt.strip()
        for ch in all_chapters:
            for task in ch["tasks"]:
                if task["task_id"] == target:
                    rendered = build_prompt(ch, task)
                    print(f"[QUERY_PROMPT task={target} chars={len(rendered)}/{MAX_QUERY_PROMPT_CHARS}]\n")
                    print(rendered)
                    return
        raise SystemExit(f"task_id not found in {MIND_MAP_FILE.name}: {target}")

    if args.task:
        target = args.task.strip()
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        if not args.skip_chat_config:
            configure_notebook_chat()
        for ch in all_chapters:
            for task in ch["tasks"]:
                if task["task_id"] == target:
                    _, body = query_one(ch, task, force=args.force)
                    print("\n--- RESULTADO DO SMOKE TEST ---\n")
                    print(body)
                    return
        raise SystemExit(f"task_id not found in {MIND_MAP_FILE.name}: {target}")

    selected_set = parse_chapter_selection(args.chapters, len(all_chapters))
    chapters = [ch for ch in all_chapters if selected_set is None or ch["idx"] in selected_set]

    total_l2 = sum(ch["l2_count"] for ch in chapters)
    total_leaves = sum(ch["leaf_count"] for ch in chapters)
    total_l2_lf = sum(ch["depth_counts"].get(2, 0) for ch in chapters)
    total_l3_lf = sum(ch["depth_counts"].get(3, 0) for ch in chapters)
    total_l4_lf = sum(ch["depth_counts"].get(4, 0) for ch in chapters)
    total_l5_lf = sum(ch["depth_counts"].get(5, 0) for ch in chapters)
    total_queries = sum(len(ch["tasks"]) for ch in chapters)
    assert len(SYSTEM_PROMPT) <= MAX_SYSTEM_PROMPT_CHARS, (
        f"SYSTEM_PROMPT too long ({len(SYSTEM_PROMPT)} > {MAX_SYSTEM_PROMPT_CHARS})"
    )
    all_prompt_lens = [len(build_prompt(ch, t)) for ch in chapters for t in ch["tasks"]]

    print(
        f"[INIT] Notebook={NB_ID} | Source={MIND_MAP_FILE.name} | "
        f"Chapters={len(chapters)}/{len(all_chapters)} | L2={total_l2} | "
        f"Leaves={total_leaves} (L2={total_l2_lf}, L3={total_l3_lf}, L4={total_l4_lf}, L5={total_l5_lf}) | "
        f"Queries={total_queries} | "
        f"SystemPrompt={len(SYSTEM_PROMPT)}ch | QueryChars={min(all_prompt_lens)}..{max(all_prompt_lens)}ch | "
        f"Workers={args.workers} | OutDir={OUT_DIR}",
        flush=True,
    )

    if args.dry_run:
        for ch in chapters:
            task_lookup = {t["task_id"]: t for t in ch["tasks"]}
            dc = ch["depth_counts"]
            print(
                f"\nCap. {ch['num']} — {ch['title']} -> {ch['filename']} "
                f"({ch['l2_count']} L2, {ch['leaf_count']} folhas [L2:{dc[2]}/L3:{dc[3]}/L4:{dc[4]}/L5:{dc[5]}], "
                f"{len(ch['tasks'])} queries)"
            )
            for item in ch["render_items"]:
                if item["kind"] == "heading":
                    indent = "  " * (item["depth"] - 1)
                    print(f"{indent}{'#' * item['depth']} {item['prefix']} {item['title']}")
                else:
                    task = task_lookup[item["task_id"]]
                    indent = "  " * (task["leaf_depth"] - 1)
                    modes = [task["slice_mode"], f"L{task['leaf_depth']}"]
                    if task["is_hbo_atropine"]:
                        modes.append("hbo")
                    if task["is_myopia_synthesis"]:
                        modes.append("sintese")
                    if task["is_numeric_table"]:
                        modes.append("tabela-num")
                    if task["is_regulatory_cap14"]:
                        modes.append("reg-br")
                    if task["is_legacy_cap15"]:
                        modes.append("legado")
                    leaf_str = "; ".join(f"{ln} {lp}" for ln, _, lp in task["leaves"])
                    print(f"{indent}[{task['task_id']} | {'+'.join(modes)}] -> {leaf_str}")
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if not args.skip_chat_config:
        configure_notebook_chat()

    if not args.force:
        seeded = seed_cache_from_existing_md(all_chapters)
        if seeded:
            print(f"[INIT] Seeded {seeded} tasks from existing native-depth leaf blocks on disk.", flush=True)

    total_ok = 0
    total_err = 0

    for ch in chapters:
        ch_num = ch["num"]
        ch_title = ch["title"]
        tasks = ch["tasks"]
        print(
            f"\n=== Capítulo {ch_num}: {ch_title} ({ch['l2_count']} L2 / {ch['leaf_count']} folhas / {len(tasks)} queries) ===",
            flush=True,
        )

        results_map: dict[str, str] = {}
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {ex.submit(query_one, ch, task, args.force): task["task_id"] for task in tasks}
            for fut in as_completed(futs):
                task_id, body = fut.result()
                results_map[task_id] = body
                if body.startswith("[ERRO"):
                    total_err += 1
                else:
                    total_ok += 1

        md_lines = [f"# {ch_num} {ch_title}\n"]
        for item in ch["render_items"]:
            if item["kind"] == "heading":
                md_lines.append(f"\n{'#' * item['depth']} {item['prefix']} {item['title']}\n")
            else:
                body = results_map[item["task_id"]].strip()
                if body:
                    md_lines.append(f"\n{body}\n")

        full_md = "\n".join(md_lines).strip() + "\n"
        out_path = OUT_DIR / ch["filename"]
        out_path.write_text(full_md, encoding="utf-8")

        words = len(full_md.split())
        kb = len(full_md.encode("utf-8")) / 1024
        found_leaf_pairs = set(re.findall(r"^(#{2,5})\s+(\d+(?:\.\d+)+)\b", full_md, flags=re.MULTILINE))
        expected_pairs = [(t["heading_hashes"], ln) for t in tasks for ln, _, _ in t["leaves"]]
        missing_leaves = [f"{h} {ln}" for h, ln in expected_pairs if (h, ln) not in found_leaf_pairs]
        audit_note = (
            f" | MISSING_LEAVES={missing_leaves}"
            if missing_leaves
            else f" | leaves={len(expected_pairs)}/{len(expected_pairs)}"
        )
        print(f"  [SAVED] {out_path.name} ({words:,} words, {kb:.0f} KB{audit_note})", flush=True)

    # Rebuild 00_INDEX.md across all chapters present on disk
    all_l2 = sum(ch["l2_count"] for ch in all_chapters)
    all_leaves = sum(ch["leaf_count"] for ch in all_chapters)
    all_queries = sum(len(ch["tasks"]) for ch in all_chapters)
    index_lines = [
        f"# {root_title} — Base Enciclopédica Extraída (Handbook)\n",
        (
            f"Extraído exaustivamente em Português do Brasil ({len(all_chapters)} capítulos, {all_l2} L2, "
            f"{all_leaves} folhas em profundidade nativa `##`–`#####`, {all_queries} queries, "
            f"sem LaTeX, sem citações numéricas) a partir de `{MIND_MAP_FILE.name}`.\n"
        ),
        "| Cap. | Arquivo | L2 | Folhas | Queries | Palavras | Tamanho |",
        "| :-: | :--- | :-: | :-: | :-: | :-: | :-: |",
    ]
    total_words = 0
    latex_hits = 0
    cite_hits = 0
    for ch in all_chapters:
        ch_path = OUT_DIR / ch["filename"]
        if ch_path.exists():
            txt = ch_path.read_text(encoding="utf-8")
            words = len(txt.split())
            kb = len(txt.encode("utf-8")) / 1024
            total_words += words
            latex_hits += len(re.findall(r"(\\\(|\\\[|\$\$)", txt))
            cite_hits += len(re.findall(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", txt))
            index_lines.append(
                f"| **{ch['num']}** | [{ch['num']} — {ch['title']}](./{ch['filename']}) | "
                f"{ch['l2_count']} | {ch['leaf_count']} | {len(ch['tasks'])} | "
                f"{words:,} | {kb:.0f} KB |"
            )
        else:
            index_lines.append(
                f"| **{ch['num']}** | {ch['num']} — {ch['title']} *(pendente)* | "
                f"{ch['l2_count']} | {ch['leaf_count']} | {len(ch['tasks'])} | 0 | 0 KB |"
            )

    index_path = OUT_DIR / "00_INDEX.md"
    index_path.write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    print(
        f"\nALL DONE! ok={total_ok}/{total_queries} | err={total_err} | total_words={total_words:,} | "
        f"latex_hits={latex_hits} | citation_hits={cite_hits} | index={index_path}",
        flush=True,
    )


if __name__ == "__main__":
    main()
