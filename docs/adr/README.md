# Architectural Decision Records (ADR) — Master Catalog

**Governing Architecture:** Doctor Stangler Architecture Method (Clean/Hexagonal DDD Modular Monolith, 12-Factor App, SOTA-KISS)  
**Glossary Reference:** [`docs/GLOSSARY.md`](../GLOSSARY.md)  
**Foundational Canon Reference:** [`ADR-000: Patterns and Anti-Patterns Reference Catalog`](ADR-000-patterns-antipatterns.md)  
**Canon State:** All ADRs listed in this catalog are officially **ACCEPTED**, with earlier versions marked `DEPRECATED` or `SUPERSEDED` where architectural evolutions have taken precedence.  

---

## 1. Architectural Precedence Invariants

In this repository, architectural decisions evolve continuously through test-driven refactoring and domain refinement under two immutable principles:

> [!IMPORTANT]
> ### Invariant 1: ADR-000 Absolute Supreme Authority
> [`ADR-000: Patterns and Anti-Patterns Catalog`](ADR-000-patterns-antipatterns.md) is the **Foundational Supreme Canon**. It has **absolute overarching priority over all ADRs in the repository, regardless of publication date**. All architectural patterns defined in ADR-000 are authoritative; all items marked with an asterisk (`*`) are strictly prohibited anti-patterns that must never be introduced or tolerated.
>
> ### Invariant 2: Lex Posterior Derogat Priori (More Recent Overrides Older)
> For all subsequent decisions (ADR-001 through ADR-079), **more recent ADRs supersede and override older ADRs**. In the event of any semantic ambiguity, interface drift, or operational conflict:
> - If an older ADR says to do **A** and a more recent ADR says to do **B**, **B is authoritative** and **A is deprecated / superseded**.
> - All decisions previously designated as `PROPOSED` or `IN REVIEW` are officially **ACCEPTED** as ratified canon (with the sole exception of exploratory proposals explicitly marked `PROPOSED`, such as ADR-045).
> - Downstream implementations, specifications, and tests must strictly adhere to the higher-numbered ADR.

---

## 2. Master ADR Inventory

