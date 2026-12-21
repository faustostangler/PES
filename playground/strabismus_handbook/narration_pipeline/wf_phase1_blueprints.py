"""Phase 1 Workflow (`run_workflow`): Generate per-chapter Narrative Blueprints from `.cache` units.

Anchors EVERY chapter blueprint in:
- The constant 5-Act `GLOBAL_SPINE` across all 15 chapters of the Strabismus treatise;
- The specific Act scenario (`Ato I–V`) and Chapter thematic setting (`thematic_context`);
- Exact inter-chapter / inter-act handoffs and anti-repetition of examples and NERs;
- `cresmo-gap-filler` + `cresmo-expander` + `veritassium-telling` + `elementar-telling` + `teleprompter-telling`.

Run via `run_workflow`:
    ScriptPath: ".../playground/strabismus_handbook/narration_pipeline/wf_phase1_blueprints.py"
    Args: {"chapters": "1-3", "concurrency": 3}   # or {"chapters": "all", "concurrency": 3}
"""

import asyncio
import json
import os
import subprocess

PIPELINE_DIR = "/home/stangler/gamer_d/Fausto Stangler/Documentos/Python/PES/playground/strabismus_handbook/narration_pipeline"
MANIFEST_PATH = os.path.join(PIPELINE_DIR, "manifest.json")
PREPARE_SCRIPT = os.path.join(PIPELINE_DIR, "prepare_manifest.py")
SSOT_DIR = os.path.join(PIPELINE_DIR, "ssot")

if not os.path.exists(MANIFEST_PATH):
    subprocess.run(["python3", PREPARE_SCRIPT], check=True)

MANIFEST = json.load(open(MANIFEST_PATH, encoding="utf-8"))
GLOBAL_SPINE = MANIFEST["global_spine"]
SSOT_MAP = MANIFEST["ssot_map"]
ACTS_BY_NUM = {a["act_num"]: a for a in MANIFEST["acts"]}

CH_SPEC = str(args.get("chapters", "all")).strip()
CONCURRENCY = int(args.get("concurrency", 3))
FORCE = bool(args.get("force", False))


def select_chapters(spec: str, chapters: list[dict]) -> list[dict]:
    if not spec or spec.lower() == "all":
        return chapters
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
    return [c for c in chapters if c["ch_idx"] in wanted]


SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string"},
        "path": {"type": "string"},
        "bytes": {"type": "integer"},
        "verified_facts_count": {"type": "integer"},
    },
    "required": ["status", "path", "bytes"],
}


