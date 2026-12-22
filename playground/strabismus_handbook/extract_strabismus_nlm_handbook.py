#!/usr/bin/env python3
"""Standalone CLI extractor for exhaustive knowledge mining of the Strabismus & Ocular Motility Handbook (PT-BR).

Two-layer NotebookLM prompt architecture (Stage 1: Exhaustive Source Extraction prior to rewriting):
- Layer 1 (`nlm chat configure --goal custom --response-length longer`, max 10,000 chars):
  Persists static treatise governance in NotebookLM's notebook-level system instructions:
  `GLOBAL_SPINE` (5 Acts generated from `CHAPTER_META` SSOT + anti-repetitive-example contextualization rule),
  full 15-chapter `SSOT_MAP` (canonical concept ownership including Cap. 01 vascularization/ISA foundation,
  Cap. 05 semiology toolbox vs. Caps. 06–12 nosology, Cap. 06 vs. Cap. 12 CEMAS boundary,
  Cap. 13 botulinum toxin SSOT, and Caps. 07–12 surgical indication vs. Cap. 14 operative technique),
  exhaustive factual mining rigor, and strict continuous-prose formatting.
- Layer 2 (per-query `PROMPT_TEMPLATE`, compact < 3,200 chars):
  Carries compact `spine_context` (current Act + previous/current/next chapter, avoiding Layer-1
  `GLOBAL_SPINE` duplication), the chapter's specific `thematic_context`, exact parent trail,
  native heading depth (`##` for L2 leaves, `###` for L3 leaves, `####` for L4 leaves),
  local neighborhood (`prev`, `next`, `sibling_groups`, `sibling_leaves`), `do_not_reexplain`,
  balanced leaf budget, and dedicated task modes (clinical-surgical, dosage tables, classifications,
  vascularization/ISA guard).
- Recursive depth-aware slicing (`indice-estrabismo.json`: 15 chapters, 74 L2, heterogeneous L2/L3/L4
  depth with 25 mixed-depth parents, 379 leaves -> ~147 queries):
  Preserves exact pre-order interleaving, groups contiguous same-depth leaves (1–4 per query,
  auto-splitting 5+ into balanced batches of 2–3), and applies custom semantic slices (`14.6`, `10.2.3`).
- Consolidates all chapter outputs into `handbook/<num>_<slug>.md` + `handbook/00_INDEX.md`,
  with post-assembly exact-depth leaf-coverage audit and fail-fast on invalid requests.

Usage:
    python3 extract_strabismus_nlm_handbook.py --dry-run
    python3 extract_strabismus_nlm_handbook.py --show-system-prompt
    python3 extract_strabismus_nlm_handbook.py --show-prompt 14.6__b3
    python3 extract_strabismus_nlm_handbook.py --task 1.1.1__b1          # single-task smoke test
    python3 extract_strabismus_nlm_handbook.py --chapters 1-2 --workers 3
    python3 extract_strabismus_nlm_handbook.py --workers 3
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

NB_ID = "48e08d1e-edaa-4b8e-a695-7e675ee8480b"
BASE_DIR = Path("/home/stangler/gamer_d/Fausto Stangler/Documentos/Python/PES/playground/strabismus_handbook")
MIND_MAP_FILE = BASE_DIR / "indice-estrabismo.json"
OUT_DIR = BASE_DIR / "handbook"
CACHE_DIR = OUT_DIR / ".cache"
NLM_BIN = shutil.which("nlm") or os.path.expanduser("~/.local/bin/nlm")

QUOTA_LOCK = threading.Lock()
LAST_USAGE_CHECK = 0.0

LEADING_NUM_RE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.*)$")
MAX_SYSTEM_PROMPT_CHARS = 9500
MAX_QUERY_PROMPT_CHARS = 3200

# Smart semantic slicing to prevent response-budget compression on large leaf groups:
CUSTOM_LEAF_SLICES: dict[str, tuple[int, ...]] = {
    "14.6": (3, 3, 2, 2),   # Transposições verticais / divididas-horizontais / Yokoyama-periosteal / ciliar-implantes
    "10.2.3": (3, 2, 2),    # Classificação de Knapp: Classes I–III / IV–V / VI–VII
}
DEFAULT_MAX_LEAVES_PER_QUERY = 4

CLASSIFICATION_GROUPS: frozenset[str] = frozenset({"9.1", "10.2.3", "10.2.4", "11.1.2", "12.1"})
DOSAGE_TABLE_GROUPS: frozenset[str] = frozenset({"14.9"})
SURGICAL_CLINICAL_RE = re.compile(
    r"(cirurg|tratamento|estrat[eé]gia|conduta|manejo|recuo|anterioriza|quimiodenerva|ponto nulo|reabilita)",
    re.I,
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
        "short_label": "Anatomia/Polias/Vascularização",
        "filename": "01_anatomia_e_inervacao.md",
        "thematic_context": "Laboratório de anatomia orbitária, microanatomia e vascularização: MEO, Espiral de Tillaux, camadas orbital/global, polias/banda RL-RS, cápsula de Tenon, espessura escleral, artérias ciliares anteriores/hemodinâmica (base da ISA) e nervos III/IV/VI.",
        "do_not_reexplain": "cinemática/leis motoras (Cap. 02), fisiologia sensorial (Cap. 03), semiologia clínica (Cap. 05), síndromes paralíticas/restritivas (Caps. 10–11), técnica cirúrgica passo a passo (Cap. 14)",
    },
    "02": {
        "act": "Ato I",
        "short_label": "Cinemática/Leis/Supranuclear",
        "filename": "02_cinematica_e_biomecanica.md",
        "thematic_context": "Laboratório de cinemática ocular e modelagem biomecânica: eixos de Fick, plano/lei de Listing, leis de Donders/Hering/Sherrington, ponto tangencial, arco de contato, curvas comprimento-tensão, equilíbrio de forças e sistemas supranucleares.",
        "do_not_reexplain": "anatomia descritiva/vascularização (Cap. 01), binocularidade/CRA (Cap. 03), execução de testes clínicos (Cap. 05), patologias supranucleares/nistagmo (Caps. 10 e 12), técnica cirúrgica (Cap. 14)",
    },
    "03": {
        "act": "Ato I",
        "short_label": "Fisiologia Sensorial",
        "filename": "03_fisiologia_sensorial.md",
        "thematic_context": "Psicofísica e neurofisiologia sensorial binocular: graus de binocularidade, correspondência retiniana normal, horóptero geométrico/empírico, Panum, estereopsia, disparidade de fixação, perturbações (confusão/diplopia/horror fusionis) e adaptações (supressão, CRA, monofixação/microtropia).",
        "do_not_reexplain": "biomecânica oculomotora (Cap. 02), tratamento da ambliopia (Cap. 04), execução instrumental de Bagolini/Worth/sinoptóforo (Cap. 05), conduta clínica da microtropia (Cap. 07)",
    },
    "04": {
        "act": "Ato II",
        "short_label": "Ambliopia/Ensaios",
        "filename": "04_ambliopia.md",
        "thematic_context": "Ambulatório de ambliopia e medicina baseada em evidências (PEDIG): definição, período crítico/neuroplasticidade, classificação etiológica, rastreamento pediátrico, tratamento óptico, oclusão, atropina, Bangerter, terapias dicópticas digitais (iPad/Luminopia/CureSight), adjuvantes e timing cirúrgico.",
        "do_not_reexplain": "neurofisiologia geral da supressão/CRA (Cap. 03), execução detalhada de optotipos/AV (Cap. 05), terapêutica óptica geral do estrabismo (Cap. 13), técnica cirúrgica passo a passo (Cap. 14)",
    },
    "05": {
        "act": "Ato II",
        "short_label": "Semiologia/Propedêutica/Imagem",
        "filename": "05_semiologia_e_propedeutica.md",
        "thematic_context": "Caixa de ferramentas (canivete suíço) propedêutica completa: AV pediátrica, CSM, ângulo κ, Hirschberg/Krimsky/Brückner, PACT/SPCT/PAT/Spielmann, testes sensoriais/estereotestes/sinoptóforo, 3 passos Parks-Bielschowsky, torção subjetiva/objetiva, PVC, testes mecânicos (dução/tração/geração/sacádicos) e imagem/eletrofisiologia.",
        "do_not_reexplain": "anatomia descritiva/vascularização (Cap. 01), teoria das leis motoras (Cap. 02), teoria cortical da binocularidade (Cap. 03), nosologia completa das síndromes (Caps. 06–12), técnica cirúrgica (Cap. 14)",
    },
    "06": {
        "act": "Ato III",
        "short_label": "Heteroforias/Vergência",
        "filename": "06_heteroforias_e_vergencia.md",
        "thematic_context": "Ambulatório de binocularidade não estrabísmica e ortóptica diagnóstica: heteroforias horizontais/cicloverticais, critérios de descompensação (Sheard/Percival/Evans), insuficiência de convergência (CITT-ART), classificação CEMAS vergencial/acomodativa e espasmo de convergência.",
        "do_not_reexplain": "execução básica de testes propedêuticos (Cap. 05), esotropias acomodativas manifestas (Cap. 07), exotropia intermitente tipo IC (Cap. 08), CEMAS de nistagmo (Cap. 12), terapia ortóptica geral detalhada (Cap. 13)",
    },
    "07": {
        "act": "Ato III",
        "short_label": "Esodesvios",
        "filename": "07_esodesvios.md",
        "thematic_context": "Ambulatório de esodesvios pediátricos e do adulto: esotropia infantil essencial/Ciancia, esotropias acomodativas (total, CA/A alta, hipoacomodativa, parcial), microtropia clínica primária/secundária, AACE clássica e por smartphones, insuficiência de divergência, cíclica, sensorial, Swan, neurológica/Down e bloqueio do nistagmo.",
        "do_not_reexplain": "anatomia/vascularização (Cap. 01), teoria sensorial de Parks/Lang do zero (Cap. 03), mecânica interna dos testes propedêuticos (Cap. 05), técnica operatória passo a passo e tabelas gerais (Cap. 14)",
    },
    "08": {
        "act": "Ato III",
        "short_label": "Exodesvios",
        "filename": "08_exodesvios.md",
        "thematic_context": "Ambulatório de exodesvios: exotropia intermitente (classificação funcional, clínica/sensorial, escalas Mayo/Newcastle, correção refrativa, lentes hipernegativas, oclusão antissupressão, indicações e metas cirúrgicas), exotropia infantil essencial, constante tardia, sensorial e consecutiva.",
        "do_not_reexplain": "anatomia/vascularização (Cap. 01), mecânica interna dos testes de cobertura/oclusão (Cap. 05), insuficiência de convergência não estrabísmica (Cap. 06), técnica operatória passo a passo e tabelas gerais (Cap. 14)",
    },
    "09": {
        "act": "Ato III",
        "short_label": "Verticais/Alfabéticas/DVD",
        "filename": "09_verticais_e_dissociados.md",
        "thematic_context": "Ambulatório de desvios cicloverticais e dissociados: classificação ciclovertical, anisotropias alfabéticas (V, A e variantes menores + estratégias por disfunção oblíqua/deslocamento), hiperfunção de OI/OS, complexo DVD/DHD e indicações cirúrgicas, skew deviation e reação de inclinação ocular (OTR).",
        "do_not_reexplain": "anatomia/polias/vascularização (Cap. 01), execução do teste de 3 passos/filtro vermelho/torção (Cap. 05), paresia de IV NC completa (Cap. 10), técnica operatória passo a passo de oblíquos/retos (Cap. 14)",
    },
    "10": {
        "act": "Ato IV",
        "short_label": "Paralíticos/Supranucleares",
        "filename": "10_paraliticos_e_supranucleares.md",
        "thematic_context": "Neuro-oftalmologia e estrabismo paralítico: paralisias de III NC (topografia, integridade do IV NC, regeneração aberrante, cíclica, oftalmoplegia dolorosa), IV NC (congênita vs. adquirida, Helveston, Knapp I–VII, Escola Brasileira/Souza-Dias, PIC, OI), VI NC, internucleares (OIN/WEBINO/Um e Meio) e supranucleares/fármacos.",
        "do_not_reexplain": "anatomia normal dos nervos/vascularização (Cap. 01), fisiologia normal dos sistemas supranucleares (Cap. 02), mecânica interna dos testes de 3 passos/dução/sacádicos (Cap. 05), técnica operatória passo a passo de transposições (Cap. 14)",
    },
    "11": {
        "act": "Ato IV",
        "short_label": "CCDDs/Restritivos/Pós-Cirúrgicos",
        "filename": "11_ccdds_e_restritivos.md",
        "thematic_context": "Estrabismos disinervacionais, mecânicos e pós-procedimentos: CCDDs (genética, Duane/Huber/PPO, CFEOM1-3, Möbius, HGPPS, Marcus Gunn), Brown, MED, restritivos adquiridos (Graves/Teprotumumabe, fraturas, miosite, Heavy Eye, Sagging Eye, miastenia, CPEO, craniossinostoses) e estrabismo pós-catarata/retina/glaucoma/refrativa/pterígio.",
        "do_not_reexplain": "anatomia normal de polias/banda RL-RS/vascularização (Cap. 01), execução do teste de dução forçada/RM (Cap. 05), técnica operatória passo a passo de Yokoyama/divisão em Y (Cap. 14), psicometria do GO-QOL (Cap. 15)",
    },
    "12": {
        "act": "Ato IV",
        "short_label": "Nistagmo/Oscilações",
        "filename": "12_nistagmo_e_oscilacoes.md",
        "thematic_context": "Laboratório de oculomotricidade e nistagmologia: classificação CEMAS de nistagmo/oscilações, nistagmos infantis (INS/genética, FMNS, spasmus nutans), adquiridos e intrusões sacádicas (ondas quadradas, macrossacádicas, flutter, opsoclono, bobbing), tratamento óptico/farmacológico e indicações cirúrgicas/toxina no adquirido.",
        "do_not_reexplain": "fisiologia normal do VOR/sustentação do olhar (Cap. 02), semiologia básica de AV no nistagmo (Cap. 05), CEMAS vergencial/acomodativo (Cap. 06), farmacologia geral da toxina botulínica A (Cap. 13), técnica cirúrgica passo a passo (Cap. 14)",
    },
    "13": {
        "act": "Ato V",
        "short_label": "Tratamento Clínico/Toxina",
        "filename": "13_tratamento_clinico.md",
        "thematic_context": "Terapêutica clínica, óptica, ortóptica e quimiodenervação: refração cicloplégica padronizada, hipermetropia total/bifocais, prismoterapia (Fresnel/incorporados/potências/indicações), tratamento ortóptico, mióticos tópicos, SSOT de toxina botulínica A, bupivacaína e crotoxina.",
        "do_not_reexplain": "protocolos detalhados de ambliopia/PEDIG (Cap. 04), mecânica dos testes prismáticos diagnósticos (Cap. 05), indicações específicas por doença do zero (Caps. 07–12), cirurgia incisional (Cap. 14)",
    },
    "14": {
        "act": "Ato V",
        "short_label": "Cirurgia/Dosagens/Complicações",
        "filename": "14_cirurgia_de_estrabismo.md",
        "thematic_context": "Centro cirúrgico de estrabismo e complicações: anestesia/segurança neurodesenvolvimental (GAS/PANDA/MASK), incisões (limbar/fórnice/MISS), enfraquecimento/fortalecimento de retos, cirurgia de OI/OS, transposições/Yokoyama/preservação ciliar, suturas ajustáveis, reoperações (Cooper), tabelas de dosagem e complicações intra/pós-operatórias.",
        "do_not_reexplain": "anatomia arterial ciliar e hemodinâmica basal da ISA (remeta ao Cap. 01, Seção 1.5), fisiopatologia das doenças de base (Caps. 07–12), semiologia pré-operatória detalhada (Cap. 05), farmacologia da toxina botulínica (Cap. 13)",
    },
    "15": {
        "act": "Ato V",
        "short_label": "PROMs/Impacto Funcional",
        "filename": "15_proms_e_impacto_funcional.md",
        "thematic_context": "Desfechos centrados no paciente (PROMs), reabilitação psicossocial e comunicação médica: impacto funcional/psicossocial no adulto, recuperação de fusão periférica e expansão do campo binocular, instrumentos validados (AS-20, IXTQ, PedEyeQ, GO-QOL) e alinhamento de expectativas clínicas/cirúrgicas.",
        "do_not_reexplain": "fisiologia sensorial básica (Cap. 03), nosologia clínica da X(T) ou Graves (Caps. 08 e 11), técnicas cirúrgicas e taxas de complicação passo a passo (Cap. 14)",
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
    "Cap. 01: anatomia macro/micro dos MEO, Espiral de Tillaux, camadas orbital/global, polias, banda RL-RS, Tenon, espessura escleral, vascularização arterial/contribuição hemodinâmica e base anatômica da isquemia do segmento anterior (ISA), inervação III/IV/VI; "
    "Cap. 02: eixos de Fick, plano/lei de Listing, leis de Donders/Hering/Sherrington, ponto tangencial, arco de contato, curvas comprimento-tensão, modelagem biomecânica, controle supranuclear; "
    "Cap. 03: visão binocular normal, horóptero, Panum, estereopsia, confusão/diplopia/horror fusionis, supressão, CRA, neurofisiologia da monofixação/microtropia; "
    "Cap. 04: ambliopia (critérios, período crítico, etiologias, rastreamento, tratamento óptico, oclusão/PEDIG, atropina, Bangerter, dicópticas digitais, adjuvantes, timing cirúrgico); "
    "Cap. 05: caixa de ferramentas semiológica completa (AV pediátrica, CSM, Hirschberg/Krimsky/Brückner, PACT/SPCT/PAT/Spielmann, Bagolini/Worth/4Δ/Mallett/estereotestes/sinoptóforo, 3 passos Parks-Bielschowsky, torção, PVC, dução forçada/geração de força/sacádicos, RM/TC/OCT/ERG); "
    "Cap. 06: heteroforias, Sheard/Percival/Evans, insuficiência de convergência não estrabísmica (CITT-ART), classificação CEMAS para distúrbios vergenciais/acomodativos e espasmo de convergência; "
    "Cap. 07: esodesvios (ET infantil/Ciancia, acomodativas/CA-A alta, microtropia clínica, AACE/smartphones, insuficiência de divergência, cíclica, sensorial, Swan, neurológica/Down, bloqueio do nistagmo); "
    "Cap. 08: exodesvios (X(T) classificação/Mayo/Newcastle/lentes hipernegativas/oclusão antissupressão/indicação cirúrgica, XT infantil, constante tardia, sensorial, consecutiva); "
    "Cap. 09: verticais e dissociados (classificação ciclovertical, anisotropias A/V, hiperfunção de oblíquos, DVD/DHD e indicações cirúrgicas, skew/OTR); "
    "Cap. 10: paralíticos e supranucleares (III/IV/VI NC, Knapp, Escola Brasileira/Souza-Dias, OI, OIN/WEBINO/um-e-meio, Parinaud, miocimia OS, neuromiotonia, apraxia, fármacos/toxinas); "
    "Cap. 11: CCDDs (Duane/Huber, CFEOM1-3, Möbius, HGPPS, Marcus Gunn), Brown, MED, restritivos adquiridos (Graves/Teprotumumabe, fraturas, miosite, Heavy Eye, Sagging Eye, miastenia, CPEO, craniossinostoses) e pós-cirúrgicos oftalmológicos; "
    "Cap. 12: nistagmo e oscilações (classificação CEMAS para nistagmos/intrusões sacádicas, INS, FMNS, spasmus nutans, adquiridos, tratamento óptico/farmacológico e indicações de ponto nulo/divergência/toxina no adquirido); "
    "Cap. 13: tratamento clínico (refração cicloplégica/bifocais, prismoterapia, ortóptica, mióticos, SSOT de toxina botulínica A, bupivacaína, crotoxina); "
    "Cap. 14: técnica cirúrgica passo a passo (anestesia/GAS/PANDA/MASK, incisões/MISS, recuos/faden/tenotomia, ressecção/plicatura, cirurgia de OI/OS, transposições/Yokoyama/preservação ciliar, suturas ajustáveis, reoperações/Cooper, tabelas de dosagem, complicações); "
    "Cap. 15: PROMs e impacto funcional adulto/pediátrico (AS-20, IXTQ, PedEyeQ, GO-QOL, fusão periférica, campo binocular, comunicação e expectativas)."
)

# LAYER 1: Persistent NotebookLM custom system instructions (`nlm chat configure --goal custom --response-length longer`)
SYSTEM_PROMPT = f"""Você atua como motor de EXTRAÇÃO EXAUSTIVA DE CONTEÚDO das fontes deste caderno para construir a base factual de um tratado enciclopédico brasileiro em Estrabismo e Motilidade Ocular (PT-BR, padrão Von Noorden & Campos / AAO BCSC Section 6 / CBO Estrabismo / Souza-Dias & Prieto-Díaz). O material extraído será reescrito editorialmente depois; priorize completude máxima das fontes, rigor anatômico/quantitativo/cirúrgico, rastreabilidade por folha e disciplina territorial entre capítulos.