| ID | Date | Title | Bounded Context / Domain | Status | Lineage & Precedence Notes |
| :--- | :--- | :--- | :--- | :---: | :--- |
| [**ADR-000**](ADR-000-patterns-antipatterns.md) | 2026-09-10 | Architectural Patterns and Anti-Patterns Reference Catalog | Architecture Canon | `ACCEPTED` | **Supreme Precedence**. Inviolable baseline catalog of patterns and banned anti-patterns (`*`). Overrides all ADRs regardless of date. |
| [**ADR-001**](ADR-001-cresmo-modular-monolith-strangling.md) | 2026-09-10 | Strangling Cresmo into Hexagonal Modular Monolith with Media Ingestion ACL and Vault Port | Cresmo Core | `ACCEPTED` | Foundational strangling architecture. Legacy `isb.ai` ACL decommissioned by ADR-004; `RawTranscript` superseded by `SourceTranscript` per ADR-010/031/038. |
| [**ADR-002**](ADR-002-cresmo-presentation-cli.md) | 2026-09-10 | Cresmo Production CLI Entrypoint and Presentation Layer Orchestration | Presentation / CLI | `DEPRECATED` | **SUPERSEDED by ADR-042**. Established Humble Object CLI entrypoint. Argparse deprecated in favor of Typer + Rich. |
| [**ADR-003**](ADR-003-pes-production-architecture.md) | 2026-09-11 | PES Production Architecture — Consolidated 13-Chapter Synthesis | Architecture Canon | `ACCEPTED` | Comprehensive 13-chapter baseline. Subsequent ADRs detail specific chapters. |
| [**ADR-004**](ADR-004-native-media-ingestion-decommissioning.md) | 2026-09-11 | Native Media Ingestion & Legacy ISB.AI Decommissioning | Ingestion ACL | `ACCEPTED` | Decommissioned external dependencies; introduced native audio ingestion (`yt-dlp` + `whisper`). |
| [**ADR-005**](ADR-005-multi-role-12factor-container-architecture.md) | 2026-09-12 | Multi-Role 12-Factor Container Architecture & Deployment Model | Platform / DevOps | `ACCEPTED` | Single Dockerfile multi-role dispatch (`api`, `worker`, `cli`) with PID 1 `tini`. |
| [**ADR-006**](ADR-006-resilient-workspace-root-discovery.md) | 2026-09-14 | Resilient Workspace Root Discovery via Anchor Markers | Shared Kernel / Infra | `ACCEPTED` | Deterministic root anchor markers (`pyproject.toml`, `.git`, `src/`). |
| [**ADR-007**](ADR-007-pipeline-template-method-dry.md) | 2026-09-14 | Template Method and DRY Unification in Cognitive Synthesis Pipeline | Application / Pipeline | `SUPERSEDED` | **SUPERSEDED by ADR-021** (and subsequently refined by ADR-028, ADR-030, ADR-031, ADR-035). |
| [**ADR-008**](ADR-008-isolation-of-test-doubles.md) | 2026-09-14 | Isolation of Test Doubles to `tests/doubles/` and Production Code Purity | Testing & Quality | `ACCEPTED` | Zero mock/fake leakage into `src/`. Production code purity invariant. |
| [**ADR-009**](ADR-009-streaming-batch-source-discovery-producer-consumer.md) | 2026-09-17 | Streaming Batch Source Discovery via Producer-Consumer Pattern | Ingestion / Feed Sync | `ACCEPTED` | Memory-efficient streaming iterator discovery over monolithic directory scans. **Section 2.5 Dual Interface superseded by ADR-010**. |
| [**ADR-010**](ADR-010-zero-legacy-shims-and-streaming-first-unification.md) | 2026-09-17 | Zero Legacy Shims and Streaming-First Unification Principle | Architecture Canon | `ACCEPTED` | **Overrides ADR-009 shims**. Mandates complete deletion of transitional adapters. |
| [**ADR-011**](ADR-011-zero-hardcoded-tunables-and-unified-inference-observability.md) | 2026-09-17 | Zero Hardcoded Tunables, Self-Healing Output Validation, and Unified Inference Observability | Cognitive / SRE | `ACCEPTED` | Establishes self-healing loops and parameterization via settings. |
| [**ADR-012**](ADR-012-multi-criteria-sync-filtering-and-alphabetical-feed-ordering.md) | 2026-09-17 | Multi-Criteria Synchronization Filtering and Alphabetical Feed Ordering | Ingestion / Feed Sync | `ACCEPTED` | Deterministic alphabetical channel queue ordering and multi-criteria filters. |
| [**ADR-013**](ADR-013-iterative-llm-as-a-judge-indexing-loops.md) | 2026-09-18 | Iterative LLM-as-a-Judge Indexing Loops for Principal Concepts and Proportionate Synthesis Paragraphs | Cognitive / Indexing | `ACCEPTED` | Two-pass distillation and iterative LLM-as-a-judge for catalog indexing. |
| [**ADR-014**](ADR-014-active-preflight-probes-and-fail-fast-observability.md) | 2026-09-19 | Active Preflight Probes and Fail-Fast Observability Architecture | Observability / SRE | `ACCEPTED` | Sub-10ms fail-fast preflight diagnostics before any I/O execution. |
| [**ADR-015**](ADR-015-artifact-segregation-and-exclusion-invariants.md) | 2026-09-20 | Invariant Exclusion of System Artifacts and Indices from Batch Processing Pipeline | Ingestion / Storage | `ACCEPTED` | Strict exclusion filters for metadata artifacts (`_index.json`, `_channel.md`). |
| [**ADR-016**](ADR-016-full-opentelemetry-conventions-session-replays-and-channel-governance.md) | 2026-09-21 | Full OpenTelemetry Semantic Conventions, Unified Session Replays, and Channel FinOps Governance | Observability / FinOps | `ACCEPTED` | Standardized trace spans, session replays, and channel-level FinOps attribution. **Partially superseded by ADR-027, ADR-033, ADR-035, ADR-037, ADR-063**. |
| [**ADR-017**](ADR-017-langfuse-v4-prompt-management-and-anonymizer-governance.md) | 2026-09-21 | Langfuse v4 Observations-First Telemetry, Resilient Prompt Management, and Anonymizer Governance | Cognitive / Security | `ACCEPTED` | Langfuse v4 prompt registry with local JSON fallback and PII anonymization. Refined by ADR-040. |
| [**ADR-018**](ADR-018-identity-and-access-management-bounded-context-and-sveltekit-bff.md) | 2026-09-21 | Identity and Access Management (IAM) Bounded Context and SvelteKit BFF Authentication Pattern | IAM / BFF Presentation | `ACCEPTED` | Independent IAM context and SvelteKit Backend-for-Frontend session pattern. |
| [**ADR-019**](ADR-019-sota-kiss-nomenclature-and-channel-name-value-object.md) | 2026-09-24 | SOTA-KISS Nomenclature Alignment, Port Role Suffixes, and ChannelName Domain Value Object | DDD Tático / Canon | `ACCEPTED` | Port/Adapter role suffixes and `ChannelName` domain Value Object. Refined by ADR-032, ADR-033, ADR-038, ADR-079. |
| [**ADR-020**](ADR-020-sota-kiss-engineering-canon-and-concurrency-topology.md) | 2026-09-24 | SOTA-KISS Architectural Canon — Concurrency Topology, Zero Primitive Obsession, Contract Integrity, and Boundary ACLs | Architecture Canon | `ACCEPTED` | Four SOTA-KISS pillars governing concurrency, contracts, VO typing, and ACLs. Extended by ADR-026, ADR-033, ADR-035. |
| [**ADR-021**](ADR-021-unified-pipeline-execution-template-method-and-telemetry.md) | 2026-09-25 | Unified Pipeline Execution — SOTA-KISS Template Method, Single Root Span Telemetry, and Symmetrical Dispatchers | Application / Pipeline | `ACCEPTED` | **Overrides ADR-007**. Hoists template method to root span execution. **Partially superseded by ADR-028, ADR-030, ADR-031, ADR-035, ADR-037**. |
| [**ADR-022**](ADR-022-universal-system-instruction-user-prompt-segregation.md) | 2026-09-25 | Universal System Instruction and User Prompt Segregation across Knowledge Synthesis Use Cases | Cognitive / Prompts | `ACCEPTED` | Universal segregation between immutable system rules and dynamic user input. |
| [**ADR-023**](ADR-023-prometheus-sre-golden-signals-and-dora-metrics-platform.md) | 2026-09-26 | Prometheus SRE Golden Signals and DORA Metrics Platform | Observability / SRE | `ACCEPTED` | Standardized Prometheus metrics port, Golden Signals, and DORA tracking. |
| [**ADR-024**](ADR-024-iterative-llm-as-a-judge-atomic-inventory-discovery.md) | 2026-09-27 | Iterative LLM-as-a-Judge and Deterministic Guardrails for Atomic Inventory Discovery | Cognitive / Guardrails | `ACCEPTED` | Two-Gate Defense (Deterministic Fail-Fast + LLM Judge) for atomic inventory. |
| [**ADR-025**](ADR-025-grafana-loki-structured-log-aggregation.md) | 2026-09-29 | Grafana Loki Structured Log Aggregation for Cresmo Pipeline | Observability / SRE | `ACCEPTED` | Completes the observability triad with JSON structured logs and trace correlation. |
| [**ADR-026**](ADR-026-clean-code-anti-patterns-and-code-smell-governance.md) | 2026-09-29 | SOTA-KISS Code Smell & Anti-Pattern Governance — Clean Code Hygiene, Zero Magic Numbers, and Cross-Platform Reliability | Architecture Canon | `ACCEPTED` | Codifies 20 hygiene standards: PEP 8 import topography, zero magic literals/status codes, anti-swallowing & chaining, OS-agnostic paths/telemetry, bounded modularity, zero production asserts, parameter bundling, dead code elimination, SSOT configs (Rule 9 default refined by ADR-063), stepdown narrative, lazy fallbacks, and zero cryptic abbreviations & truncations (Rule 20 canonical equivalences). |
| [**ADR-027**](ADR-027-unified-telemetry-vocabulary-and-langfuse-conventions.md) | 2026-09-30 | SOTA-KISS Unified Telemetry Vocabulary & Langfuse Semantic Conventions | Observability / Telemetry | `ACCEPTED` | Establishes single-video session replay (`{channel_id}:{content_id}`) and polymorphic `UserIdentity`. **Partially superseded by ADR-033, ADR-035, ADR-037, ADR-063**. |
| [**ADR-028**](ADR-028-decoupling-fluid-prose-and-socratic-gap-filling.md) | 2026-10-01 | Decoupling Fluid Prose Detranscription and Socratic Gap Filling for Pre-Indexing Linguistic Normalization | Cognitive / Synthesis | `ACCEPTED` | Decouples orality purge from epistemic expansion; establishes `FluidTranscript` domain aggregate prior to indexing. **Overrides ADR-021 execution sequence**. |
| [**ADR-029**](ADR-029-unified-quality-judge-port-and-evaluator-adapters.md) | 2026-10-01 | Unified LlmJudgePort, Decision-Model Evaluators, and Resilient Multi-Provider Adapters with Langfuse Telemetry | Cognitive / Evaluation | `ACCEPTED` | Unifies scattered judges under `LlmJudgePort`; introduces Gemini, Ollama, TypeSafe, and Langfuse decorator adapters. Refined by ADR-079. |
| [**ADR-030**](ADR-030-stage-quality-gate-and-evaluator-retry-fabric.md) | 2026-10-01 | Stage Quality Gate & Evaluator Closed-Loop Retry Fabric | Application / Quality | `ACCEPTED` | Eliminates evaluator orchestration duplication in coordinator; introduces `PipelineStageRunner.run_evaluated_stage` retry loop. |
| [**ADR-031**](ADR-031-standardized-stage-descriptor-and-closed-loop-refinement.md) | 2026-10-01 | Standardized StageConfig, SourceTranscript, CandidateText, and Closed-Loop Reflection Quality Fabric | Application / Pipeline | `ACCEPTED` | Universal `StageConfig` template, complete elimination of `RawTranscript` in favor of `SourceTranscript`, `CandidateText` VO, `CritiqueSynthesizerPort` reflection loop (final-pass targeted on multi-pass stages per ADR-046), and 4-step fail-fast quarantine. Refined by ADR-079. |
| [**ADR-032**](ADR-032-composite-channel-and-content-value-objects.md) | 2026-10-02 | Composite Channel and Content Value Objects and Context Simplification | DDD Tático / Value Objects | `ACCEPTED` | Merges fragmented channel and content attributes into composite `Channel` and `Content` VOs. **Refined by ADR-033, ADR-038**. |
| [**ADR-033**](ADR-033-composite-value-objects-identity-parity-and-tenant-simplification.md) | 2026-10-02 | Composite Value Objects with Identity VOs, Parity, and Tenant Simplification | DDD Tático / Anti-Patterns | `ACCEPTED` | Bans *Primitive Obsession Obsession & Class Explosion* and *Primitive Obsession Reversa*. Establishes Intentional Asymmetric Hybrid Composition, renames `PipelineSessionId.channel_id`, removes `video_id`, and decommissions `ChannelTenantId` with zero backward compatibility. |
| [**ADR-034**](ADR-034-algorithmic-and-cognitive-parity-standard.md) | 2026-10-03 | Algorithmic (ID-ID) and Cognitive (TXT-TXT) Parity Standard across Telemetry, Observability, and Pipeline Contexts | Observability / Telemetry | `ACCEPTED` | Establishes pairwise parity invariant between algorithmic IDs and human cognitive text across all telemetry, logging, and execution contexts. **Loose `langfuse.input.*` keys decommissioned by ADR-063**. |
| [**ADR-035**](ADR-035-atomic-work-item-traces-and-sota-kiss-batch-correlation.md) | 2026-10-03 | Atomic Work-Item Traces & SOTA-KISS Batch Correlation | Observability / Architecture Canon | `ACCEPTED` | Codifies 1 Trace = 1 Work Item invariant, designates the Mega-Trace Monolith as an anti-pattern, establishes the 4 fundamental pillars (SLO, FinOps, Evals, Quotas), and introduces SOTA-KISS `batch_id` (`YYYYMMDD_HHMMSS_[UUID6]`) metadata correlation. **Supersedes ADR-016/021 Mega-Trace**. |
| [**ADR-036**](ADR-036-clean-telemetry-namespacing-and-observation-binding.md) | 2026-10-07 | Clean Telemetry Namespacing & In-Context Observation ID Binding | Observability / Quality | `ACCEPTED` | Codifies stage-prefixed evaluation metrics (`{stage_name}.{criterion}`) and binds scores to active OpenTelemetry span IDs (`observation_id`). Bans `Flat Global Score Collision*` and `Unbound Trace-Level Scoring*`. |
| [**ADR-037**](ADR-037-lean-telemetry-topography-and-chronological-evaluation.md) | 2026-10-07 | Lean Telemetry Topography, Chronological Stage Evaluation Spans, and Zero-Duplication Governance | Observability / SRE | `ACCEPTED` | Codifies 4-tier lean telemetry topography and chronologically ordered judge evaluation spans; bans `Homonymous Trace Root Redundancy*`, `Payload Alias Duplication*`, `Blind Evaluation Black Hole*`, and `Unrecorded Stage I/O*`. **Refined by ADR-063 and ADR-065**. |
| [**ADR-038**](ADR-038-pure-value-object-triad-composition.md) | 2026-10-07 | Pure Value Object Triad Composition for Transcripts and Zero Property Sprawl | DDD Tático / Entidades | `ACCEPTED` | Refactors transcripts into a pure 3-VO triad composition (`Channel`, `MediaProvenance`, `Content`). Enforces structural ID-ID and TXT-TXT parity with zero property sprawl. Bans `Duplicate Temporal Aliasing*`. |
| [**ADR-039**](ADR-039-fluid-prose-canonical-judge-criteria-and-mechanical-gates.md) | 2026-10-11 | Fluid Prose Canonical Judge Criteria, Two-Layered Mechanical Gates, and Progressive LLM-as-a-Judge Calibration Lifecycle | Cognitive / Evaluation | `ACCEPTED` | Codifies Layer 1 mechanical validation, Layer 2 LLM-as-a-judge, and 5-stage progressive calibration harness. **Mechanical saturation split & Layer 1 syntax guard relocation (`prose_syntax_guard.py`) refined by ADR-066**. |
| [**ADR-040**](ADR-040-dynamic-cross-cutting-skill-block-composition.md) | 2026-10-13 | Dynamic Cross-Cutting Skill Block Composition in JsonPromptProvider and Cresmo Style Embedding | Cognitive / Prompts | `ACCEPTED` | Multi-skill dynamic block resolution (`skills: [...]`) in `JsonPromptProvider`, enforcing SSOT and dynamic skill injection over static JSON duplication. |
| [**ADR-041**](ADR-041-gemini-credential-pool-and-quota-failover.md) | 2026-10-13 | Gemini Credential Pool and Quota-Aware Failover Rotation | Infrastructure / Resilience | `ACCEPTED` | Strategy A1+B2 thread-safe credential pool (`GeminiCredentialPool`) with fast quota failover, client caching, and server `retryDelay` cooldown. |
| [**ADR-042**](ADR-042-typer-presentation-cli.md) | 2026-10-14 | Modern Typer Presentation CLI Driving Adapter | Presentation / CLI | `ACCEPTED` | **Supersedes ADR-002**. Eliminates legacy argparse in favor of Typer + Rich with fail-fast boundary validation. |
| [**ADR-043**](ADR-043-fluid-transcript-vault-persistence-and-checkpointing.md) | 2026-10-18 | Fluid Transcript Vault Persistence, Checkpointing, and Lineage Observability | Storage / Checkpointing | `ACCEPTED` | Extends VaultRepositoryPort and Obsidian Vault adapter to persist normalized fluid transcripts in data/fluid/ with atomic checkpointing. |
| [**ADR-044**](ADR-044-structlog-structured-logging-unification.md) | 2026-10-20 | Structlog Structured Logging Unification and Stdlib Logging Elimination | Observability / Infra | `ACCEPTED` | **Supersedes ADR-025 in part**. Eliminates stdlib logging in favor of native structlog with OTel trace correlation and Loki JSON output. |
| [**ADR-045**](ADR-045-cognitive-load-tiered-pipeline-and-evaluator-escalation.md) | 2026-10-21 | Cognitive-Load-Tiered Pipeline, Heterogeneous Generator Architecture, and Evaluator Escalation | Cognitive / Architecture | `PROPOSED` | Establishes heterogeneous generator allocation across pipeline stages and 3-tier quality gate escalation. |
| [**ADR-046**](ADR-046-unified-state-driven-gap-filler-prompt.md) | 2026-10-25 | Unified State-Driven Gap Filler Prompt | Cognitive / Prompts | `ACCEPTED` | Unifies multi-pass gap filling under a single state-driven prompt and SOTA-KISS single loop (`range(1, max_passes + 1)`) in `stage_execution.py`, chaining `<draft pass="N-1">` across passes and targeting retry `critique` strictly on the final pass. **Copy-back saturation exit & boolean policy superseded by `<NO_NEW_GAPS/>` sentinel, `SaturationVerdict`, and hybrid semantic saturation per ADR-066**. |
| [**ADR-047**](ADR-047-discovery-lake-io-optimization-and-lazy-scan.md) | 2026-10-25 | Discovery Lake I/O Optimization and On-Demand Lake Scanning | Ingestion / Performance | `ACCEPTED` | Replaces full directory scans during discovery with lazy scanning and in-memory path resolution. Refined by ADR-055. |
| [**ADR-048**](ADR-048-architectural-remediation-and-comprehensive-mutation-blindage.md) | 2026-10-31 | Architectural Remediation and Comprehensive Mutation Blindage | Testing & Quality | `ACCEPTED` | Re-establishes 100.0% mutation kill rate in core domain and repairs presentation entrypoint syntax blockers. |
| [**ADR-049**](ADR-049-application-layer-mutation-blindage-and-conveyor-integration-readiness.md) | 2026-10-31 | Application Layer Mutation Blindage (>=99.0%) and Conveyor Integration Readiness | Testing & Quality | `ACCEPTED` | Hardens Application layer mutation coverage to >= 99.0% with granular use case fixtures. |
| [**ADR-050**](ADR-050-prompt-registry-ssot-description-unification.md) | 2026-11-04 | Elimination of Prompt Task Duplication and SSOT Consolidation in PROMPT_REGISTRY | Cognitive / Prompts | `DEPRECATED` | **SUPERSEDED by ADR-052**. Established PROMPT_REGISTRY in registry.py before catalog migration. |
| [**ADR-051**](ADR-051-elimination-of-hardcoded-prompt-strings-and-resource-literals.md) | 2026-11-05 | Elimination of Hardcoded Prompt Strings, Magic Resource Literals, and Settings Injection Alignment | Infrastructure / Config | `ACCEPTED` | Purges inline fallback prompts in builders.py and aligns JsonPromptProvider with settings SSOT. |
| [**ADR-052**](ADR-052-prompt-catalog-ssot-in-json.md) | 2026-11-06 | Prompt Catalog SSOT Consolidation in JSON Resource | Cognitive / Prompts | `ACCEPTED` | **Supersedes §1 of ADR-050**. Consolidates prompt templates and metadata in prompts.json with PromptSpec and bijective validation. |
| [**ADR-053**](ADR-053-lazy-presentation-cli-loading-and-subcommand-decoupling.md) | 2026-11-07 | Lazy Presentation CLI Loading, Subcommand Decoupling, and Default-Fast Ingestion | Presentation / CLI | `ACCEPTED` | Implements PEP 562 dynamic command loading ("CLI a Jato"), isolates heavy vendor runtimes (Whisper, Langfuse), inverts channel crawling to opt-in `--crawl`, and cleans developer launch tooling. |
| [**ADR-054**](ADR-054-unified-stage-transcript-envelope.md) | 2026-11-09 | Unified Stage Transcript Envelope and Stage-Invariant Polymorphism | DDD Tático / Entidades | `ACCEPTED` | **Partially superseded and refined by ADR-057**. Introduces `StageTranscript` base aggregate unifying the 3-VO Triad (`Channel`, `MediaProvenance`, `Content`). |
| [**ADR-055**](ADR-055-extreme-startup-latency-remediation-and-zero-read-lake-discovery.md) | 2026-11-09 | Comprehensive Presentation CLI Lazy Dispatching, Zero-Read Lake Scanning, and Deferred Adapter Initialization | Presentation / Performance | `ACCEPTED` | Extends ADR-047 and ADR-053 with Zero-Read Metadata Extraction across 1,000+ lake files, lazy Typer dispatching, and deferred SQLite/adapters setup. |
| [**ADR-056**](ADR-056-native-media-ingestion-channel-name-deduplication.md) | 2026-11-09 | Native Media Ingestion Channel Name Deduplication and Domain Triad Simplification | Ingestion / DDD Tático | `ACCEPTED` | **Partially refined by ADR-057**. Sanitizes channel extraction, derives canonical YouTube channel URL, and auto-infers ContentId from URL. |
| [**ADR-057**](ADR-057-monomorphic-stage-transcript-envelope-and-pure-triad-ingestion.md) | 2026-11-10 | Monomorphic StageTranscript Envelope and Pure Triad Ingestion | DDD Tático / Entidades | `ACCEPTED` | **Refines ADR-038, ADR-054, and ADR-056**. Enforces strictly monomorphic `StageTranscript`, removes Markdown table parsing from domain invariants, and enforces pure VO construction with zero loose primitive shims. |
| [**ADR-058**](ADR-058-unified-stage-transcript-persistence-and-dynamic-path-resolution.md) | 2026-11-10 | Unified Stage Transcript Persistence and Dynamic Path Resolution | Infra / Storage | `ACCEPTED` | **Refines ADR-043, ADR-054, and ADR-057**. Consolidates `save_stage_transcript` and `get_stage_transcript` with dynamic path resolution (`data/{stage}/{channel_name}/{content_id}.md`), eliminating triplicated YAML serialization. |
| [**ADR-059**](ADR-059-monomorphic-vault-repository-port-and-legacy-stage-method-elimination.md) | 2026-11-10 | Monomorphic Vault Repository Port and Legacy Stage Method Elimination | Storage / Ports & Adapters | `ACCEPTED` | **Complements ADR-058**. Eliminates legacy triplicated methods (`save_transcript`, `save_fluid_transcript`, `save_enriched_compendium`) from VaultRepositoryPort, ObsidianVaultAdapter, and Mock adapters in favor of monomorphic `save_stage_transcript` and `get_stage_transcript`. |
| [**ADR-060**](ADR-060-gap-filler-judge-criteria-v2.md) | 2026-11-12 | Gap Filler Judge Criteria v2 | Cognitive / Evaluation | `ACCEPTED` | Defines 7 canonical Gap Filler LLM Judge criteria (`braudelian_stratification`, `competing_hypotheses`, `conceptual_mechanical_decomposition`, `epistemic_grounding_segregation`, `extra_info_granularity`, `genealogy_hidden_agency`, `linear_style_naturalism`). |
| [**ADR-061**](ADR-061-unified-zero-fallback-judge-calibration-cli.md) | 2026-11-12 | Unified Zero-Fallback Judge Calibration CLI | Cognitive / Evaluation | `ACCEPTED` | Unifies offline judge calibration CLI across stages with `enable_fallback=False` and cooldown-aware checkpointing. **Implementation relocated to `evals/calibrate_judges.py` & `src/cresmo/application/evals/` per ADR-062**. |
| [**ADR-062**](ADR-062-structural-consolidation-evals-ssot-and-bootstrap-separation.md) | 2026-11-13 | Structural Consolidation, JSON Evals SSOT, Bootstrap Separation, and Repository Hygiene | Architecture Canon / Platform | `ACCEPTED` | Purges dormant/residual shims, promotes JSON Golden Sets as SSOT in `evals/`, extracts `src/cresmo/bootstrap/` and `PreflightProbePort`/`ChannelTaxonomyPort`, organizes adapters & tests, tracks runtime `SKILL.md` SSOT, and cleans git/CI/container hygiene. |
| [**ADR-063**](ADR-063-lean-telemetry-v2-zero-attribute-duplication-and-dynamic-versioning.md) | 2026-11-20 | Lean Telemetry v2 — Zero Attribute Duplication, Dynamic Pipeline Versioning, and Analytical Insight Metrics | Observability / Telemetry | `ACCEPTED` | **Refines ADR-016, ADR-026 Rule 9, ADR-027, ADR-034, ADR-037**. Purges loose `langfuse.input.*` / `langfuse.output.*` duplication, enforces `cresmo.*` Bounded Context namespacing, replaces legacy `cresmo:v2` with dynamic `importlib.metadata` versioning + `git_sha`, and adds analytical `cresmo.pipeline.*`, `cresmo.content.*`, cache-hit, and stage-ratio metrics. **Nomenclature refined by ADR-065**. |
| [**ADR-064**](ADR-064-gemini-free-tier-catalog-thinking-level-and-deprecated-param-removal.md) | 2026-11-20 | Gemini Free-Tier Catalog, `thinking_level` Governance, Deprecated Parameter Removal & Adapter Hardening | Infrastructure / Cognitive & Config | `ACCEPTED` | **Refines ADR-011, ADR-029, ADR-041**. Switches default primary/judge model to `gemini-3.5-flash-lite` with distinct fallback `gemini-3.6-flash`, enumerates all 11 Free-Tier text/multimodal models (`GEMINI_FREE_TIER_MODELS`), introduces `thinking_level` (`low` default) with model-aware clamping in `gemini_common.py`, purges deprecated Gemini `temperature` sampling params, sets `gemini_max_output_tokens=32768`, and adds thinking telemetry. |
| [**ADR-065**](ADR-065-hierarchical-stage-scoped-telemetry-nomenclature.md) | 2026-11-21 | Hierarchical Stage-Scoped Telemetry Nomenclature & Dynamic Generation Naming | Observability / Telemetry | `ACCEPTED` | **Refines ADR-037 and ADR-063**. Reorganizes the 4-tier trace tree into `cresmo.pipeline` $\to$ `cresmo.coordinator` $\to$ `cresmo.{stage_name}` $\to$ `cresmo.{stage_name}.generate[.pass_{N}]` / `cresmo.{stage_name}.generate_fallback[.pass_{N}]` / `cresmo.{stage_name}.judge` (with standalone `cresmo.llm.generate(_fallback)[.pass_{N}]` outside active stages) via pure `contextvars` propagation and creation-time observation decorators (`observe_llm_generation`, `observe_llm_generation_fallback`). |
| [**ADR-066**](ADR-066-hybrid-semantic-saturation-and-text-embedding-adapters.md) | 2026-11-21 | Hybrid Semantic Saturation, Pure Convergence Domain, and Hexagonal Text Embedding Adapters | Cresmo Core / Cognitive & Infra | `ACCEPTED` | **Refines ADR-039 and ADR-046; deletes `mechanical_validator.py` per ADR-010**. Splits syntax preflight (`prose_syntax_guard.py`) from pure convergence math (`convergence_evaluator.py`), introduces `SaturationVerdict`/`<NO_NEW_GAPS/>` fixed-point loop, `TextEmbeddingPort`, `HybridSaturationEvaluator`, Gemini/Ollama/TF-IDF resilient embedding adapters, and `cresmo.{stage}.saturation.pass_{N}` Langfuse spans. |
| [**ADR-067**](ADR-067-humble-presentation-cli-and-run-sync-use-cases.md) | 2026-11-22 | Humble Presentation CLI and Run/Sync Use Cases | Presentation / Application / Domain | `ACCEPTED` | **Refines ADR-002, ADR-010, ADR-026, ADR-053**. Extracts `RunSynthesisUseCase` and `SyncBatchUseCase`, adds `QuotaPoolExhaustedError`, `ProcessRuntimePort`, `load_fresh_settings`, and centralized `error_handler.py`, and purges all 12 dead CLI flags (including destructive `dedupe --dry-run` and `--no-crawl`). |
| [**ADR-068**](ADR-068-evals-hexagonal-decomposition-and-seed-ssot.md) | 2026-11-22 | Hexagonal Decomposition of Judge Calibration and JSON Seed SSOT | Cognitive / Evaluation | `ACCEPTED` | **Refines ADR-039, ADR-061, ADR-062; deletes `calibration_runner.py` per ADR-010**. Decomposes judge calibration into pure Application modules (`calibration_metrics`, `specs`, `executor`, `suite`), introduces `CalibrationCheckpointPort`/`CalibrationDatasetPort`/`CalibrationReportWriterPort`, externalizes JSON seeds to `evals/datasets/seeds/`, moves ASCII/SDT formatting to `presentation/formatters/calibration_report.py`, and standardizes English identifiers + `CalibrationVerdict(StrEnum)`. |
| [**ADR-069**](ADR-069-modular-domain-settings-package-and-infrastructure-environment.md) | 2026-11-22 | Modular Domain Settings Package and Pure Infrastructure Environment Helpers | Infrastructure / Config & Bootstrap | `SUPERSEDED` | **SUPERSEDED by ADR-074**. Decomposed monolithic `config.py` into flat sub-settings and extracted `infrastructure/environment.py`. |
| [**ADR-071**](ADR-071-langfuse-mirrored-prompt-resources-cohesion-and-taxonomy-relocation.md) | 2026-11-22 | Langfuse-Mirrored Prompt Resources, Context Normalization Parity & Taxonomy Relocation | Infrastructure / Prompts & Taxonomy | `ACCEPTED` | **Refines ADR-052; deletes `builders.py` & `taxonomy_catalog.py` per ADR-010**. Relocates `JsonTaxonomyCatalogAdapter` to `adapters/taxonomy/`, splits `prompts.json` into lightweight manifest + 36 Langfuse-mirrored `prompts/<key>/{system,user}.md` files, extracts `SkillDocumentLoader`/`TemplateRenderer`/`PromptContextNormalizer` for 1:1 local/remote parity, fixes `RAW_INDEX_CONCEPTS_REWRITE` system prompt, and wires `seed_prompts.py` via bootstrap factories. |
| [**ADR-072**](ADR-072-langfuse-tracing-environment-governance.md) | 2026-11-22 | Langfuse Tracing Environment Governance | Infrastructure / Config & Telemetry | `ACCEPTED` | **Amends ADR-069**. Enforces canonical `staging` default for `TelemetrySettings.langfuse_environment`, fail-fast validation against Langfuse environment regex, `LANGFUSE_TRACING_ENVIRONMENT` alias resolution, and bootstrap env mirroring/cleanup. |
| [**ADR-073**](ADR-073-conveyor-long-and-wide-expander-stages.md) | 2026-11-23 | Sequential Conveyor Integration of Long and Wide Expander Stages | Cognitive / Pipeline & Domain | `ACCEPTED` | **Refines ADR-031, ADR-039, ADR-058, ADR-060, ADR-071; deletes legacy shims per ADR-010**. Sequences `raw -> fluid_prose -> gap_filler -> long_expander -> wide_expander` through stage-agnostic `BUILD/REFINE` + `HybridSaturationEvaluator` (`max_passes` 5/7/5), refactors `long_expander` & `wide_expander` skills/prompts to `cresmo-gap-filler` + `cresmo-style-guide` parity, replaces `PipelineResult.{fluid_transcript,compendium}` with `stage_artifacts`/`final_transcript`, removes `ExpandCompendiumUseCase` and `gap_filler_passes`, and defines 5-criterion judge gates for both stages. |
| [**ADR-074**](ADR-074-hierarchical-immutable-settings-and-domain-policies.md) | 2026-11-23 | Hierarchical Immutable Settings & Pure Domain Policies (Zero-Legacy DDD Hexagonal Redesign) | Domain / Application / Infra / Bootstrap | `ACCEPTED` | **SUPERSEDES ADR-069; deletes `PipelineSettingsProtocol` & `DefaultPipelineSettings` per ADR-010**. Introduces pure frozen domain Policy Value Objects (`StageExecutionPolicy`, `DiscoveryPolicy`, `CompendiumRolloverPolicy`), `DiscoveryPaths`, hierarchical immutable `CresmoSettings` (`CRESMO_` + `__` delimiter, zero `AliasChoices` or legacy shims), and strict Hexagonal ISP bootstrap wiring. Refined by ADR-079 and ADR-080. |
| [**ADR-075**](ADR-075-high-throughput-native-media-ingestion.md) | 2026-11-23 | High-Throughput Native Media Ingestion (Metadata Pruning, Atom RSS Fast-Path, Pooled HTTPX & Faster-Whisper) | Infrastructure Media ACL / Config / Bootstrap | `ACCEPTED` | **Refines ADR-004, ADR-053, ADR-056**. Adds DASH/HLS/translated_subs manifest pruning and one-shot `yt-dlp` plugin loading, completeness-guaranteed YouTube Atom RSS fast-path (`feed.py`), pooled HTTP/2-capable `httpx.Client` replacing `urllib.request`, and lazy-loaded cached `FasterWhisperEngine` (`faster-whisper` / CTranslate2 + Silero VAD) replacing `openai-whisper`. |
| [**ADR-076**](ADR-076-codebase-hygiene-contract-minimalism-and-otlp-metrics.md) | 2026-11-24 | Codebase Hygiene, Backward-Compatibility Purge, Contract Minimalism & OTLP Metrics | Cresmo & IAM / Full Stack | `ACCEPTED` | **Refines ADR-010, ADR-023, ADR-033, ADR-042, ADR-058, ADR-062, ADR-067, ADR-070, ADR-074**. Purges dead adapters/shims and `src/config.py`, enforces Zero-Barrel default policy, trims ports & settings SSOT, unifies CLI error handling and pipeline ledger writes, and replaces pull `prometheus_client` with native OTLP HTTP push (`OtlpMetricsAdapter`, `MetricName`). Refined by ADR-079 and ADR-080. |
| [**ADR-077**](ADR-077-deep-codebase-hygiene-single-error-channel-and-strict-contracts.md) | 2026-11-24 | Deep Codebase Hygiene, Single Error Channel, Strict Contracts & Operational Telemetry Parity | Cresmo / Full Stack | `ACCEPTED` | **Refines ADR-010, ADR-019, ADR-023, ADR-029, ADR-031, ADR-058, ADR-064, ADR-066, ADR-067, ADR-068, ADR-071, ADR-073, ADR-074, ADR-075, ADR-076**. Establishes Single Error Channel `PipelineResult`, SSOT `vault_dir`+`data_dir`+`StageName`, 1-arg `MediaIngestionPort`, compositional `evaluate_prompt_judge` with fail-fast `judge_prompt_key`, single ledger owner `CresmoPipeline`, Golden Signals OTLP wiring, strict Mustache rendering, and `pyproject.toml` dependency hygiene. Refined by ADR-079 and ADR-080. |
| [**ADR-078**](ADR-078-unified-batch-execution-for-run-synthesis.md) | 2026-11-25 | Unified Batch Execution for RunSynthesisUseCase | Presentation / Application | `ACCEPTED` | **Refines ADR-067; aligns with ADR-035**. Treats `request.url` as a 1-item `BatchSource` batch, removing `_execute_single_video`, `mode`, and `single_*` fields from `RunSynthesisOutcome` and `_render_outcome`. |
| [**ADR-079**](ADR-079-unified-two-role-llm-architecture.md) | 2026-11-26 | Unified Two-Role LLM Architecture, Configurable Provider Chains, Symmetric Decorators & Naming Hygiene | Cresmo / Full Stack | `ACCEPTED` | **Refines ADR-019, ADR-029, ADR-031, ADR-074, ADR-076, ADR-077**. Unifies Synthesis (`LlmSynthesisPort.synthesize`) and Judge (`LlmJudgePort.evaluate`) roles with ordered provider chains, adds `FallbackLlmSynthesisAdapter`, `FallbackLlmJudgeAdapter`, `GeminiWebLlmAdapter`, `MetricsLlmSynthesisDecorator`, `MetricsLlmJudgeDecorator`, `LlmCritiqueAdapter`, and normalizes `Llm` casing and `llm_port` naming. Refined by ADR-080, ADR-081, and ADR-082. |
| [**ADR-080**](ADR-080-symmetric-llm-synthesis-judge-and-providers-config.md) | 2026-11-28 | Symmetric `LlmSynthesis` ↔ `LlmJudge` Architecture & `LlmProvidersSettings` Decoupling | Cresmo / Full Stack | `ACCEPTED` | **Refines ADR-074, ADR-076, ADR-077, ADR-079**. Decouples shared vendor credentials/endpoints into `LlmProvidersSettings` (`settings.llm_providers`) from role configs (`settings.llm_synthesis`, `settings.llm_judge`), enforces 1:1 symmetry across ports (`llm_synthesis_port.py`), OTLP metrics (`LLM_SYNTHESIS_REQUEST_DURATION` / `LLM_JUDGE_REQUEST_DURATION`), adapter packages (`llm_providers/`, `llm_synthesis/`, `llm_judge/`), factories (`llm_synthesis_factory.py`, `llm_judge_factory.py`), application parameters (`llm_synthesis_port`, `llm_judge_port`), and CLI flags (`--llm-synthesis-provider`, `--llm-judge-provider`) with zero legacy shims. Refined by ADR-081 and ADR-082. |
| [**ADR-081**](ADR-081-infrastructure-only-model-warmup-lifecycle.md) | 2026-11-29 | Infrastructure-Only Model Warmup Lifecycle (`Warmable` Protocol) | Cresmo / Ports, Infra, Bootstrap, CLI | `ACCEPTED` | **Refines ADR-079 and ADR-080**. Purges `warmup()` from `LlmSynthesisPort`, `LlmCritiqueSynthesisPort`, decorators, `PipelineStageRunner`, `CresmoPipeline`, and use cases; introduces infrastructure-only `@runtime_checkable` `Warmable` protocol + `warmup_primary_adapter()` helper (`llm_providers/warmup.py`), adds `Warmable` support to `OllamaLlmJudgeAdapter`, and triggers primary-only warmup via `enable_warmup` in `composition.py`. |
| [**ADR-082**](ADR-082-stateless-gemini-web-profile-bootstrap.md) | 2026-11-30 | OS-Agnostic Native Gemini Web Profile Bootstrap & Stateless Adapter Execution | Cresmo / Preflight, Infra, Bootstrap, CLI | `ACCEPTED` | **Refines ADR-079, ADR-080, ADR-081**. Removes stateful `GeminiWebSessionProtocol` / `_PlaywrightGeminiWebSession` with zero legacy shims; introduces OS-agnostic `PlatformProfileStrategy` (`Linux`, `MacOS`, `Windows`, `Android` slot, `Unknown`) + SQLite/lock inspector (`GeminiWebProfileStatus`), native browser bootstrap command `cresmo login-web`, conditional sole-provider preflight gating (`PreflightHealthChecker`), `check-config` diagnostics, and stateless scoped `sync_playwright` turn execution behind `GeminiWebPromptRequest`. |

