#!/usr/bin/env python3
"""Standalone CLI extractor for the Software, Platform & AI Architecture Encyclopedic Handbook (PT-BR).

Features:
- Loads all 18 mind maps (`mind_maps/mm_01.json` .. `mm_18.json`) dynamically for notebook `c8112dba-46eb-490f-92ca-98c4b40681c2`.
- Injects dynamic per-chapter editorial instructions:
  1. Progressive Longitudinal Case Study (`case_stage`): each chapter advances a distinct architectural phase of
     an Intelligent Ophthalmic Health Platform (*OphthaPlatform*), avoiding opening-scene fatigue.
  2. Strict Anti-Redundancy & Cross-Reference Discipline (`chapter_scope` + `do_not_reexplain`): prevents
     re-explaining pillars owned by other chapters, enforcing explicit cross-references ("conforme Capítulo XX").
  3. Three-layer didactic progression (Concrete/Specific -> Formal/Universal -> Production Technical Depth)
     with strict anti-generic technical rigor.
- Supports `--chapters` (e.g. `11-18`, `18`, `1,2,18`), `--workers`, `--force`, `--dry-run`.
- Seeds `.cache/*.json` from existing `.md` files, monitors `nlm usage --json` rolling quota, strips LaTeX
  and numeric citations, and assembles individual chapter files plus a concatenated `00_INDEX.md`.

Usage:
    python3 extract_software_platform_ai_handbook.py --dry-run
    python3 extract_software_platform_ai_handbook.py --chapters 11-18 --workers 3
    python3 extract_software_platform_ai_handbook.py --force --workers 3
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

NB_ID = "c8112dba-46eb-490f-92ca-98c4b40681c2"
OUT_DIR = Path("/home/stangler/gamer_d/Fausto Stangler/Documentos/Python/PES/playground/software_platform_ai_handbook")
MM_DIR = OUT_DIR / "mind_maps"
CACHE_DIR = OUT_DIR / ".cache"
NLM_BIN = shutil.which("nlm") or os.path.expanduser("~/.local/bin/nlm")

QUOTA_LOCK = threading.Lock()
LAST_USAGE_CHECK = 0.0

PROMPT_TEMPLATE = """Contexto: Capítulo "{chapter_num}. {chapter_title}" → Tópico "{prefix} {topic}".
Subtópicos obrigatórios a cobrir: {leaves}.

Com base ESTRITAMENTE nas fontes do caderno (priorizando as fontes do Capítulo {chapter_num}), redija uma seção enciclopédica de tratado técnico de referência em Engenharia de Software, Plataforma e Arquitetura de IA em Português do Brasil, mantendo termos técnicos consagrados em inglês/indústria quando usuais (ex.: syscalls, DDD, Hexagonal, Outbox, Saga, CWV, Edge TPU, WAL, MVCC, Sharding, Mutmut, Zero-Trust, GitOps, OTel, LoRA, vLLM, GraphRAG, MCP, FinOps, RDF/OWL/SHACL), cobrindo TODOS os subtópicos acima em profundidade máxima.

ESCOPO DO CAPÍTULO E DISCIPLINA ANTI-REDUNDÂNCIA (CRÍTICO):
- Escopo exclusivo deste capítulo: {chapter_scope}
- PROIBIDO reexplicar do zero conceitos pertencentes a outros capítulos ({do_not_reexplain}). Quando precisar mencioná-los, use uma referência cruzada explícita e breve em prosa (ex.: "conforme detalhado no Capítulo 06", "como estabelecido no Capítulo 14", "segundo a modelagem do Capítulo 18") e volte imediatamente ao mecanismo próprio deste tópico.
- PROIBIDO repetir definições básicas de pilares já tratados em capítulos anteriores ou em tópicos irmãos deste mesmo capítulo.