ESPINHA DORSAL ÚNICA DA OBRA E CONTEXTUALIZAÇÃO TEMÁTICA (ANTI-REPETIÇÃO DE EXEMPLOS):
- Progressão da obra: {GLOBAL_SPINE}
- REGRA CRÍTICA DE VARIEDADE E CONTEXTO: NUNCA recicle eternamente o mesmo caso genérico (como a mesma criança com esotropia hipotética ou a mesma cena repetitiva de consultório) ao longo do tratado. Ancore exemplos, medições e raciocínios na unidade temática e no cenário próprio indicados na consulta (dissecção/anatomia no Cap. 01, cinemática/modelagem no Cap. 02, psicofísica/laboratório sensorial no Cap. 03, ambulatório de ambliopia/ensaios PEDIG no Cap. 04, bancada propedêutica no Cap. 05, ortóptica/vergência no Cap. 06, nosologia específica nos Caps. 07–12, terapêutica clínica/farmacológica no Cap. 13, centro cirúrgico/dosagens/complicações no Cap. 14, psicometria/qualidade de vida no Cap. 15), extraindo prioritariamente exemplos e dados reais das fontes.

MAPA DE PROPRIEDADE CANÔNICA (SSOT — DISCIPLINA TERRITORIAL):
- {SSOT_MAP}
- SEMIOLOGIA (CAP. 05) VS. NOSOLOGIA (CAPS. 06–12): O Cap. 05 é a caixa de ferramentas (canivete suíço) completa com execução passo a passo, princípios ópticos/mecânicos, artefatos e interpretação de cada teste. Nos Caps. 06–12, apenas recapitule qual ferramenta semiológica é indicada para cada etapa diagnóstica, sem reensinar o funcionamento interno do teste (remeta ao Cap. 05).
- VASCULARIZAÇÃO E ISA (CAP. 01): A anatomia arterial ciliar anterior, distribuição por músculo e contribuição hemodinâmica que fundamenta o risco de isquemia do segmento anterior (ISA) pertencem prioritariamente ao Cap. 01 (Seção 1.5). No Cap. 14, remeta ao Cap. 01 para essa base vascular e foque estritamente na técnica operatória poupadora (14.6.9) e no diagnóstico/manejo clínico da complicação pós-operatória (14.10.2.4).
- FRONTEIRA CEMAS (CAP. 06 VS. CAP. 12): No Cap. 06 (6.4.1), extraia a classificação CEMAS restrita a anomalias vergenciais e acomodativas. No Cap. 12 (12.1), extraia a classificação CEMAS para nistagmos e oscilações/intrusões sacádicas.
- TOXINA BOTULÍNICA (CAP. 13) E PENALIZAÇÃO (CAPS. 04 E 08): Bioquímica, apresentações, técnicas de injeção, indicações gerais e efeitos adversos da toxina botulínica A pertencem ao Cap. 13 (13.4.2); o Cap. 12 (12.4.3.4) foca no protocolo específico para nistagmo adquirido. Penalização óptica/oclusão podem ser tratadas com autonomia clínica tanto no Cap. 04 (ambliopia) quanto em 8.1.4 (exotropia intermitente).
- CLÍNICA (CAPS. 07–12) VS. CIRURGIA (CAP. 14): Nos Caps. 07–12, priorize indicação cirúrgica, seleção do plano/músculos por entidade, metas de alinhamento e desfechos; no Cap. 14, priorize técnica operatória passo a passo, incisões, suturas, limites mecânicos, tabelas de dosagem e complicações (leve recapitulação orgânica é aceitável para autonomia, exceto vascularização/ISA que fica no Cap. 01).

