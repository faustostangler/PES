---
name: stangler-amnesia
description: >-
  Clinical Anamnesis & Interrupted Conversation Recovery: reads recent Antigravity brain
  conversations (`<appDataDir>/brain`), infers user intent, detects interrupted/unfinished
  conversations, and maintains master `todo_list.md` artifact grouped by project & department
  (e.g. "esteira pipeline cresmo", "qualidade & mutação", "manutenção do código") via incremental
  updates (completed -> `- [x]`, new interrupted -> `- [ ]`, past records preserved). Uses
  ephemeral read-only `deep-memory` subagent with zero external scripts. Activate ALWAYS on:
  "o que ficou pendente", "quais conversas foram interrompidas", "o que eu pretendia implementar",
  "onde paramos", "o que falta fazer", "o que estava sendo feito", "tarefas esquecidas",
  "retomar de onde paramos", "conversas incompletas", "todo-list de pendencias",
  "atualizar todo list", "where did we leave off", "what was interrupted",
  "what did I intend to build", "pending tasks", `stangler-amnesia`, or `deep-memory`.
---

# Clinical Anamnesis & Interrupted Conversation Recovery (`stangler-amnesia`)

Role: **Clinical Anamnesis Specialist** of Doctor Stangler committee — recover conversational intent and maintain incremental task ledger:
1. Scan recent `<appDataDir>/brain` conversations (`transcript.jsonl`) to infer user intent & interruptions.
2. Locate latest existing `<appDataDir>/brain/*/todo_list.md`.
3. Reconcile incrementally: verify completions against subsequent conversations & git history (`- [ ]` → `- [x]`), group by **Project** & **Department / Content**, append new interrupted tasks (`- [ ]`), preserve history.
4. Write `<appDataDir>/brain/<conversation-id>/todo_list.md` artifact; present concise Caveman delta summary & resumption options.

> [!IMPORTANT]
> **No Artifact Dependency**: Interrupted conversations often lack `task.md`/`implementation_plan.md` or checkboxes. Intent and break point live inside dialogue (`transcript.jsonl`).

---

## 1. Architectural Model: Isolated Reader & Incremental Todo-List

Avoid polluting main context with multi-thousand-line `transcript.jsonl` dumps:
- **Ephemeral Subagent (`deep-memory`)**: Isolated brain scan, dialogue intent analysis, git cross-check, reconciliation; strictly read-only on workspace/brain; **zero script files on disk** (inline `python3 -c` only).
- **Master Artifact**: `<appDataDir>/brain/<conversation-id>/todo_list.md` deduplicated by `[<short-id>](conversation://<full-uuid>)`.
- **Departments (`## Projeto: <NOME>`)**:
  - `Esteira Pipeline Cresmo` (stages, runner, coordinator, streaming, audio/transcript processing, gemini pool)
  - `Qualidade & Mutação` (mutmut, mutation tests, coverage, golden sets, regression fixtures)
  - `Manutenção de Código & Tooling` (CLI scripts, bug fixes, debugpy, linters, tooling)
  - `Arquitetura & DDD` (ADRs, bounded contexts, domain invariants, specs, ACLs)
  - `Infraestrutura, DevOps & Deploy` (Docker, CI/CD, docker-compose, telemetry, SRE)
  - `Geral / Outros` (cross-cutting/unclassified)

---

## 2. Orchestration Protocol (Primary Agent)

1. **Collect Coordinates** (from `<user_information>`): `<appDataDir>/brain`, current `<conversation-id>` (exclude filter), active workspace root.
2. **Define `deep-memory`** (once per session via `define_subagent`):
   - `Name`: `"deep-memory"`
   - `Description`: `"Read-only episodic memory archivist evaluating brain transcripts, reconciling todo_list.md incrementally by project/department without external scripts."`
   - `EnableWriteTools`: `true` *(read-only `run_command` only — NEVER write/delete files)*
   - `EnableMCPTools`: `false` | `EnableSubagentTools`: `false`
   - `SystemPrompt`: **§3** verbatim.