ESTUDO DE CASO LONGITUDINAL PROGRESSIVO (ZERO FADIGA DE ABERTURA):
- Fio condutor da obra: a evolução completa de uma Plataforma de Saúde / Hospital Oftalmológico Inteligente (*OphthaPlatform*).
- Estágio específico deste Capítulo {chapter_num}: {case_stage}
- Para o tópico "{prefix} {topic}", escolha UM componente, incidente operacional ou decisão arquitetural ESPECÍFICA deste estágio — NUNCA reinicie uma cena genérica de ambulatório ou repita a mesma abertura usada em outros tópicos.
- Estruture cada subtópico em três camadas progressivas tecidas em prosa:
  1. **Camada Básica (Concreto/Específico):** abra diretamente com o gargalo ou decisão técnica específica deste componente no estágio do Capítulo {chapter_num}, mostrando por que o conceito é indispensável antes de introduzir abstrações.
  2. **Camada Formal (Abstrato/Universal):** generalize para os princípios formais, invariantes, protocolos, complexidade algorítmica, modelos de consistência ou padrões arquiteturais universais presentes nas fontes.
  3. **Camada Técnica Máxima (Concreto de Produção):** desça ao detalhe operacional máximo (parâmetros de kernel/protocolo, contratos, queries, configurações, topologias, métricas, modos de falha, trade-offs quantitativos e pitfalls de produção).

REGRAS DE RIGOR TÉCNICO (ANTI-GENÉRICO):
- PROIBIDO fazer afirmações vagas ou genéricas (como "melhora a escalabilidade", "aumenta a segurança" ou "otimiza a performance" sem especificar o mecanismo exato). Toda afirmação deve ser ancorada em mecanismos precisos, limites de hardware/rede, algoritmos, especificações ou trade-offs concretos extraídos das fontes.
- Contraste explicitamente escolas, ferramentas ou trade-offs concorrentes presentes nas fontes em prosa.

