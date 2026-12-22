# Stangler Doctor Reference Corpus — 18-Domain Index

Unified 18-chapter technical reference corpus (`corpus/docs/`, 138 Markdown files, ~178 MB) mirrored with NotebookLM `Software, Platform & AI Architecture Full Dev` and indexed in `corpus/references.db` (SQLite FTS5 BM25 + `sqlite-vec` 768-dim Cosine + RRF `k=60`).

> **Query Command (Token-Economic Default):**
> ```bash
> uv run python .agents/skills/stangler-doctor/corpus/search_refs.py "<query>" [--chapter XX] [--top 5] [--mode hybrid|fts|vec]
> ```

## 18 Chapters

| Ch | Domain | Docs (Base + Extra) | Core Scope |
| :---: | :--- | :---: | :--- |
| `01` | **Computing Fundamentals, OS & Networking** | 10 + 3 | Linux kernel, HugeTLB, eBPF, TCP/IP, RDMA, OS internals, CPU/memory architecture |
| `02` | **Software Architecture & Backend Development** | 8 + 5 | DDD, Hexagonal/Clean Architecture, Modular Monolith, Evolutionary Architecture, FastAPI, Python backend, Doctor Stangler Method, SOTA-KISS stack |
| `03` | **Distributed Systems, Automation & Integration** | 4 + 4 | Consensus, Saga, Transactional Outbox, event-driven integration, workflow automation |
| `04` | **Frontend & User Experience** | 2 + 4 | React, rendering pipelines, state management, Core Web Vitals, UX architecture |
| `05` | **Edge & Hardware** | 2 + 4 | Edge computing, IoT, embedded systems, hardware interfaces |
| `06` | **Databases, Queues & Data Engineering** | 6 + 3 | PostgreSQL, WAL, MVCC, indexing, Redis, Kafka/queues, DuckDB/Polars, Lakehouse/ETL |
| `07` | **Testing & Quality** | 2 + 3 | TDD, mutation testing (Mutmut), contract testing (Pact), property-based & fuzz testing |
| `08` | **Application, Container & Infra Security** | 5 + 0 | AppSec, STRIDE, Threat Modeling as Code, container/K8s hardening, zero trust, LGPD |
| `09` | **DevOps, Containers, Cloud & SRE** | 6 + 0 | Docker, Kubernetes, CI/CD, GitOps, IaC, SLOs/SLIs, chaos engineering, resilience |
| `10` | **Observability & Operations** | 6 + 6 | OpenTelemetry, Prometheus, Grafana/Loki, structured logging, Golden Signals, profiling |
| `11` | **AI & Machine Learning Fundamentals** | 6 + 0 | Classical ML, feature engineering, statistics, evaluation, optimization fundamentals |
| `12` | **Deep Learning & Modern Architectures** | 5 + 3 | Transformers, attention, MoE, diffusion, quantization, modern neural architectures |
| `13` | **Framework Ecosystem & Model Tools** | 2 + 0 | PyTorch, Hugging Face, vLLM, TensorRT-LLM, inference engines, serving toolkits |
| `14` | **MLOps & LLMOps** | 2 + 3 | Model registries, pipelines, Langfuse, LLM evals, drift monitoring, prompt versioning |
| `15` | **AI & LLM System Architecture** | 2 + 0 | RAG, agentic systems, tool calling, memory architectures, guardrails, context engineering |
| `16` | **Cloud & Hardware for AI** | 5 + 0 | GPUs, TPUs, CUDA, distributed training/inference clusters, AI cloud economics |
| `17` | **Strategy, FinOps & Governance** | 10 + 0 | Product engineering, DORA/SPACE, Wardley Mapping, FinOps, Knowledge Management, ADRs, GRC |
| `18` | **Ontologies, Knowledge Graphs & Semantic Layer** | 13 + 4 | BFO, PROV-O, OWL/RDF, SPARQL, Knowledge Graphs, clinical/domain ontologies, semantic layers |

## Authorial Root Documents

- `corpus/technology_stack_reference.md` — Canonical SOTA-KISS technology stack selection matrix