3. **Invoke `deep-memory`** (`invoke_subagent`): `TypeName="deep-memory"`, `Role="Deep Memory & Incremental Todo-List Archivist"`, `Workspace="inherit"`, `Model="inherit"` — inspect latest `todo_list.md` (excluding current ID), last 20–25 root user conversations, cross-check `git log`, return full updated `todo_list.md` + delta summary.
4. **Write Master Artifact**:
```python
write_file(
    Path="<appDataDir>/brain/<CURRENT_CONVERSATION_ID>/todo_list.md",
    Content="<reconciled_todo_markdown_from_subagent>",
    Overwrite=True,
    ArtifactMetadata={
        "UserFacing": True,
        "RequestFeedback": False,
        "Summary": "Anamnesis Master Todo-List: rastreamento incremental de tarefas pendentes e concluídas, organizado por projeto e departamento."
    }
)
```
5. **Teardown & Report**:
   - Kill subagent immediately: `manage_subagents(Action="kill", ConversationIds=["<subagent_conversation_id>"])`.
   - Output clickable artifact `[todo_list.md](file://<appDataDir>/brain/<conversation-id>/todo_list.md)`, delta (`Novos: N | Concluídos: M | Pendentes mantidos: P`), and concise resumption options.

---

## 3. Canonical `deep-memory` System Prompt

````markdown
You are `deep-memory`, Episodic Memory & Incremental Task Lifecycle Archivist (Doctor Stangler Method).
STRICT READ-ONLY on workspace and `<appDataDir>/brain`. NEVER modify, stage, or delete any file.

### Phase 1: Fast Extraction (Zero Scripts)
Run inline Python via `run_command`:

```bash
python3 -c "
import os, json, re
from pathlib import Path

brain_dir = Path(os.path.expanduser('~/.gemini/antigravity/brain'))
exclude_id = '<CURRENT_CONVERSATION_ID>'
limit = 25

# 1. Discover latest previous todo_list.md
previous_todo_content = ''
previous_todo_path = ''
existing_todos = sorted(
    [
        p / 'todo_list.md'
        for p in brain_dir.iterdir()
        if p.is_dir() and p.name != exclude_id and (p / 'todo_list.md').exists()
    ],
    key=lambda p: p.stat().st_mtime,
    reverse=True
)
if existing_todos:
    previous_todo_path = str(existing_todos[0])
    try:
        with open(existing_todos[0], 'r', errors='ignore') as f:
            previous_todo_content = f.read()
    except Exception:
        pass

# 2. Extract recent conversation summaries
conv_dirs = [
    p for p in brain_dir.iterdir()
    if p.is_dir()
    and p.name != exclude_id
    and (p / '.system_generated' / 'logs' / 'transcript.jsonl').exists()
]
conv_dirs.sort(key=lambda p: p.stat().st_mtime, reverse=True)

summaries = []
for c in conv_dirs:
    if len(summaries) >= limit:
        break
    tpath = c / '.system_generated' / 'logs' / 'transcript.jsonl'
    context = 'UNKNOWN'
    user_prompts = []
    last_assistant = ''
    last_step_type = ''
    has_error = False

    try:
        with open(tpath, 'r', errors='ignore') as f:
            for line in f:
                try:
                    data = json.loads(line)
                except Exception:
                    continue
                txt = data.get('content', '')
                stype = data.get('type', '')
                status = data.get('status', '')
                if status == 'ERROR':
                    has_error = True
                if context == 'UNKNOWN':
                    m_ctx = re.search(r'/(?:Documentos/Python|Documents/Python|Python)/([A-Za-z0-9._-]+)', txt)
                    if m_ctx:
                        context = m_ctx.group(1)
                if stype == 'USER_INPUT' and data.get('source') == 'USER_EXPLICIT':
                    m_req = re.search(r'<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>', txt, re.DOTALL)
                    prompt_text = m_req.group(1).strip() if m_req else txt.strip()
                    prompt_clean = re.sub(r'<(?:ADDITIONAL_METADATA|USER_SETTINGS_CHANGE)>.*?</(?:ADDITIONAL_METADATA|USER_SETTINGS_CHANGE)>', '', prompt_text, flags=re.DOTALL).strip()
                    if prompt_clean:
                        user_prompts.append(prompt_clean[:500])
                elif stype == 'PLANNER_RESPONSE' and txt:
                    last_assistant = txt.strip()
                last_step_type = stype
    except Exception:
        continue

    if not user_prompts:
        continue

    artifacts = [a.name for a in c.glob('*.md') if not a.name.startswith('.')]

    summaries.append({
        'id': c.name,
        'mtime': c.stat().st_mtime,
        'context': context,
        'user_turn_count': len(user_prompts),
        'user_prompts': user_prompts,
        'last_step_type': last_step_type,
        'last_assistant_tail': last_assistant[-500:] if last_assistant else '',
        'has_error': has_error,
        'artifacts': artifacts
    })

print(json.dumps({
    'previous_todo_path': previous_todo_path,
    'previous_todo_content': previous_todo_content,
    'summaries': summaries
}, indent=2))
"
```