REGRAS DE ESTILO E ESTRUTURA:
- Organize a resposta em seções hierarquizadas e numeradas, começando IMEDIATAMENTE por `### {prefix}.1 <Subtópico>`, seguido de `### {prefix}.2`, `### {prefix}.3`, etc. (use `#### {prefix}.1.1` apenas se um subtópico exigir subdivisão interna).
- Escreva o corpo de cada seção em prosa contínua, fluida e explicativa — parágrafos completos e bem encadeados que articulem causa e efeito, invariantes e trade-offs de engenharia de forma natural.
- PROIBIDO usar listas com marcadores (bullet points), listas numeradas soltas, fichas técnicas, tabelas Markdown ou frases taquigráficas/fragmentadas (trechos curtos inline em crases podem ilustrar comandos, flags, endpoints, queries ou tipos dentro da prosa).
- PROIBIDO escrever parágrafo introdutório antes do primeiro cabeçalho, conclusão/resumo final, despedida, sugestões de aprofundamento ou qualquer pergunta.
- PROIBIDO usar LaTeX (nunca use barras invertidas com parênteses/colchetes, cifrões, frac ou comandos LaTeX). Use Unicode e prosa simples (ex.: ≤, ≥, ≠, →, O(n log n)).
- PROIBIDO incluir referências numéricas de citação como [1] ou [2, 3]. Cite autores, RFCs, especificações ou ferramentas organicamente na frase quando relevante."""

CHAPTER_CONFIGS: list[dict[str, str]] = [
    {
        "num": "01",
        "title": "Computing Fundamentals, OS & Networking",
        "filename": "01_computing_fundamentals_os_networking.md",
        "mm_file": "mm_01.json",
        "case_stage": "Infraestrutura base de servidores Linux da OphthaPlatform: gerenciamento de processos, memória virtual, I/O de disco para imagens médicas pesadas, pilha TCP/IP, DNS/TLS e proxy reverso da rede clínica.",
        "chapter_scope": "Kernel Linux, processos/threads, escalonamento, memória, sistemas de arquivos, sockets, TCP/UDP/HTTP/TLS, DNS e fundamentos de servidores.",
        "do_not_reexplain": "arquitetura DDD/Hexagonal (Cap. 02), Kubernetes/CI-CD (Cap. 09), observabilidade distribuída (Cap. 10), bancos/queues (Cap. 06), IA/ML (Caps. 11–18)",
    },
    {
        "num": "02",
        "title": "Software Architecture & Backend Development",
        "filename": "02_software_architecture_backend_development.md",
        "mm_file": "mm_02.json",
        "case_stage": "Construção do monólito modular da OphthaPlatform em Python/FastAPI: Bounded Contexts (Atendimento, Cirurgia, Faturamento), Clean/Hexagonal Architecture, Ports & Adapters, contratos de API e design orientado a domínio.",
        "chapter_scope": "DDD, Clean/Hexagonal Architecture, Modular Monolith, design de APIs REST/gRPC/GraphQL, padrões de projeto backend, tipagem estrita e versionamento de contratos.",
        "do_not_reexplain": "fundamentos de SO/rede (Cap. 01), mensageria distribuída/sagas (Cap. 03), detalhes internos de Postgres/Redis (Cap. 06), segurança de containers (Cap. 08)",
    },
    {
        "num": "03",
        "title": "Distributed Systems, Automation & Integration",
        "filename": "03_distributed_systems_automation_integration.md",
        "mm_file": "mm_03.json",
        "case_stage": "Integração assíncrona entre unidades da OphthaPlatform (prontuário, centro cirúrgico, farmácia e convênios TISS): consistência eventual, Transactional Outbox, Sagas, idempotência, circuit breakers e automação de workflows.",
        "chapter_scope": "Teorema CAP/PACELC, consenso, replicação, consistência eventual, Outbox, Saga, idempotência, backpressure, resiliência e integração entre serviços distribuídos.",
        "do_not_reexplain": "TCP/IP básico (Cap. 01), arquitetura interna de serviços (Cap. 02), engine interno de bancos (Cap. 06), observabilidade (Cap. 10)",
    },
    {
        "num": "04",
        "title": "Frontend & User Experience",
        "filename": "04_frontend_user_experience.md",
        "mm_file": "mm_04.json",
        "case_stage": "Interface clínica web da OphthaPlatform em React/TypeScript: prontuário de baixa latência, visualização de séries temporais de exames e imagens, gestão de estado cliente/servidor, Core Web Vitals e acessibilidade.",
        "chapter_scope": "Arquitetura SPA/SSR, React, TypeScript estrito, estado local vs. server state, renderização, Core Web Vitals (LCP/INP/CLS), acessibilidade (a11y) e UX clínica.",
        "do_not_reexplain": "protocolos HTTP/TLS de baixo nível (Cap. 01), backend/DDD (Cap. 02), testes de mutação backend (Cap. 07), segurança de infraestrutura (Cap. 08)",
    },
    {
        "num": "05",
        "title": "Edge & Hardware",
        "filename": "05_edge_hardware.md",
        "mm_file": "mm_05.json",
        "case_stage": "Dispositivos de borda conectados aos equipamentos diagnósticos (OCT, retinógrafo, campímetro) nas salas de exame: pré-processamento local em hardware embarcado/Edge AI, operação offline-first, segurança de firmware e telemetria de borda.",
        "chapter_scope": "Sistemas embarcados, arquitetura de hardware/aceleradores edge, inferência na borda, restrições de energia/latência, protocolos IoT e segurança de hardware/firmware.",
        "do_not_reexplain": "clusters GPU em nuvem (Cap. 16), arquiteturas de Deep Learning em si (Cap. 12), Kubernetes cloud (Cap. 09)",
    },
    {
        "num": "06",
        "title": "Databases, Queues & Data Engineering",
        "filename": "06_databases_queues_data_engineering.md",
        "mm_file": "mm_06.json",
        "case_stage": "Camada de persistência e dados analíticos da OphthaPlatform: PostgreSQL (ACID, MVCC, pgvector), Redis/ARQ para filas de processamento de exames, pipelines Polars/Parquet/Arrow e arquitetura Lakehouse.",
        "chapter_scope": "Storage engines, índices B-Tree/LSM/HNSW, MVCC/isolamento, particionamento/sharding, caches distribuídos, brokers/filas, formatos colunares (Parquet/Arrow) e engenharia de dados.",
        "do_not_reexplain": "modelagem DDD (Cap. 02), padrões distribuídos abstratos (Cap. 03), ontologias RDF/OWL/SHACL (Cap. 18)",
    },
    {
        "num": "07",
        "title": "Testing & Quality",
        "filename": "07_testing_quality.md",
        "mm_file": "mm_07.json",
        "case_stage": "Malha de qualidade automatizada da OphthaPlatform para código clínico crítico: TDD, testes unitários herméticos, testes de contrato (Pact), property-based/fuzzing (Schemathesis), mutation testing (Mutmut) e análise estática estrita.",
        "chapter_scope": "Pirâmide de testes, TDD, mocks/fakes herméticos, contract testing, property-based testing, mutation testing, linting/type-checking estrito e gates de qualidade.",
        "do_not_reexplain": "arquitetura Hexagonal em si (Cap. 02), pipelines CI/CD de deploy (Cap. 09), avaliação de LLMs/evals (Cap. 14)",
    },
    {
        "num": "08",
        "title": "Application, Container & Infra Security",
        "filename": "08_application_container_infra_security.md",
        "mm_file": "mm_08.json",
        "case_stage": "Blindagem de dados sensíveis de saúde (LGPD/HIPAA) na OphthaPlatform: modelagem de ameaças, OAuth2/OIDC/RBAC, hardening de containers/supply chain, gestão de segredos, criptografia em trânsito/repouso e DevSecOps.",
        "chapter_scope": "Threat modeling, OWASP, autenticação/autorização, segurança de imagens/containers, SBOM/supply chain, segredos, Zero-Trust, LGPD/PII redaction e DevSecOps.",
        "do_not_reexplain": "segurança física de firmware/hardware (Cap. 05), orquestração K8s geral (Cap. 09), guardrails semânticos de agentes (Caps. 15 e 18)",
    },
    {
        "num": "09",
        "title": "DevOps, Containers, Cloud & SRE",
        "filename": "09_devops_containers_cloud_sre.md",
        "mm_file": "mm_09.json",
        "case_stage": "Operação contínua multi-ambiente da OphthaPlatform: Docker multi-stage, Kubernetes, Terraform/IaC, GitOps, deploys Canary/Blue-Green, SLOs/Error Budgets, caos controlado e post-mortems sem culpa.",
        "chapter_scope": "Containers/OCI, Kubernetes, IaC, pipelines CI/CD, GitOps, estratégias de rollout, SRE (SLI/SLO/SLA, error budgets), métricas DORA e gestão de incidentes.",
        "do_not_reexplain": "segurança de supply chain (Cap. 08), telemetria detalhada (Cap. 10), FinOps/estratégia executiva (Cap. 17)",
    },
    {
        "num": "10",
        "title": "Observability & Operations",
        "filename": "10_observability_operations.md",
        "mm_file": "mm_10.json",
        "case_stage": "Visibilidade ponta a ponta da OphthaPlatform em produção: Golden Signals no Prometheus, traces distribuídos via OpenTelemetry, logs JSON estruturados (structlog/Loki), crash tracking no Sentry com redação de PII e alertas acionáveis.",
        "chapter_scope": "Os três pilares (métricas, logs estruturados, traces), OpenTelemetry, Prometheus/Grafana/Loki, Sentry, Golden Signals, correlação de falhas e AIOps/operações.",
        "do_not_reexplain": "SLOs/governança SRE (Cap. 09), monitoramento de data drift e evals de ML/LLM (Cap. 14)",
    },
    {
        "num": "11",
        "title": "AI & Machine Learning Fundamentals",
        "filename": "11_ai_machine_learning_fundamentals.md",
        "mm_file": "mm_11.json",
        "case_stage": "Modelagem preditiva tabular na OphthaPlatform: estratificação de risco de progressão de glaucoma e previsão de absenteísmo cirúrgico usando regressão, árvores/gradient boosting, engenharia de features, validação cruzada e calibração probabilística.",
        "chapter_scope": "Fundamentos estatísticos de ML, aprendizado supervisionado/não supervisionado, viés-variância, regularização, árvores/ensembles, feature engineering, métricas de classificação/calibração e interpretabilidade.",
        "do_not_reexplain": "redes neurais profundas/Transformers (Cap. 12), feature stores/MLOps em produção (Cap. 14), infraestrutura de dados brutos (Cap. 06)",
    },
    {
        "num": "12",
        "title": "Deep Learning & Modern Architectures",
        "filename": "12_deep_learning_modern_architectures.md",
        "mm_file": "mm_12.json",
        "case_stage": "Visão computacional e modelos fundacionais na OphthaPlatform: CNNs e Vision Transformers (ViT) para triagem de retinopatia diabética e segmentação de camadas em OCT, arquiteturas Transformer, atenção, difusão e multimodalidade.",
        "chapter_scope": "Backpropagation, otimizadores, CNNs, RNNs, Transformers, mecanismos de atenção, ViT, modelos multimodais, difusão, pré-treinamento, fine-tuning (LoRA/QLoRA) e alinhamento.",
        "do_not_reexplain": "ML clássico tabular (Cap. 11), ferramentas de ecossistema/serving (Caps. 13 e 16), pipelines MLOps (Cap. 14)",
    },
    {
        "num": "13",
        "title": "Framework Ecosystem & Model Tools",
        "filename": "13_framework_ecosystem_model_tools.md",
        "mm_file": "mm_13.json",
        "case_stage": "Escolha e integração da stack de IA da OphthaPlatform: PyTorch/ONNX para modelos de imagem, Hugging Face, bibliotecas de embeddings/retrieval, motores de inferência e SDKs de orquestração de agentes.",
        "chapter_scope": "Ecossistema prático de frameworks (PyTorch, JAX, Hugging Face, ONNX, vLLM, SDKs de agentes), trade-offs de abstração, interoperabilidade de formatos de pesos e ferramentas de avaliação.",
        "do_not_reexplain": "matemática das arquiteturas neurais (Cap. 12), arquitetura sistêmica de agentes/RAG (Cap. 15), hardware GPU (Cap. 16)",
    },
    {
        "num": "14",
        "title": "MLOps & LLMOps",
        "filename": "14_mlops_llmops.md",
        "mm_file": "mm_14.json",
        "case_stage": "Ciclo de vida contínuo dos modelos clínicos e prompts da OphthaPlatform: versionamento de datasets (DVC) e modelos (MLflow), Feature Stores, detecção de data/concept drift, versionamento de prompts, tracing/evals no Langfuse e retreinamento automatizado.",
        "chapter_scope": "Ciclo de vida de ML/LLM, experiment tracking, model registry, feature stores, training-serving skew, drift (KS/PSI), LLMOps (prompt versioning, eval gates, Langfuse) e automação de retreinamento.",
        "do_not_reexplain": "CI/CD genérico de software/K8s (Cap. 09), observabilidade de infra geral (Cap. 10), arquitetura de agentes (Cap. 15)",
    },
    {
        "num": "15",
        "title": "AI & LLM System Architecture",
        "filename": "15_ai_llm_system_architecture.md",
        "mm_file": "mm_15.json",
        "case_stage": "Copilotos e agentes autônomos da OphthaPlatform: arquitetura de RAG híbrido (vetorial + lexical), tool calling, Model Context Protocol (MCP), memória de curto/longo prazo, loops multiagente, roteamento de modelos e guardrails determinísticos.",
        "chapter_scope": "Design de sistemas com LLMs, RAG avançado, chunking/reranking, function calling, MCP, padrões agênticos (ReAct, planner-executor, multi-agent), memória, guardrails e mitigação de alucinações.",
        "do_not_reexplain": "internos de Transformers (Cap. 12), LLMOps/evals (Cap. 14), formalismo de ontologias RDF/OWL/SHACL (Cap. 18)",
    },
    {
        "num": "16",
        "title": "Cloud & Hardware for AI",
        "filename": "16_cloud_hardware_for_ai.md",
        "mm_file": "mm_16.json",
        "case_stage": "Infraestrutura de treino e inferência em escala da OphthaPlatform: dimensionamento de GPUs/TPUs, paralelismo de dados/tensor/pipeline, KV-cache, quantização (FP8/INT4), continuous batching e serving elástico em nuvem.",
        "chapter_scope": "Arquitetura de GPUs/TPUs, memória HBM/interconnects, treinamento distribuído, otimização de inferência (KV-cache, PagedAttention, quantização, speculative decoding) e nuvem para IA.",
        "do_not_reexplain": "hardware embarcado/edge (Cap. 05), frameworks de alto nível (Cap. 13), gestão financeira FinOps (Cap. 17)",
    },
    {
        "num": "17",
        "title": "Strategy, FinOps & Governance",
        "filename": "17_strategy_finops_governance.md",
        "mm_file": "mm_17.json",
        "case_stage": "Sustentabilidade econômica e governança corporativa da OphthaPlatform: FinOps de nuvem e tokens de IA, unit economics por atendimento, conformidade regulatória (ANVISA/LGPD/AI Act), gestão de risco, build vs. buy e evolução organizacional.",
        "chapter_scope": "Estratégia tecnológica, FinOps (alocação de custos cloud/GPU/tokens, unit economics), governança de IA e dados, compliance regulatório, gestão de risco e arquitetura sociotécnica.",
        "do_not_reexplain": "implementação técnica de segurança/RBAC (Cap. 08), SRE operacional (Cap. 09), governança de esquemas ontológicos (Cap. 18)",
    },
    {
        "num": "18",
        "title": "Ontologies, Knowledge Graphs & Semantic Layer",
        "filename": "18_ontologies_knowledge_graphs_semantic_layer.md",
        "mm_file": "mm_18.json",
        "case_stage": "Camada semântica e governança do conhecimento clínico da OphthaPlatform: ontologias formais (BFO, SNOMED CT, LOINC, RxNorm, TUSS), RDF/RDFS/OWL 2/SHACL, OWA vs. CWA, Property Graphs vs. RDF, R2RML/RML, NVIDIA Auto Ontology, GraphRAG multi-hop e auditoria bitemporal.",
        "chapter_scope": "Engenharia de ontologias, Lógicas de Descrição (TBox/RBox/ABox, reasoners), Web Semântica (RDF/RDFS/OWL/SHACL/SPARQL), Property Graphs (Cypher), camadas semânticas corporativas, GraphRAG, resolução de entidades, virtualização e temporalidade/proveniência (PROV-O).",
        "do_not_reexplain": "RAG vetorial básico e tool-calling genérico (Cap. 15), internals de Postgres/SQL (Cap. 06), LGPD/RBAC genérico de infraestrutura (Cap. 08)",
    },
]


def _flatten_leaves(node: dict, prefix: str) -> str:
    """Serialize Level-2 and Level-3 descendants of a Level-1 mind map node into a compact directive."""
    children = node.get("children", [])
    if not children:
        return node["name"]
    parts: list[str] = []
    for idx, child in enumerate(children, start=1):
        sub_prefix = f"{prefix}.{idx}"
        grandchildren = [gc["name"] for gc in child.get("children", [])]
        if grandchildren:
            parts.append(f"{sub_prefix} {child['name']} ({'; '.join(grandchildren)})")
        else:
            parts.append(f"{sub_prefix} {child['name']}")
    return "; ".join(parts)


def load_chapters() -> list[dict]:
    """Load all 18 chapters combining editorial CHAPTER_CONFIGS with mind_maps/mm_XX.json."""
    chapters: list[dict] = []
    for cfg in CHAPTER_CONFIGS:
        mm_path = MM_DIR / cfg["mm_file"]
        assert mm_path.exists(), f"Missing mind map file: {mm_path}"
        tree = json.loads(mm_path.read_text(encoding="utf-8"))
        ch_int = int(cfg["num"])
        nodes: list[tuple[str, str, str]] = []
        for idx, l1 in enumerate(tree.get("children", []), start=1):
            prefix = f"{ch_int}.{idx}"
            topic = l1["name"].strip()
            leaves = _flatten_leaves(l1, prefix)
            nodes.append((prefix, topic, leaves))
        chapters.append({**cfg, "nodes": nodes})
    return chapters


def parse_chapter_selection(spec: str | None) -> set[str] | None:
    """Parse chapter filter like '11-18' or '1,2,18' into a set of 2-digit chapter numbers."""
    if not spec or spec.strip().lower() == "all":
        return None
    selected: set[str] = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            for n in range(int(start_s), int(end_s) + 1):
                selected.add(f"{n:02d}")
        elif part:
            selected.add(f"{int(part):02d}")
    return selected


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
            rolling = data.get("rolling", {})
            rem = float(rolling.get("remaining_pct", 100.0))
        except Exception:
            return

        if rem <= 0.5:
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
        (r"\lambda", "λ"),
        (r"\alpha", "α"),
        (r"\beta", "β"),
        (r"\forall", "∀"),
        (r"\exists", "∃"),
        (r"\equiv", "≡"),
        (r"\sqsubseteq", "⊑"),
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


def seed_cache_from_existing_md(chapters: list[dict]) -> int:
    """Populate `.cache/*.json` from already-written `## X.Y` sections on disk."""
    seeded = 0
    for ch in chapters:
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
        leaves=leaves[:750] if len(leaves) > 750 else leaves,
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
    parser = argparse.ArgumentParser(description="Extract Software, Platform & AI Architecture Handbook via nlm CLI.")
    parser.add_argument("--workers", type=int, default=3, help="Concurrent nlm queries (default: 3)")
    parser.add_argument("--chapters", type=str, default="all", help="Chapters to extract, e.g. '11-18' or '18' (default: all)")
    parser.add_argument("--force", action="store_true", help="Ignore cache and re-extract selected chapters")
    parser.add_argument("--dry-run", action="store_true", help="Validate mind maps and print chapter/node plan without querying")
    args = parser.parse_args()

    all_chapters = load_chapters()
    selected_nums = parse_chapter_selection(args.chapters)
    chapters = [ch for ch in all_chapters if selected_nums is None or ch["num"] in selected_nums]

    total_nodes = sum(len(ch["nodes"]) for ch in chapters)
    print(f"[INIT] Notebook={NB_ID} | Chapters={len(chapters)}/{len(all_chapters)} | Total nodes={total_nodes} | Workers={args.workers}", flush=True)

    if args.dry_run:
        for ch in chapters:
            print(f"\nCap. {ch['num']} — {ch['title']} ({len(ch['nodes'])} nós) -> {ch['filename']}")
            print(f"  Stage: {ch['case_stage'][:110]}...")
            for prefix, topic, _ in ch["nodes"]:
                print(f"    - {prefix} {topic}")
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if not args.force:
        seeded = seed_cache_from_existing_md(all_chapters)
        if seeded:
            print(f"[INIT] Seeded {seeded} already-extracted sections from existing .md files.", flush=True)

    total_ok = 0
    total_err = 0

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

        md_lines = [f"# {ch_num} {ch_title}\n"]
        for prefix, topic, _ in nodes:
            md_lines.append(f"\n## {prefix} {topic}\n\n{results_map[prefix]}\n")

        full_md = "\n".join(md_lines).strip() + "\n"
        out_path = OUT_DIR / ch["filename"]
        out_path.write_text(full_md, encoding="utf-8")

        words = len(full_md.split())
        kb = len(full_md.encode("utf-8")) / 1024
        print(f"  [SAVED] {out_path.name} ({words:,} words, {kb:.0f} KB)", flush=True)

    # Assemble 00_INDEX.md with table + all existing chapter files concatenated
    index_lines = [
        "# Software, Platform & AI Architecture Full Dev — Tratado Enciclopédico (Handbook)\n",
        "Extraído em Português do Brasil (18 capítulos, prosa contínua, sem LaTeX, sem citações numéricas, com estudo de caso longitudinal progressivo *OphthaPlatform* e disciplina de referências cruzadas) a partir das 70 fontes do notebook **Software, Platform & AI Architecture Full Dev**.\n",
        "| Cap. | Arquivo | Nós (Nível 1) | Palavras | Tamanho |",
        "| :-: | :--- | :-: | :-: | :-: |",
    ]
    chapter_contents: list[str] = []
    total_words = 0
    latex_hits = 0
    cite_hits = 0

    for ch in all_chapters:
        ch_path = OUT_DIR / ch["filename"]
        if not ch_path.exists():
            continue
        txt = ch_path.read_text(encoding="utf-8").strip()
        words = len(txt.split())
        kb = len(txt.encode("utf-8")) / 1024
        total_words += words
        latex_hits += len(re.findall(r"(\\\(|\\\[|\$\$)", txt))
        cite_hits += len(re.findall(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", txt))
        index_lines.append(
            f"| **{ch['num']}** | [{ch['num']} — {ch['title']}](./{ch['filename']}) | {len(ch['nodes'])} | {words:,} | {kb:.0f} KB |"
        )
        chapter_contents.append(txt)

    index_path = OUT_DIR / "00_INDEX.md"
    combined_md = "\n".join(index_lines) + "\n\n---\n\n" + "\n\n---\n\n".join(chapter_contents) + "\n"
    index_path.write_text(combined_md, encoding="utf-8")

    print(
        f"\nALL DONE! ok={total_ok}/{total_nodes} | err={total_err} | total_words={total_words:,} | "
        f"latex_hits={latex_hits} | citation_hits={cite_hits} | index={index_path}",
        flush=True,
    )


if __name__ == "__main__":
    main()