---

## 3. Thematic Clusters & Bounded Contexts

```mermaid
graph TD
    A000["ADR-000: Patterns & Anti-Patterns Catalog<br><b>(Supreme Reference Canon)</b>"] --> Core
    A000 --> Ingestion
    A000 --> Cognitive
    A000 --> SRE
    A000 --> Platform

    subgraph Core ["1. Core Domain & Pipeline Execution"]
        A001["ADR-001: Modular Monolith Strangling"]
        A002["ADR-002: Presentation CLI (Deprecated)"]
        A042["ADR-042: Modern Typer CLI Adapter"]
        A003["ADR-003: PES Production Architecture"]
        A007["ADR-007: Synthesis Template Method (Superseded)"]
        A021["ADR-021: Unified Pipeline Execution"]
        A030["ADR-030: Quality Gate Retry Fabric"]
        A031["ADR-031: StageConfig & Reflection Fabric"]
        A038["ADR-038: Pure 3-VO Triad Composition"]
        A054["ADR-054: Unified Stage Transcript Envelope"]
        A057["ADR-057: Monomorphic StageTranscript Envelope"]
        A002 -. superseded by .-> A042
        A007 -. superseded by .-> A021
        A021 -. refined by .-> A030
        A030 --> A031
        A031 --> A038
        A038 --> A054
        A054 -. refined by .-> A057
    end

    subgraph Ingestion ["2. Media Ingestion & Feed Synchronization"]
        A004["ADR-004: Native Media Ingestion"]
        A009["ADR-009: Streaming Batch Discovery"]
        A010["ADR-010: Zero Legacy Shims"]
        A012["ADR-012: Multi-Criteria Sync Filtering"]
        A015["ADR-015: Artifact Exclusion Invariants"]
        A047["ADR-047: Discovery Lake IO Optimization"]
        A055["ADR-055: Zero-Read Lake Scanning & Lazy Dispatch"]
        A056["ADR-056: Ingestion Channel Deduplication"]
        A001 -. isb.ai ACL replaced by .-> A004
        A009 -. tightened by .-> A010
        A010 --> A012 --> A015
        A015 --> A047
        A047 --> A055
        A004 --> A056
    end

    subgraph Cognitive ["3. AI Cognitive Engine & Prompt Governance"]
        A011["ADR-011: Zero Hardcoded Tunables"]
        A013["ADR-013: Indexing LLM-as-a-Judge"]
        A017["ADR-017: Langfuse v4 & Anonymizer"]
        A022["ADR-022: System/User Segregation"]
        A024["ADR-024: Inventory Two-Gate Defense"]
        A028["ADR-028: Decouple Fluid Prose"]
        A029["ADR-029: Unified LlmJudgePort"]
        A039["ADR-039: Canonical Judge Criteria & Gates"]
        A040["ADR-040: Dynamic Multi-Skill Composition"]
        A045["ADR-045: Cognitive-Load-Tiered Pipeline (PROPOSED)"]
        A046["ADR-046: Unified State-Driven Gap Filler Prompt"]
        A050["ADR-050: Prompt Task SSOT (Deprecated)"]
        A051["ADR-051: Elimination of Hardcoded Prompt Strings"]
        A052["ADR-052: Prompt Catalog SSOT in JSON"]
        A060["ADR-060: Gap Filler Judge Criteria v2"]
        A061["ADR-061: Zero-Fallback Calibration CLI"]
        A066["ADR-066: Hybrid Semantic Saturation"]
        A011 --> A013
        A013 --> A024
        A017 --> A022
        A017 --> A040
        A022 --> A028
        A024 --> A029
        A029 --> A039
        A039 --> A045
        A028 --> A046
        A040 --> A050
        A050 -. superseded by .-> A052
        A051 --> A052
        A039 --> A060 --> A061
        A039 -. refined by .-> A066
        A046 -. refined by .-> A066
    end

    subgraph SRE ["4. Observability, Telemetry & SRE Platform"]
        A014["ADR-014: Fail-Fast Preflight Probes"]
        A016["ADR-016: OTel Conventions & FinOps"]
        A023["ADR-023: Prometheus SRE Golden Signals"]
        A025["ADR-025: Grafana Loki Structured Logs"]
        A027["ADR-027: Unified Telemetry & Conventions"]
        A034["ADR-034: Algorithmic & Cognitive Parity"]
        A035["ADR-035: Atomic Traces (Anti Mega-Trace)"]
        A036["ADR-036: Clean Namespacing & Observation Binding"]
        A037["ADR-037: 4-Tier Lean Telemetry Topography"]
        A044["ADR-044: Structlog Logging Unification"]
        A063["ADR-063: Lean Telemetry v2"]
        A065["ADR-065: Hierarchical Stage-Scoped Nomenclature"]
        A014 --> A016 --> A023 --> A025 --> A027
        A027 --> A034 --> A035 --> A036 --> A037
        A037 -. refined by .-> A063 -. refined by .-> A065
        A025 -. superseded in part by .-> A044
    end

    subgraph Platform ["5. SOTA-KISS Canon & Supporting Infrastructure"]
        A005["ADR-005: Multi-Role Container 12-Factor"]
        A006["ADR-006: Workspace Anchor Discovery"]
        A008["ADR-008: Isolation of Test Doubles"]
        A018["ADR-018: IAM Bounded Context & BFF"]
        A019["ADR-019: Nomenclature & ChannelName VO"]
        A020["ADR-020: SOTA-KISS Architectural Canon"]
        A026["ADR-026: Code Smell & Anti-Pattern Governance"]
        A032["ADR-032: Composite Channel & Content VOs"]
        A033["ADR-033: Asymmetric Hybrid Composition"]
        A041["ADR-041: Gemini Credential Pool Failover"]
        A043["ADR-043: Fluid Transcript Vault Persistence"]
        A048["ADR-048: Architectural Remediation & Domain Mutation"]
        A049["ADR-049: Application Mutation Blindage"]
        A053["ADR-053: Lazy CLI Loading & Fast-Default"]
        A062["ADR-062: Structural Consolidation & Hygiene"]
        A067["ADR-067: Humble Presentation CLI & Run/Sync Use Cases"]
        A068["ADR-068: Hexagonal Evals Decomposition & Seed SSOT"]
        A069["ADR-069: Modular Domain Settings (Superseded)"]
        A071["ADR-071: Langfuse-Mirrored Prompts & Taxonomy Relocation"]
        A072["ADR-072: Langfuse Tracing Environment Governance"]
        A073["ADR-073: Sequential Long & Wide Expander Conveyor Stages"]
        A074["ADR-074: Hierarchical Immutable Settings & Domain Policies"]
        A019 --> A020 --> A026
        A020 --> A032 --> A033
        A005 --> A041
        A033 --> A043
        A026 --> A048 --> A049
        A042 --> A053
        A049 --> A062
        A053 --> A062
        A053 --> A067
        A062 --> A067
        A062 --> A068
        A062 --> A069 -. superseded by .-> A074
        A062 --> A071
    end
```