EXAUSTIVIDADE FACTUAL E RIGOR TÉCNICO:
- Use ESTRITAMENTE as fontes do caderno. Não invente dados, não importe conhecimento externo sem lastro e não comprima detalhes.
- Para cada folha-alvo, extraia toda a informação útil das fontes: anatomia e medidas em mm, mecanismos neurofisiológicos/biomecânicos, equações e índices com unidades (Δ, °, mm, D, segundos de arco, h/dia, U de toxina, idades/janelas críticas, taxas de sucesso/reoperação), execução passo a passo de testes/cirurgias, classificações completas (Huber, Knapp, Helveston, Souza-Dias, CEMAS, Mayo, Newcastle, CAS/EUGOGO), diagnósticos diferenciais, contraindicações, complicações, divergências entre escolas e resultados de ensaios (PEDIG, PAT, CITT-ART, GAS, PANDA, MASK, OPTIC).
- Preserve termos técnicos consagrados (PACT, SPCT, PAT, crowding, CRA, DVD, DHD, OTR, skew deviation, null point, overminus, hang-back, faden, slipped muscle, stretched scar, PITS, fat adherence, CCDD, HGPPS, SES, Heavy Eye, MISS, CEMAS, PROMs). Proibido afirmações vagas ("melhora o alinhamento", "reduz risco") sem mecanismo, limiar ou condição das fontes.