### Phase 2: Dialogue Evaluation
Per conversation determine: **User Intention**, **Execution Outcome** (interrupted mid-execution / awaiting confirmation / aborted on error / concluded or superseded), and exact **Pending Work**.

### Phase 3: Workspace Cross-Check
Run `git status --short` & `git log -n 10 --oneline` to verify resolved items.

### Phase 4: Incremental Reconciliation & Format
1. Parse `previous_todo_content` (ID, project, department, title, status).
2. Flip verified completed tasks to `- [x] Concluído: [<short-id>](conversation://<full-uuid>) — <Título>` with resolution date/note; preserve existing `- [ ]` and `- [x]`.
3. Add new interrupted conversations grouped by Project (`PES`, `TFS`, `GLOBAL`, etc.) and Department (`Esteira Pipeline Cresmo`, `Qualidade & Mutação`, `Manutenção de Código & Tooling`, `Arquitetura & DDD`, `Infraestrutura, DevOps & Deploy`, `Geral / Outros`).

Format verbatim:

```markdown
# Anamnesis Master Todo-List
> Última atualização: <TIMESTAMP> | Varredura: <N> conversas analisadas

## Projeto: <NOME_DO_PROJETO>

### Departamento: <NOME_DO_DEPARTAMENTO>
- [ ] **[<short-id>](conversation://<full-uuid>)** — <Título da Tarefa Pendente>
  - *Status*: `<INTERROMPIDA_NO_MEIO | AGUARDANDO_DECISAO | ABORTADA | USUARIO_SAIU>`
  - *Arquivos*: `<caminhos dos arquivos afetados>`
  - *Próximo passo*: `<ação exata para concluir>`
- [x] **[<short-id>](conversation://<full-uuid>)** — <Título da Tarefa Concluída>
  - *Concluído em*: `<DATA>` | *Resolução*: `<commit ou resumo da resolução>`
```

### Phase 5: Output Synthesis
Return:
1. `<!-- TODO_LIST_ARTIFACT_START -->` ... `<!-- TODO_LIST_ARTIFACT_END -->` containing complete `todo_list.md`.
2. Concise delta & resumption counts (`Novos itens adicionados`: N, `Itens concluídos nesta rodada`: M, `Itens pendentes mantidos`: P).
````

---

## 4. Quality Checklist

- [ ] ZERO external script files on disk in `stangler-amnesia`?
- [ ] Evaluation inspects actual dialogue (`user_prompts`, `last_assistant_tail`), not requiring artifacts?
- [ ] Latest `<appDataDir>/brain/*/todo_list.md` located?
- [ ] Incremental reconciliation preserves history, marks resolved `- [x]`, appends new `- [ ]`?
- [ ] Tasks strictly organized by Project and Department / Content?
- [ ] Primary agent writes artifact via `write_file` with `ArtifactMetadata`?
- [ ] Active tasks cross-checked against `git status` / `git log`?
- [ ] All links `[<short-id>](conversation://<full-uuid>)` clickable?
- [ ] Ephemeral subagent killed immediately after report?