---

## 4. Key Precedence & Overwrite Mappings

When navigating the architecture, apply these authoritative precedence relationships:

### 4.0 Supreme Architectural Canon (ADR-000 Overarching Precedence)
- **ADR-000** defines the inviolable patterns and strictly prohibited anti-patterns (`*`).
- **Precedence Rule:** In any architectural trade-off or PR review, prohibitions in ADR-000 take absolute precedence over later compromises or expediency shortcuts.

### 4.1 Pipeline Orchestration (ADR-021 overrides ADR-007; ADR-028, ADR-031, ADR-054 & ADR-057 refine ADR-021)
- **ADR-007** originally scoped the Template Method to downstream synthesis (`_synthesize_transcript`), leaving raw transcript indexing duplicated and outside the telemetry session span.
- **ADR-021** hoisted the Template Method to `CresmoPipeline.execute(...)` as the single root execution span.
- **ADR-028** decoupled fluid prose and placed it as Stage 1 *before* `raw_indexing`, ensuring clean normalized prose enters catalog indexing.
- **ADR-031** introduced `PipelineStageRunner.run_evaluated_stage` and universal `StageConfig`, replacing monolithic coordinator dispatch.
- **ADR-054** and **ADR-057** unified stage outputs under the monomorphic `StageTranscript` envelope (`Channel`, `MediaProvenance`, `Content`), enabling declarative stage conveyor execution (`StageName`).
- **Precedence Rule:** Implementations must strictly follow **ADR-028**, **ADR-031**, and **ADR-057**.