async def run_blueprint(ch: dict, sem: asyncio.Semaphore) -> dict:
    out_path = ch["blueprint_path"]
    if not FORCE and os.path.exists(out_path) and os.path.getsize(out_path) > 4000:
        subprocess.run(["python3", PREPARE_SCRIPT, "--slice-blueprint", ch["ch_num"]], check=False)
        log(f"[SKIP] Blueprint ch{ch['ch_num']} already exists ({os.path.getsize(out_path)} B)")
        return {"ch": ch["ch_num"], "status": "skipped", "bytes": os.path.getsize(out_path)}

    act = ACTS_BY_NUM[ch["act_num"]]
    units_list = "\n".join(
        f"- idx={u['index']} | id=`{u['id']}` | task=`{u['task_id']}` | is_new_h2={u['is_new_h2']} | "
        f"first_ch={u['is_first_in_chapter']} | last_ch={u['is_last_in_chapter']} | "
        f"trail=`{u['parent_trail']}` | folhas={'; '.join(u['leaves'])} ({u['words']}w) | arq=`{u['src_path']}`"
        for u in ch["units"]
    )
    act_chapters_str = ", ".join(f"Cap. {n:02d}" for n in act["chapters"])

    prompt = f"""Você é o Arquiteto Narrativo e Médico Editor-Chefe de um tratado enciclopédico em áudio/teleprompter de Oftalmologia Pediátrica e Estrabismo (PT-BR).

### ESPINHA DORSAL CONSTANTE DO TRATADO (NÃO DESVIAR):
- **Progressão global (5 Atos / 15 Capítulos)**: {GLOBAL_SPINE}
- **Mapa de propriedade canônica (SSOT territorial)**: {SSOT_MAP}
- **Ato atual**: Ato {act['act_roman']} — *{act['act_title']}* ({act_chapters_str})
- **Cenário do Ato {act['act_roman']}**: {act['act_scenario']}
- **Passagem de bastão do Ato**: entrada="{act['act_handoff_in']}" | saída="{act['act_handoff_out']}"
- **Cenário específico do Cap. {ch['ch_num']} ({ch['title']})**: {ch['thematic_context']}
- **Fronteira territorial (NÃO reexplicar do zero)**: {ch['do_not_reexplain']}
- **Capítulos vizinhos**: anterior=`{ch['prev_chapter']}` | seguinte=`{ch['next_chapter']}`

### Sua Missão (Fase 1 — Blueprint Narrativo do Cap. {ch['ch_num']})
Leia os arquivos de cache convertidos (`src_path`) de TODAS as {ch['unit_count']} unidades deste capítulo ({ch['total_words']:,} palavras ao todo) — ou leia o capítulo consolidado `{ch['handbook_md_path']}` em blocos de `ByteOffset` (de 46080 em 46080 bytes) se for mais eficiente — e consulte `{SSOT_DIR}/universal_antipattern.md`.
Salve o blueprint completo em `{out_path}` (`write_file(Overwrite=True)`).

### Unidades do Cap. {ch['ch_num']} (ordem exata do `.cache`):
{units_list}

### Verificação Factual Cirúrgica:
Use `search_web` de forma cirúrgica (3 a 6 buscas objetivas no máximo) para verificar datas exatas, anos de nascimento/morte, instituições, cidades, ensaios clínicos (PEDIG, GAS, PANDA, MASK, CITT-ART, etc.) ou marcos históricos que enriqueçam o capítulo. REGRA DE OURO: NUNCA invente datas, citações literais ou estatísticas.

### Estrutura Obrigatória de `{out_path}`:
**Parte Compartilhada (Seções 0 a 6 — ANTES dos blocos `### UNIT:`):**
- **Seção 0 — Espinha Dorsal, Cenário do Ato/Capítulo e Erratas**:
  - 0.1 Ancoragem explícita na `GLOBAL_SPINE` e no cenário concreto do Ato {act['act_roman']} e do Cap. {ch['ch_num']} (definindo quais cenas, ambientes clínicos/laboratoriais e exemplos concretos pertencem a este capítulo — PROIBIDO reciclar exemplos genéricos de outros capítulos!).
  - 0.2 Regras de fronteira territorial (`do_not_reexplain`) e remissões breves a outros capítulos.
  - 0.3 Erratas / checagens factuais (se houver imprecisão no texto-base do cache).
- **Seção 1 — Tese Implícita e Conflito Central** (2–3 parágrafos densos).
- **Seção 2 — Dupla Hélice Entrelaçada (`veritassium-telling`)**: Fita A (arcos humanos/históricos verificados com datas, cidades e dilemas) e Fita B (cadeias de primeiros princípios anatômicos/biomecânicos/ópticos/neurobiológicos + 5 ou mais analogias estruturantes ancoradas no cenário deste capítulo; Zero LaTeX/Mermaid).
- **Seção 3 — Lente Investigativa e Estrutural (`elementar-telling`)**: 3–5 eixos de incentivos clínicos, brechas diagnósticas, contrastes entre escolas (Escola Brasileira / Souza-Dias × norte-americana × europeia), conversões para escala humana e steelmans técnicos.
- **Seção 4 — Dossiê Histórico e NERs Verificados (Anti-Repetição)**: liste cada figura histórica, instituição, lugar e ensaio clínico verificado, **atribuindo explicitamente em qual `id` de unidade cada NER será aprofundado pela primeira e única vez**.
- **Seção 5 — Cold Open do Capítulo (`idx=0`)**: título `##` de abertura (3–6 palavras, sem número, sem ponto) + roteiro em 4–5 parágrafos recebendo o bastão de `{ch['prev_chapter']}` e abrindo no cenário do Ato {act['act_roman']} / Cap. {ch['ch_num']}.
- **Seção 6 — Coda Final do Capítulo (`idx={ch['unit_count'] - 1}`)**: síntese lúcida/agridoce reconectando ao Cold Open e abrindo a ponte narrativa para `{ch['next_chapter']}` (ZERO "Em conclusão" / ZERO CTA).

**Parte Individualizada (Seção 7 — OBRIGATÓRIO usar exatamente o cabeçalho `### UNIT: <id>` para o fatiador automático!):**
Para CADA uma das {ch['unit_count']} unidades na ordem exata, crie um bloco iniciado EXATAMENTE por:
`### UNIT: <id>` (ex.: `### UNIT: {ch['units'][0]['id']}`)
contendo:
- Cenário local desta unidade dentro do Cap. {ch['ch_num']} e exemplos concretos exclusivos (sem repetir de unidades irmãs).
- Título `##` principal (apenas se `is_new_h2=True`, 3–6 palavras, sem número, sem ponto, sem símbolos).
- Lista de títulos `###` de slide (3–6 palavras, sem número/ponto; 1 heading a cada ~350–500 palavras da versão final, ou seja, 5 a 9 títulos `###` por unidade).
- **Gancho de Entrada** (como receber o bastão da unidade anterior com continuidade oral mesmo sem os `#`).
- **Gancho de Saída (Costura Deslizante)** (tensão/pergunta concreta puxando a próxima unidade, coerente com o Gancho de Entrada seguinte).
- **Âncoras de Memória Acústica** (o que plantar aqui e o que colher de unidades/capítulos anteriores).
- **Lacunas Epistêmicas Prioritárias (`cresmo-gap-filler`)** e **NERs exclusivos desta unidade**.

Lembrete de vocabulário: termos médicos literais ("cirurgia", "cirúrgico", "operar o olho") são válidos quando literais; nunca use metáforas banidas (`forjar`, `moldar`, `abrigar`, `fardo`, `travar`, `tecer`, `orquestrar`, `tapeçaria`, `arquitetura` metafórico, `fatura` não-financeiro, `fissura` abstrato, `autópsia` metafórico, `catalisar`, `holístico`, `paradigma`, `sinergia`, `desvelar`, `intrínseco`, `robusto`, `crucial`, `mergulhar fundo`, `em última análise`, `vale ressaltar`, `no cenário atual`).

Salve com `write_file(Overwrite=True)` e chame `finish` com JSON `status`, `path`, `bytes`, `verified_facts_count`."""

    async with sem:
        for attempt in range(1, 3):
            try:
                log(f"[START] Blueprint Ch{ch['ch_num']} (Ato {act['act_roman']}, {ch['unit_count']} units, att {attempt})")
                res = await agent(
                    prompt,
                    schema=SCHEMA,
                    role=f"Blueprint Ch{ch['ch_num']}",
                    workspace="inherit",
                )
                sz = os.path.getsize(out_path) if os.path.exists(out_path) else 0
                if sz < 3000:
                    raise RuntimeError(f"Blueprint too small: {sz} bytes")
                subprocess.run(["python3", PREPARE_SCRIPT, "--slice-blueprint", ch["ch_num"]], check=False)
                log(f"[DONE] Blueprint Ch{ch['ch_num']}: {sz} bytes")
                return {"ch": ch["ch_num"], "status": "ok", "bytes": sz, "res": res}
            except BudgetExceeded:
                raise
            except Exception as e:
                log(f"[ERR] Blueprint Ch{ch['ch_num']} att {attempt}: {e}")
                if attempt == 2:
                    return {"ch": ch["ch_num"], "status": "failed", "error": str(e)}
    return {"ch": ch["ch_num"], "status": "failed", "error": "unreachable"}


selected = select_chapters(CH_SPEC, MANIFEST["chapters"])
phase(f"Phase 1: Chapter Blueprints ({len(selected)}/{len(MANIFEST['chapters'])} chapters)")
sem = asyncio.Semaphore(CONCURRENCY)
results = await parallel(selected, lambda ch: run_blueprint(ch, sem))
print(json.dumps(results, ensure_ascii=False, indent=2))