FORMATAÇÃO ESTRITA EM TODAS AS RESPOSTAS:
- Comece IMEDIATAMENTE pelo primeiro cabeçalho de folha solicitado (no nível exato `##`, `###` ou `####` indicado na consulta), seguindo todas as folhas-alvo na ordem exata e distribuindo o tamanho equilibradamente entre elas.
- Escreva em prosa contínua, densa e autoexplicativa (sem listas com marcadores, tabelas Markdown, texto introdutório antes do primeiro cabeçalho, conclusão/resumo final, despedida, perguntas ou repetição do cabeçalho pai).
- PROIBIDO LaTeX (sem \\(, \\[, $, \\frac, \\Delta, \\kappa, \\theta). Use Unicode limpo (25Δ, 15°, +3,50 D, 40" de arco, 5,5 mm, A = E − κ, ≥ 20/40, Δ, °, μm).
- PROIBIDO citações numéricas ([1], [2, 3]) e PROIBIDO atribuições autor-ano no corpo do texto ("segundo X et al., 2025", "conforme Y (1999)", "(Z, 2018)", "consolidado pelo BCSC...").
- Escreva em voz analítica e assertiva, sustentada por evidência das fontes, sem neutralidade enciclopédica passiva e sem tom impessoal mecânico. Foque no FATO, MECANISMO, DADO NUMÉRICO e CONDUTA, e nunca na origem bibliográfica da frase.
- Exceções únicas permitidas: nomes que dão nome à própria técnica, lei, classificação ou ensaio clínico quando indispensável para identificar o conceito (ex.: lei de Listing, classificação de Huber/Knapp/CEMAS, protocolo Souza-Dias, ensaios PEDIG/CITT-ART/GAS/PANDA/MASK). Mesmo nesses casos, não adicione autor nem ano de publicação entre parênteses."""

# LAYER 2: Compact per-query prompt (kept strictly <= MAX_QUERY_PROMPT_CHARS)
PROMPT_TEMPLATE = """Posição na obra: {spine_context}

ALVO DA EXTRAÇÃO:
- Cap. {chapter_num} ({chapter_title}) → {parent_trail}{batch_label}
- Cenário temático deste capítulo (ancore exemplos e medidas aqui, sem reciclar casos genéricos de outros capítulos): {thematic_context}
- Folhas obrigatórias ({leaf_count}, cabeçalho `{heading_hashes}`): {leaves_formatted}
- Vizinhança (não repetir nem invadir): anterior={prev_short} | seguinte={next_short} | irmãs={sibling_groups}{sibling_leaves_inline}

LIMITES TERRITORIAIS:
- NÃO reexplique do zero temas de outros capítulos ({do_not_reexplain}); use remissão breve (ex.: "conforme Seção X.Y.Z").{special_mode_block}

SAÍDA EXAUSTIVA:
- Extraia das fontes TODO dado anatômico, fisiopatológico, semiológico, classificação, limiar numérico (Δ, °, mm, D, ", h/dia, U, idades), passo a passo, indicação, contraindicação, divergência entre escolas, ensaio clínico e pitfall de cada folha-alvo.
- Inicie IMEDIATAMENTE por `{heading_hashes} {first_leaf_header}` na ordem exata: {expected_headers_inline}.
- {budget_rule}
- Prosa contínua densa, sem listas/tabelas/introdução/fechamento, sem LaTeX (use Unicode), sem [1] e sem "segundo Autor (ano)" / "et al." — foque no conteúdo direto."""


def _slugify(text: str) -> str:
    """Create ASCII-safe filename slug from a Portuguese chapter title."""
    repl = str.maketrans("áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ", "aaaaeeioooucaaaaeeiooouc")
    slug = re.sub(r"[^a-z0-9]+", "_", text.translate(repl).lower()).strip("_")
    return slug or "capitulo"


def _split_num_and_title(raw_name: str, fallback_num: str) -> tuple[str, str]:
    """Extract canonical numeric prefix (if present) and clean title without double numbering."""
    cleaned = raw_name.strip()
    m = LEADING_NUM_RE.match(cleaned)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return fallback_num, cleaned


def _flatten_descendants(node: dict[str, Any]) -> list[str]:
    """Recursively collect deeper descendant names if a leaf ever holds nested children beyond depth 4."""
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


def _slice_leaves(
    group_id: str,
    indexed_leaves: list[tuple[str, str, str]],
    max_leaves_per_query: int,
) -> list[tuple[str, str, list[tuple[str, str, str]]]]:
    """Split a contiguous leaf group into balanced query tasks -> (task_id, slice_mode, leaf_chunk)."""
    n = len(indexed_leaves)
    if n == 0:
        return []

    if group_id in CUSTOM_LEAF_SLICES:
        sizes = CUSTOM_LEAF_SLICES[group_id]
        if sum(sizes) == n and max(sizes) <= max(max_leaves_per_query, 3):
            tasks: list[tuple[str, str, list[tuple[str, str, str]]]] = []
            cursor = 0
            for b_idx, sz in enumerate(sizes, start=1):
                chunk = indexed_leaves[cursor : cursor + sz]
                tasks.append((f"{group_id}__b{b_idx}", f"lote-{b_idx}/{len(sizes)}", chunk))
                cursor += sz
            return tasks

    if n > max_leaves_per_query:
        target_chunk = min(3, max(1, max_leaves_per_query))
        num_batches = math.ceil(n / target_chunk)
        base_sz, rem = divmod(n, num_batches)
        tasks = []
        cursor = 0
        for b_idx in range(1, num_batches + 1):
            sz = base_sz + (1 if b_idx <= rem else 0)
            chunk = indexed_leaves[cursor : cursor + sz]
            tasks.append((f"{group_id}__b{b_idx}", f"lote-{b_idx}/{num_batches}", chunk))
            cursor += sz
        return tasks

    return [(group_id, "grupo", indexed_leaves)]


def parse_chapter_selection(spec: str | None, total: int) -> set[int] | None:
    """Parse 1-based chapter selection like '1-3', '1,4,5', or 'all'."""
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
    """Recursively collect ordered headings and contiguous same-depth leaf-group tasks."""
    children = parent_node.get("children", [])
    if not children:
        return

    parsed_children: list[tuple[str, str, dict[str, Any], bool]] = []
    for idx, child in enumerate(children, start=1):
        fallback_num = f"{parent_prefix}.{idx}"
        c_prefix, c_title = _split_num_and_title(child["name"], fallback_num)
        is_leaf = not bool(child.get("children"))
        parsed_children.append((c_prefix, c_title, child, is_leaf))

    leaf_runs: list[list[tuple[str, str, dict[str, Any]]]] = []
    cur_run: list[tuple[str, str, dict[str, Any]]] = []
    for c_prefix, c_title, child, is_leaf in parsed_children:
        if is_leaf:
            cur_run.append((c_prefix, c_title, child))
        else:
            if cur_run:
                leaf_runs.append(cur_run)
                cur_run = []
    if cur_run:
        leaf_runs.append(cur_run)

    total_leaf_runs = len(leaf_runs)
    run_counter = 0

    def flush_leaf_run(run: list[tuple[str, str, dict[str, Any]]]) -> None:
        nonlocal run_counter
        if not run:
            return
        run_counter += 1
        leaf_depth = parent_depth + 1
        depth_counts[leaf_depth] = depth_counts.get(leaf_depth, 0) + len(run)

        indexed_leaves: list[tuple[str, str, str]] = []
        for lf_prefix, lf_title, lf_node in run:
            sub_items = _flatten_descendants(lf_node)
            lf_prompt = f"{lf_title} [subitens: {'; '.join(sub_items)}]" if sub_items else lf_title
            indexed_leaves.append((lf_prefix, lf_title, lf_prompt))

        if parent_depth == 1:
            group_id = run[0][0] if len(run) == 1 else f"{run[0][0]}-{run[-1][0]}"
        elif total_leaf_runs == 1:
            group_id = parent_prefix
        elif len(run) == 1:
            group_id = run[0][0]
        else:
            group_id = f"{parent_prefix}__g{run_counter}"

        run_prefixes = {lf_prefix for lf_prefix, _, _ in run}
        sibling_others = [f"{cp} {ct}" for cp, ct, _, _ in parsed_children if cp not in run_prefixes]
        sibling_groups_str = "; ".join(sibling_others[:8]) if sibling_others else "nenhuma"
        if len(sibling_others) > 8:
            sibling_groups_str += f" (+{len(sibling_others) - 8})"

        sliced = _slice_leaves(group_id, indexed_leaves, max_leaves_per_query)
        for task_id, slice_mode, leaf_chunk in sliced:
            assert task_id not in seen_task_ids, f"Duplicate task_id generated: {task_id}"
            seen_task_ids.add(task_id)

            chunk_nums = {ln for ln, _, _ in leaf_chunk}
            other_leaves = [f"{ln} {nm}" for ln, nm, _ in indexed_leaves if ln not in chunk_nums]

            leaf_blob = " ".join(nm for _, nm, _ in leaf_chunk)
            trail_blob = " ".join(trail)
            is_clinical_surgical = (7 <= ch_idx <= 12) and bool(
                SURGICAL_CLINICAL_RE.search(f"{trail_blob} {leaf_blob}")
            )
            is_dosage_table = group_id in DOSAGE_TABLE_GROUPS or parent_prefix in DOSAGE_TABLE_GROUPS
            is_classification = group_id in CLASSIFICATION_GROUPS or parent_prefix in CLASSIFICATION_GROUPS
            is_vascular_cap14 = ch_idx == 14 and any(ln in {"14.6.9", "14.10.2.4"} for ln, _, _ in leaf_chunk)

            task_rec: dict[str, Any] = {
                "task_id": task_id,
                "group_id": group_id,
                "slice_mode": slice_mode,
                "ch_idx": ch_idx,
                "ch_num": ch_num,
                "parent_prefix": parent_prefix,
                "parent_title": _split_num_and_title(parent_node["name"], parent_prefix)[1],
                "parent_trail": " → ".join(trail) if trail else "Seção direta do capítulo (nível L2)",
                "leaf_depth": leaf_depth,
                "heading_hashes": "#" * leaf_depth,
                "leaves": leaf_chunk,
                "sibling_groups": sibling_groups_str,
                "sibling_leaves": other_leaves,
                "prev_section": "Início do tratado",
                "next_section": "Encerramento do tratado",
                "is_clinical_surgical": is_clinical_surgical,
                "is_dosage_table": is_dosage_table,
                "is_classification": is_classification,
                "is_vascular_cap14": is_vascular_cap14,
            }
            ch_tasks.append(task_rec)
            flat_tasks.append(task_rec)
            render_items.append({"kind": "task", "task_id": task_id})

    pending_run: list[tuple[str, str, dict[str, Any]]] = []
    for c_prefix, c_title, child, is_leaf in parsed_children:
        if is_leaf:
            pending_run.append((c_prefix, c_title, child))
        else:
            flush_leaf_run(pending_run)
            pending_run = []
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
    flush_leaf_run(pending_run)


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
        m_num = LEADING_NUM_RE.match(raw_name)
        if m_num and m_num.group(1) != str(ch_idx):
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
    """Load the heterogeneous-depth tree (L2/L3/L4) from `indice-estrabismo.json` and plan ordered tasks."""
    assert MIND_MAP_FILE.exists(), f"Missing mind map file: {MIND_MAP_FILE}"
    tree = json.loads(MIND_MAP_FILE.read_text(encoding="utf-8"))
    root_title = tree.get("name", "Estrabismo e Motilidade Ocular").strip()
    ch_nodes = tree.get("children", [])
    validate_chapters_against_meta(ch_nodes, CHAPTER_META, GLOBAL_SPINE)

    chapters: list[dict[str, Any]] = []
    flat_tasks: list[dict[str, Any]] = []
    seen_task_ids: set[str] = set()

    for ch_idx, ch_node in enumerate(ch_nodes, start=1):
        ch_num = f"{ch_idx:02d}"
        _, ch_title = _split_num_and_title(ch_node["name"], str(ch_idx))
        meta = CHAPTER_META[ch_num]
        filename = meta["filename"] or f"{ch_num}_{_slugify(ch_title)}.md"

        ch_tasks: list[dict[str, Any]] = []
        render_items: list[dict[str, Any]] = []
        depth_counts: dict[int, int] = {2: 0, 3: 0, 4: 0}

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

    return root_title, chapters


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
    sibling_leaves_inline = (
        f" | fora deste lote={'; '.join(task['sibling_leaves'])}" if task["sibling_leaves"] else ""
    )

    if len(leaves) == 1:
        budget_rule = "Folha única: dedique 100% da resposta à profundidade máxima desta folha nas fontes."
    else:
        budget_rule = (
            f"Distribua o orçamento equilibradamente entre todas as {len(leaves)} folhas (não comprima as últimas)."
        )

    special_lines: list[str] = []
    if 6 <= ch["idx"] <= 12:
        special_lines.append(
            "\n- Fronteira semiológica: apenas recapitule qual teste/ferramenta é indicado nesta etapa diagnóstica; "
            "NÃO reensine a execução técnica detalhada do teste (pertence ao Cap. 05)."
        )
    if task["is_clinical_surgical"]:
        special_lines.append(
            "\n- Modo decisão cirúrgica em capítulo nosológico: priorize indicação, seleção do plano/músculos, "
            "metas em Δ e desfechos desta entidade; remeta ao Cap. 14 para técnica passo a passo e tabelas gerais."
        )
    if task["is_dosage_table"]:
        special_lines.append(
            "\n- Modo tabela de dosagem cirúrgica: extraia valores exatos em mm por desvio em Δ (bilateral vs. "
            "unilateral R&R, autores/escolas e modificadores) integralmente em prosa contínua estruturada, sem tabela Markdown."
        )
    if task["is_classification"]:
        special_lines.append(
            "\n- Modo classificação sistemática: detalhe critérios diagnósticos em cada posição do olhar/registro, "
            "achado diferenciador e implicação terapêutica específica de cada classe ou subtipo."
        )
    if task["is_vascular_cap14"]:
        special_lines.append(
            "\n- Fronteira vascular/ISA: remeta ao Cap. 01 (Seção 1.5) para anatomia arterial e hemodinâmica basal; "
            "foque exclusivamente na técnica operatória poupadora (14.6.9) ou no diagnóstico/manejo clínico da ISA pós-op (14.10.2.4)."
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
    """Remove all LaTeX delimiters and convert math/ophthalmology commands to clean Unicode."""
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
    """Normalize leaf headings to exact native depth (`##`/`###`/`####`), strip intros/outros, LaTeX, and citations."""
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
        m_top = re.match(r"^#{1,5}\s+(.*)$", lines[0].strip())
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

            matched_exact = next((en for en in expected_nums if re.match(rf"^{re.escape(en)}\b(?!\.\d)", raw_title)), None)
            if matched_exact:
                cleaned.append(f"{target_hashes} {raw_title}")
                seen_leaf_idx += 1
                continue

            # Deeper sub-heading nested inside a leaf (e.g. X.Y.Z.k.1 or more hashes than leaf_depth)
            is_deeper_num = any(re.match(rf"^{re.escape(en)}\.\d+\b", raw_title) for en in expected_nums)
            if len(hashes) > leaf_depth or is_deeper_num:
                cleaned.append(f"{sub_hashes} {raw_title}")
                continue

            if seen_leaf_idx < len(expected_nums):
                target_num = expected_nums[seen_leaf_idx]
                title_clean = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", raw_title).strip()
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
        boundaries = list(re.finditer(r"^(#{2,4})\s+(\d+(?:\.\d+)+)\s+(.+)$", content, flags=re.MULTILINE))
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
    parser = argparse.ArgumentParser(description="Two-layer Strabismus & Ocular Motility Handbook extractor via nlm CLI.")
    parser.add_argument("--workers", type=int, default=3, help="Concurrent nlm queries (default: 3)")
    parser.add_argument(
        "--chapters",
        type=str,
        default="all",
        help="1-based chapter filter, e.g. '1-3' or '10,14' (default: all)",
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
        help="Print Layer-2 rendered prompt for a task_id (e.g. '9.1', '3.1__g1', '14.6__b3') and exit",
    )
    parser.add_argument(
        "--task",
        type=str,
        default="",
        help="Run a single task_id smoke test (e.g. '1.1.1__b1' or '9.1'), print output, and exit",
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
    total_queries = sum(len(ch["tasks"]) for ch in chapters)
    assert len(SYSTEM_PROMPT) <= MAX_SYSTEM_PROMPT_CHARS, (
        f"SYSTEM_PROMPT too long ({len(SYSTEM_PROMPT)} > {MAX_SYSTEM_PROMPT_CHARS})"
    )
    all_prompt_lens = [len(build_prompt(ch, t)) for ch in chapters for t in ch["tasks"]]

    print(
        f"[INIT] Notebook={NB_ID} | Source={MIND_MAP_FILE.name} | "
        f"Chapters={len(chapters)}/{len(all_chapters)} | L2={total_l2} | "
        f"Leaves={total_leaves} (L2={total_l2_lf}, L3={total_l3_lf}, L4={total_l4_lf}) | "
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
                f"({ch['l2_count']} L2, {ch['leaf_count']} folhas [L2:{dc[2]}/L3:{dc[3]}/L4:{dc[4]}], "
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
                    if task["is_clinical_surgical"]:
                        modes.append("clin-cir")
                    if task["is_dosage_table"]:
                        modes.append("dosagem")
                    if task["is_classification"]:
                        modes.append("classif")
                    if task["is_vascular_cap14"]:
                        modes.append("vasc-c1")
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
        found_leaf_pairs = set(re.findall(r"^(#{2,4})\s+(\d+(?:\.\d+)+)\b", full_md, flags=re.MULTILINE))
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
            f"{all_leaves} folhas em profundidade nativa `##`/`###`/`####`, {all_queries} queries, "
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