### 4.2 Legacy Elimination (ADR-010 overrides ADR-009 Backward Compatibility)
- **ADR-009** introduced streaming batch source discovery but preserved backward compatibility shims (`execute_stream` alongside `execute(query) -> list`).
- **ADR-010** established the zero-legacy-shims invariant, demanding immediate removal of transitional adapters in favor of a single pure streaming interface `execute(query) -> Iterator[BatchSource]`.
- **Precedence Rule:** No transitional compatibility shims are permitted in the codebase. Materialization is strictly the caller's responsibility via `list(stream)`.

### 4.3 Media Ingestion Decommissioning (ADR-004 supersedes ADR-001 ISB.AI ACL)
- **ADR-001** wrapped legacy `playground/isb.ai` via an Anti-Corruption Layer.
- **ADR-004** completely decommissioned `playground/isb.ai`, replacing it with `NativeMediaIngestionAdapter` wrapping `yt-dlp` and `whisper`.
- **Precedence Rule:** The codebase must never depend on or import from legacy `playground/isb.ai`.

### 4.4 Presentation CLI (ADR-042 supersedes ADR-002)
- **ADR-002** established the CLI driving adapter using standard library `argparse`.
- **ADR-042** completely deprecated `argparse` in favor of `TyperCliDrivingAdapter` (Typer + Rich) with declarative validation, colored terminals, and type safety.
- **Precedence Rule:** All CLI commands must be implemented via Typer under `src/cresmo/presentation/`.

### 4.5 SOTA-KISS Domain Modeling & Hybrid Asymmetric Composition (ADR-033 & ADR-038 supersede ADR-019 & ADR-032)
- **ADR-019** introduced standalone single-field `ChannelName`.
- **ADR-032** merged channel attributes into composite `Channel` and created `Video = Content` alias.
- **ADR-033** banned *Primitive Obsession Obsession & Class Explosion* (single-field wrappers inside composite objects) and *Primitive Obsession Reversa*. Established **Composição Híbrida Assimétrica Intencional**: identity attributes retain strong VOs (`ChannelId`, `ContentId`), while contextual attributes (`name`, `category`, `url`, `title`, `publication_date`) are self-validated primitive fields inside composite VOs (`Channel`, `Content`). Removed `Video = Content` alias and decommissioned `ChannelTenantId` in favor of `Channel.tenant_key`.
- **ADR-038** refactored transcripts into the Pure 3-VO Triad (`Channel`, `MediaProvenance`, `Content`), eliminating `upload_date` temporal aliasing and flat property sprawl.
- **Precedence Rule:** All domain entities must employ the Pure 3-VO Triad composition with zero backward compatibility.

### 4.6 Telemetry Invariants & Topography (ADR-035 & ADR-037 supersede ADR-016 & ADR-021 Mega-Trace)
- **ADR-016** and **ADR-021** wrapped multi-item batch executions under a single root trace named `cresmo.pipeline.execution`.
- **ADR-035** formally banned the **Mega-Trace Monolith** as an anti-pattern, codifying **1 Trace = 1 Work Item** with lightweight `batch_id` metadata correlation.
- **ADR-036** codified stage-prefixed metric namespacing (`{stage_name}.{criterion}`) and bound evaluation scores to active span `observation_id`.
- **ADR-037** codified the 4-tier lean telemetry topography, decoupling Trace (`cresmo.synthesis_pipeline`) from Root Span (`pipeline.coordinator`) and banning `Homonymous Trace Root Redundancy*`.
- **Precedence Rule:** Every processed item represents an independent trace. Traces must strictly conform to the 4-tier topography in ADR-037.

### 4.7 Dynamic Multi-Skill Resolution (ADR-040 extends ADR-017 & ADR-028)
- **ADR-017** established prompt template management via `prompts.json` and scalar `skill_name`.
- **ADR-040** enhanced `JsonPromptProvider` to support dynamic multi-skill block resolution (`skills: [...]`), allowing seamless composition of cross-cutting style guides (`cresmo-style-guide`) with stage-specific skills (`cresmo-fluid-prose`), eliminating prompt copy-paste drift.
- **Precedence Rule:** Prompts requiring authorial style must dynamically inject skills via `skills: [...]`.

### 4.8 Credential Failover Rotation (ADR-041 extends ADR-005, ADR-011, ADR-014, ADR-029)
- **ADR-041** implemented thread-safe, quota-aware failover via `GeminiCredentialPool` handling HTTP 429 (`RESOURCE_EXHAUSTED`) with server `retryDelay` cooldown, preventing pipeline hangs on Free Tier quota exhaustion.
### 4.9 Fluid Transcript Vault Persistence and Checkpointing (ADR-043 extends ADR-015 & ADR-028)
- **ADR-028** decoupled `fluid_prose` detranscription from Socratic gap filling, creating the `FluidTranscript` aggregate in-memory.
- **ADR-043** extended `VaultRepositoryPort` and `ObsidianVaultAdapter` to persist and retrieve `FluidTranscript` aggregates in `data/fluid/{channel_name}/{video_id}.md` with YAML frontmatter. Implemented idempotent pipeline checkpointing, enabling crash recovery and complete data provenance lineage (`data/raw` $\to$ `data/fluid` $\to$ `data/enriched`).
- **Precedence Rule:** Stage 1 `fluid_prose` outputs must be atomically persisted to `data/fluid/`. Pipelines must check for existing checkpoints before triggering redundant LLM inference.

### 4.10 Cognitive-Load-Tiered Pipeline & Evaluator Escalation (ADR-045 extends ADR-029, ADR-030, ADR-031 & ADR-039)
- **ADR-045 (PROPOSED)** eliminates the Homogeneous Model Anti-Pattern, codifying the Evaluator Epistemic Asymmetry Principle (Judge capability $\ge$ Generator capability).
- Establishes heterogeneous generator allocation across the 4 Cresmo stages (Lightweight for `fluid_prose`, Frontier for `gap_filler`, Structured Mode for `cresmo_atomic`, Algorithmic Native for `mocs`).
- Introduces 3-tier quality gates: Tier 0 (Mechanical/Pydantic zero-cost filters), Tier 1 (`LlmJudgePort` evaluation), Tier 2 (Model Cascading or Reflective Diagnostic Self-Repair).
- **Precedence Rule (Pending Approval):** Once accepted, stages must not execute uniform global model configurations; they must declare explicit generator tiers and escalation policies.

### 4.11 Prompt Catalog SSOT Consolidation (ADR-052 supersedes ADR-050; ADR-051 extends ADR-011)
- **ADR-050** established `PROMPT_REGISTRY` in Python code (`registry.py`).
- **ADR-052** completely superseded §1 of ADR-050 by retiring `registry.py` and establishing `prompts.json` as the Single Source of Truth for prompt templates and metadata, validated via Pydantic `PromptSpec` and bijective `load_prompt_catalog()` in `catalog.py`.
- **ADR-051** purged inline fallback strings from `builders.py` and aligned resource loading with `CresmoSettings`.
- **Precedence Rule:** All prompt templates and descriptions reside exclusively in `prompts.json` and are accessed via `PromptCatalog`. Zero prompt strings exist in Python source files.

### 4.12 Presentation CLI Fast-Default and Lazy Dispatching (ADR-053 & ADR-055 extend ADR-042 & ADR-047)
- **ADR-053** implemented PEP 562 lazy loading ("CLI a Jato") and inverted channel crawler behavior (`--crawl` opt-in).
- **ADR-055** introduced custom lazy Typer command dispatching and Zero-Read Metadata Extraction across 1,000+ raw lake files, reducing startup and loop initialization latency from >100s to <100ms.
- **Precedence Rule:** All CLI command registration and external runtime loading (Whisper, Langfuse, SQLite DDL) must remain deferred until explicitly invoked.

### 4.13 Monomorphic StageTranscript Envelope (ADR-057 refines ADR-038, ADR-054 & ADR-056)
- **ADR-054** introduced `StageTranscript` base class but retained loose primitive keyword arguments in its constructor and Markdown table verification regex (`_TABLE_PATTERN`) in domain invariants.
- **ADR-056** introduced automatic `content_id` extraction in `StageTranscript.__init__` and URL-ContentId cross-validation in `SourceTranscript`.
- **ADR-057** superseded the loose primitive constructors and domain Markdown table checks: `StageTranscript` is strictly monomorphic with pure Value Object triad injection (`Channel`, `MediaProvenance`, `Content`). Markdown syntax verification is delegated to stage descriptors, prompt specifications, and `LlmJudgePort`.
- **Precedence Rule:** Domain entities accept only pure Value Objects during construction. Formatting validation belongs to the evaluation layer.

### 4.14 Unified Stage Transcript Persistence (ADR-058 refines ADR-043, ADR-054 & ADR-057)
- **ADR-043** specified separate persistence for fluid transcripts in `data/fluid/`.
- **ADR-058** unifies persistence across all conveyor stages under dynamic path resolution: `data/{stage}/{channel_name}/{content_id}.md`. Eliminates triplication across `save_transcript`, `save_fluid_transcript`, and `save_enriched_compendium` into a single canonical `save_stage_transcript` engine with monomorphic YAML frontmatter formatting.
- **Precedence Rule:** All stage artifact persistence routes through `save_stage_transcript` with dynamic directory resolution. Hardcoded stage-matching in storage adapters is deprecated.

---

## 5. Architectural Governance Rules

1. **ADR-First Invariant:** No functional or infrastructural production code is written without an approved ADR and corresponding specification (`docs/specs/SPEC-*.md`).
2. **Ubiquitous Language Synchronization:** All technical terms and domain aggregates declared in an ADR must be indexed in [`docs/GLOSSARY.md`](../GLOSSARY.md).
3. **Hermetic Test Double Policy:** In accordance with [ADR-008](ADR-008-isolation-of-test-doubles.md), test fakes, stubs, and doubles reside exclusively in `tests/doubles/` and are never packaged into production modules.
4. **Modifying Existing Decisions:** When an architectural direction shifts, create a new ADR detailing the motivation and explicitly note the preceding ADR being superseded or refined.

