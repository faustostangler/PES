# DISCO-002: Experimental Handbooks Ecosystem Legacy Archaeology & DRY Refactoring Discovery

**Date**: 2026-12-22  
**Phase**: Phase 0 — Angiography (Legacy Archaeology & Reverse Engineering)  
**Author**: Doctor Stangler Committee (Angiographer — Scout + 5 Parallel Research Subagents)  
**Status**: DRAFT / FROZEN INPUT FOR PHASE 1 ADR  
**Target Systems**: `playground/refraction_handbook/`, `playground/strabismus_handbook/`, `playground/strabismus/`, `playground/ontology_handbook/`, `playground/software_platform_ai_handbook/`, `src/cresmo/`, `src/shared_kernel/`, `.agents/skills/`, `tools/`  
**Supersedes / Context Note**: `DISCO-001-cresmo-ecosystem-archaeology.md` is now largely resolved inside `src/cresmo/` (204 Python files, 30,981 LOC, Hexagonal/DDD architecture). This discovery audits the 5 experimental Handbook playgrounds against `src/cresmo/` and `src/shared_kernel/` to architect a clean, DRY `handbook` Bounded Context.

---

## 1. Executive Summary & Context

Five experimental handbook pipelines currently coexist under `playground/` totaling **22 Python files (12,826 LOC)** across four domains (Refraction, Strabismus, Ontology, Software/Platform AI). None of them share code via imports; instead, they evolved via copy-paste forks with progressive capability drift:

1. **Three-Generation Evolutionary Lineage**:
   - **Gen-1 (`ontology_handbook`, `software_platform_ai_handbook`, `strabismus_handbook/extract_strabismus_handbook.py`)**: Pure-stdlib, single-layer NotebookLM (`nlm`) CLI extractors with monolithic per-query prompts, flat 2-level `X.Y` querying, and single-profile `nlm usage --json` polling (exhibiting active JSON schema drift between `windows[].percent_remaining` and `rolling.remaining_pct`).
   - **Gen-2 (`strabismus_handbook/extract_strabismus_nlm_handbook.py` + `narration_pipeline/`, `strabismus/` OCR)**: Two-layer NotebookLM extraction (`nlm chat configure` Layer-1 persistent system prompt + compact Layer-2 per-query prompts), multi-profile quota rotation via private `notebooklm_tools` RPC bypass, hybrid Tesseract + Gemini Vision OCR, and a 4-stage `agy` narration pipeline (`bp -> s1 -> s2 -> s3 -> audit`). Also introduces a unique screenshot+OCR book-reconstruction engine (`reconstruct_csm.py`).
   - **Gen-3 (`refraction_handbook/` — Most Advanced Baseline)**: Adds semantic leaf-kind classification (`theory`/`case`/`analogy`), balanced leaf slicing, fail-fast index-vs-meta drift validators, PIL scan preprocessing + multilingual OCR prompts, and `narration_pipeline/quota_and_cache.py` (per-stage model routing, `agy usage` ANSI parser, fallback chains, error classification, SHA-256 `StageCache` with atomic rename and legacy disk adoption).
2. **Entanglement of Deterministic Logic, LLM Inference, Hardcoded Prompts & Topic Rules**: Every playground mixes deterministic parsing/auditing/caching with subprocess LLM calls (`nlm`, `agy`, `google.genai`), multi-kilobyte inline PT-BR prompts, and hardcoded domain taxonomies (`NB_ID`, `CHAPTER_META`, `ACTS`, `SSOT_MAP`, `CUSTOM_LEAF_SLICES`).
3. **Massive DRY Opportunity Blocked by `src/cresmo/` Coupling**: `src/cresmo/` already implements production-grade Hexagonal Ports & Adapters for `gemini_api` (key pool + 429 cooldowns + failover), `gemini_web` (Playwright persistent profile), `ollama`, `GDocsCliDocFetcher` + `GDocSyncCache` + recursive `SkillDocumentLoader` (already compatible with all 4 Google Docs SSOT skills!), `PromptCatalog`, `JsonCalibrationCheckpointStore`, and OTel/Langfuse/Prometheus telemetry. However, `src/shared_kernel/` currently contains **only** `AuthenticatedUser` (38 LOC), and reusable infrastructure inside `src/cresmo/` imports Cresmo-internal VOs (`PromptKey`, `ChatPrompt`), exceptions, and `CRESMO_` settings—blocking clean `handbook` reuse until promoted to `src/shared_kernel/`.
4. **Zero-Reuse Gaps (Net-New Capabilities)**: Neither `src/cresmo/` nor `src/shared_kernel/` has any Adapter/Port for **NotebookLM (`nlm`/MCP)**, **Hybrid PDF/OCR (Tesseract + Vision)**, **Screenshot Book Reconstruction**, **Narration TTS Hygiene Auditing**, or **VoiceStudio TTS**.

---

## 2. Legacy Boundary & File Inventory (Deterministic Scout Output)

### 2.1 Codebase Scale & Footprint

| Target | Python Files | Total LOC | Non-Py Dirs | Generation / Role |
| :--- | ---: | ---: | ---: | :--- |
| `playground/refraction_handbook` | 10 | 6,187 | 19 | **Gen-3 Baseline** (YT scraper + Gen-2/3 NLM + Hybrid OCR + Narration w/ Quota & Cache) |
| `playground/strabismus_handbook` | 7 | 4,426 | 10 | **Gen-2 Predecessor** (Gen-1 + Gen-2 NLM + Narration w/o `quota_and_cache.py`) |
| `playground/strabismus` | 3 | 1,011 | 6 | **Gen-2 OCR + Unique CSM Book Reconstructor** |
| `playground/ontology_handbook` | 1 | 561 | 8 | **Gen-1 NLM Extractor** (hardcoded 6-chapter taxonomy) |
| `playground/software_platform_ai_handbook` | 1 | 641 | 3 | **Gen-1.5 NLM Extractor** (`mind_maps/mm_*.json`, `--chapters`, `--dry-run`) |
| `src/cresmo` | 204 | 30,981 | 21 | **Target Architectural Reference** (Hexagonal/DDD Modular Monolith) |
| `src/shared_kernel` | 2 | 38 | 0 | **Shared Kernel** (`AuthenticatedUser` only) |
| `tools` | 2 | 1,397 | 0 | **Quality Gates** (`cresmo_mutation_sweeper.py`, `run_mutation_gate.py`) |

### 2.2 Clone & Divergence Matrix vs. `refraction_handbook` (SHA-256 + Unified Diff)

🟢 CONFIRMED (Scout script deterministic AST/SHA-256 scan): Zero byte-identical SHA-256 clones exist across playgrounds because every copy mutated paths, chapter counts, or domain strings. Conceptual similarity proves extensive copy-paste lineage:

| Target File | Refraction Counterpart | Status | Similarity | +Lines / -Lines | Key Real Delta |
| :--- | :--- | :--- | ---: | ---: | :--- |
| `strabismus_handbook/narration_pipeline/assemble_and_audit.py` | `refraction_handbook/narration_pipeline/assemble_and_audit.py` | NEAR-CLONE | 0.996 | +1 / -1 | Only `argparse` description string (`Strabismus v4` vs `Refraction v1`) |
| `strabismus_handbook/narration_pipeline/wf_run_chapter.py` | `refraction_handbook/narration_pipeline/wf_run_chapter.py` | NEAR-CLONE | 0.989 | +6 / -6 | Topic paths, title, chapter count (15 vs 16) |
| `strabismus_handbook/narration_pipeline/wf_phase1_blueprints.py` | `refraction_handbook/narration_pipeline/wf_phase1_blueprints.py` | NEAR-CLONE | 0.969 | +5 / -5 | Topic paths, title, chapter count (15 vs 16) |
| `strabismus/ocr_pdfs.py` | `refraction_handbook/ocr/ocr_pdfs.py` | DIVERGENT | 0.963 | +5 / -19 | Lacks PIL margin crop + autocontrast; defaults `por`; omits `TABLE\|DIAGRAM` |
| `strabismus/gemini_vision_ocr.py` | `refraction_handbook/ocr/gemini_vision_ocr.py` | DIVERGENT | 0.873 | +29 / -39 | Single PT-BR prompt + `spa` if-branch (`--lang eng` broken); `parents[1]` |
| `strabismus_handbook/narration_pipeline/prepare_manifest.py` | `refraction_handbook/narration_pipeline/prepare_manifest.py` | DIVERGENT | 0.848 | +82 / -90 | Lacks `gemini-helium-medium` SSOT fallback/backoff & `--allow-partial` |
| `strabismus_handbook/narration_pipeline/main.py` | `refraction_handbook/narration_pipeline/main.py` | DIVERGENT | 0.773 | +92 / -435 | Lacks `quota_and_cache.py`, `_exec_agy_once`, per-stage models, fallback chains |
| `strabismus_handbook/extract_strabismus_nlm_handbook.py` | `refraction_handbook/extract_refraction_nlm_handbook.py` | DIVERGENT | 0.768 | +248 / -440 | Lacks `case`/`analogy` leaf typing, balanced batching, `validate_task_rules` |
| `strabismus/reconstruct_csm.py` | *(none)* | UNIQUE | — | 427 LOC | **Unique**: Screenshot header-strip OCR + outlier guard + PDF/MD reconstruction |
| `strabismus_handbook/extract_strabismus_handbook.py` | `extract_refraction_nlm_handbook.py` | LEGACY v0 | 0.237 | +252 / -1332 | Gen-1 single-layer `mind_map.json` extractor (input file deleted on disk) |
| `ontology_handbook/extract_ontology_handbook.py` | `extract_refraction_nlm_handbook.py` | GEN-1 | 0.201 | +346 / -1363 | Gen-1 single-layer NLM; hardcoded 6-chapter taxonomy (ignores `mind_map.json`) |
| `software_platform_ai_handbook/extract_software_platform_ai_handbook.py` | `extract_refraction_nlm_handbook.py` | GEN-1.5 | 0.206 | +412 / -1349 | Gen-1 single-layer NLM; externalized `mind_maps/mm_*.json`, `--chapters`, `--dry-run` |

---

## 3. Business Rules & Pipeline Stages Extracted

### Stage 0: Upstream Source Ingestion (Video, PDFs, Screenshots)
1. **Native YouTube Subtitle Extraction (`extract_refraction_handbook.py`)**:
   - 🟢 CONFIRMED (`extract_refraction_handbook.py:65-79,155-205,297-345`): Preloads `yt_dlp.plugins.load_all_plugins()` once under a lock to avoid importlib deadlocks. Strictly rejects machine-translated tracks (`tlang=`), prioritizing manual PT/EN then `*-orig` auto-captions (`json3` > `vtt`). Enforces cross-worker global HTTP 429 cooldown and reconstructs `json3`/`vtt` into 5-sentence prose paragraphs.
   - 🟢 CONFIRMED (`extract_refraction_handbook.py:320-345,429-439`): Reverse-seeds `.cache/<video_id>.json` from existing `transcripts/*.md`; failed records (`ok: false`) are never persisted to cache.
2. **Two-Phase Hybrid PDF OCR (`ocr_pdfs.py` + `gemini_vision_ocr.py`)**:
   - 🟢 CONFIRMED (`refraction_handbook/ocr/ocr_pdfs.py:41-202`): Phase 1 renders grayscale PNGs at 300 DPI (`pdftoppm`), applies PIL white-margin crop + `ImageOps.autocontrast` (absent in `strabismus/ocr_pdfs.py:158-181`), runs Tesseract `tessdata_best` TSV (`OMP_THREAD_LIMIT=1`), and triages deterministically: `word_count < 12` -> `blank_or_image`; `mean_conf < 85`, `low_conf_ratio > 0.15` (conf < 70), dot leaders (`\.{4,}`), table/diagram markers, or >=3 symbol-noise tokens -> `needs_vision`; otherwise `clean`.
   - 🟢 CONFIRMED (`refraction_handbook/ocr/gemini_vision_ocr.py:108-180`): Phase 2 sends ONLY `needs_vision` pages (200 DPI PNG) to `gemini-3.5-flash-lite` (`temperature=0.0`) with round-robin multi-key rotation and exponential backoff on 429/503, then deterministically merges `.vision.txt` over Tesseract `.txt` into `<pdf_stem>.md` annotated with `<!-- page: N | source: vision|tesseract|empty -->`.
3. **Screenshot Book Reconstruction (`strabismus/reconstruct_csm.py`)**:
   - 🟢 CONFIRMED (`strabismus/reconstruct_csm.py:41-423`): Crops top 10% header strip of out-of-order screenshots, 3x LANCZOS upscales + autocontrast, runs parallel Tesseract PSM 6 (`eng`), parses Roman (`i..xx`) and Arabic (`1..568`) page numbers, rejects OCR outliers via neighbor jump guard + linear interpolation, pairs `.txt` captures to images by printed page number (8s timestamp fallback), and emits RGB PDF + structured Markdown + `csm_manifest.json`.

### Stage 1: Knowledge Base Mining (NotebookLM Extraction)
1. **Gen-2/3 Two-Layer Governance (`extract_refraction_nlm_handbook.py`, `extract_strabismus_nlm_handbook.py`)**:
   - 🟢 CONFIRMED (`extract_refraction_nlm_handbook.py:281-323,786-828`): Persists static treatise governance (`GLOBAL_SPINE`, `SSOT_MAP`, continuous prose & anti-duplication rules; <=9,500 chars) into NotebookLM Layer 1 via `nlm chat configure --goal custom --response-length longer` across all profiles, keeping Layer 2 per-query prompts compact (<=3,200 chars) with local neighborhood context (`prev`, `next`, `sibling_groups`, `sibling_leaves`).
2. **Heterogeneous Mind-Map Tree Slicing & Fail-Fast Drift Guards**:
   - 🟢 CONFIRMED (`extract_refraction_nlm_handbook.py:326-783`): Recursively walks L2–L5 JSON trees (`indice-v4.json`), partitions contiguous runs by semantic kind (`theory`/`case`/`analogy`), applies balanced batch caps + `CUSTOM_LEAF_SLICES`, and fails fast if `indice-v4.json` drifts from `CHAPTER_META` or task rules (`validate_chapters_against_meta`, `validate_task_rules`).
   - 🟢 CONFIRMED (`extract_refraction_nlm_handbook.py:1254,1515-1523`): Cache invalidation requires exact `leaves` list equality (`cached["leaves"] == expected_leaf_labels`); post-assembly audit verifies 100% leaf coverage.
3. **Multi-Profile Quota Rotation & Post-Processing**:
   - 🟢 CONFIRMED (`extract_refraction_nlm_handbook.py:941-1054`; `extract_strabismus_nlm_handbook.py:749-858`): Bypasses `nlm usage` truncation by invoking `nlm`'s venv Python to call private `notebooklm_tools.cli.utils.get_client` -> `c._call_rpc(c.RPC_GET_USAGE, ...)`, extracting exact reset epochs, rotating profiles, and sleeping until earliest reset.
   - 🟢 CONFIRMED (`extract_refraction_nlm_handbook.py:1057-1190`; `extract_ontology_handbook.py:268-362`): Deterministic cleanup strips LaTeX -> Unicode, removes `[1]` NotebookLM citations, normalizes heading depth, and drops conversational intros/outros/emojis.

### Stage 2: Manifest Preparation & SSOT Synchronization (`narration_pipeline/prepare_manifest.py`)
1. **Dynamic Google Docs SSOT Mirroring**:
   - 🟢 CONFIRMED (`refraction_handbook/narration_pipeline/prepare_manifest.py:65-89,236-300`): Regex-parses Google Doc IDs and `--tab` args from 4 local `.agents/skills/*/SKILL.md` files (`universal-antipattern-style-guide`, `elementar-telling`, `veritassium-telling`, `teleprompter-telling`). Enforces 6-hour mtime TTL with 4-tier fallback: direct `gdocs readonly read` -> `agy` subprocess wrapper (`gemini-helium-low` -> `gemini-helium-medium`) -> existing cached `ssot/*.md` (>1KB) -> hardcoded brain scratch / local mirror.
2. **Manifest & Unit Chunking**:
   - 🟢 CONFIRMED (`prepare_manifest.py:303-466`): Dynamically imports `extract_*_nlm_handbook.py` via `importlib`, maps cached tasks into 5-Act narrative metadata, writes raw unit bodies to `src/{unit_id}.md`, and emits `manifest.json` linking `prev_unit_id`/`next_unit_id` and stage paths.

### Stage 3: 4-Stage Editorial & Teleprompter Pipeline (`narration_pipeline/main.py` & `quota_and_cache.py`)
1. **Sequential Per-Unit Pipeline (`bp -> s1 -> s2 -> s3 -> audit`)**:
   - 🟢 CONFIRMED (`refraction_handbook/narration_pipeline/main.py:520-949`):
     - **P1 (`bp`, `gemini-4-neon-medium`)**: Generates micro-blueprint (`blueprints/{unit_id}_bp.md`, >=1,500 B) with 1–3 `search_web` checks, errata, Dual-Helix strands, NER map, and slide hooks. (Alternate legacy `wf_phase1_blueprints.py` generates chapter-level blueprints sliced on `### UNIT:` into `bp_slices/`.)
     - **P2 (`s1`, `gemini-4-neon-high`)**: `cresmo-gap-filler` + `cresmo-expander` expansion (target `1.20x–1.55x`, floor `max(1600w, 1.05x)`), continuous prose + trailing `### Extra Info` + 1 auto-repair turn (`model_fix`) on short/missing numbers or acronyms.
     - **P3 (`s2`, `gemini-4-neon-high`)**: `elementar-telling` + `veritassium-telling` Dual-Helix restructuring (target `0.95x–1.15x`, floor `max(1600w, 0.88x)`), Polite Written Conversational PT-BR, Cold Open/Coda/sliding seams + 1 auto-repair turn.
     - **P4 (`s3`, `gemini-4-neon-medium`)**: `teleprompter-telling` Modo 0 Neutro PT-BR oralization (target `1.05x–1.30x`, floor `max(1600w, 0.95x)`), folds `Extra Info` inline, enforces 3-beat acoustic heading boundaries & TTS hygiene + 1 auto-repair turn (`errs > 6` or `miss_a >= 3`).
2. **Quota Resilience, Content-Hashed Caching & Brain Recovery**:
   - 🟢 CONFIRMED (`refraction_handbook/narration_pipeline/quota_and_cache.py:21-525`): Parses `agy usage` ANSI output, classifies errors (`quota`/`transient`/`fatal`), manages bucket exhaustion + fallback chains + global cooldown + sleep-until-reset, and gates stages via SHA-256 `StageCache` (`strict`/`relaxed`/`off`) with atomic `os.replace` and legacy disk-output adoption.
   - 🟢 CONFIRMED (`main.py:260-282`): Scans `~/.gemini/antigravity/brain/<conv_id>` to recover misplaced `.md` outputs when autonomous `agy` writes to brain scratch.
3. **Deterministic TTS Audit & Chapter Assembly (`assemble_and_audit.py`)**:
   - 🟢 CONFIRMED (`assemble_and_audit.py:23-231`): Audits 20+ regex rule classes (banned chars, URLs, emojis, abbreviations, units, ISO dates, Roman numerals, ASR fillers, white-label leaks, antitheses, clichés, banned metaphors, translationese, duplicate words, stage directions, `Extra Info` leaks, ratios), paragraph cap (<=125w), heading length/punctuation, and source number/acronym retention. Concatenates chapter teleprompters and rebuilds `00_INDEX.md`.
   - 🟢 CONFIRMED (`assemble_and_audit.py:23-66` vs `main.py:80-104` vs `wf_run_chapter.py:60-150`): **Duplication Drift** — TTS hygiene checks are copy-pasted across 3 files, with `main.py` and `wf_run_chapter.py` missing 12+ rules present in `assemble_and_audit.py`.

---

## 4. Deterministic vs. LLM Inference vs. Hardcoded Prompts (Separation Inventory)

| Layer | Confirmed Responsibilities (`file:line`) | Refactoring Target |
| :--- | :--- | :--- |
| **Deterministic Core (Generic)** | YouTube `json3`/`vtt` parsing & 429 cooldown (`extract_refraction_handbook.py:65-476`); L2–L5 tree walker, balanced batching, drift validators, leaf-coverage audit (`extract_refraction_nlm_handbook.py:326-783,1515-1523`); LaTeX->Unicode & `[1]` citation cleaner (`extract_refraction_nlm_handbook.py:1057-1190`, `extract_ontology_handbook.py:268-362`); PIL scan preprocessing & Tesseract TSV triage (`ocr/ocr_pdfs.py:41-289`); screenshot header-strip OCR & outlier guard (`reconstruct_csm.py:41-423`); `agy usage` parser, `QuotaManager`, SHA-256 `StageCache` (`quota_and_cache.py:21-525`); 20+ regex TTS/style auditor & chapter assembler (`assemble_and_audit.py:23-231`); `SKILL.md` Doc-ID parser & 6h SSOT cache (`prepare_manifest.py:52-89,236-300`). | Pure Domain Services, Value Objects, Specifications & Shared Infrastructure Adapters (0 LLM calls, 100% unit/mutation testable). |
| **LLM Inference (Transport)** | `nlm` CLI (`chat configure`, `query notebook`) (`extract_refraction_nlm_handbook.py:786-828,1243-1332`); `google.genai` Vision (`gemini-3.5-flash-lite`) (`ocr/gemini_vision_ocr.py:108-144`); `agy` CLI subprocess (`--output-format json --mode auto`, >90KB prompt spill) (`main.py:285-514`, `prepare_manifest.py:168-233`); IDE `run_workflow` `agent()` (`wf_phase1_blueprints.py:137-143`, `wf_run_chapter.py:255-517`). | Strict Hexagonal Ports (`LlmSynthesisPort`, `VisionOcrPort`, `KnowledgeNotebookPort`, `AgenticRunnerPort`) with pluggable Adapters behind ACLs. |
| **Hardcoded Prompts** | Layer-1 `SYSTEM_PROMPT` (~6.8k chars) + Layer-2 `PROMPT_TEMPLATE` + 10 conditional refraction mode addenda (`extract_refraction_nlm_handbook.py:281-323,858-913`); 5 strabismus mode addenda (`extract_strabismus_nlm_handbook.py:238-282,693-717`); Gen-1 PT-BR treatise prompts (`extract_ontology_handbook.py:42-71`, `extract_software_platform_ai_handbook.py:46-75`); 3 multilingual OCR prompts (`ocr/gemini_vision_ocr.py:28-55`); 4 narration stage prompts (BP/S1/S2/S3) + auto-repair prompts (`main.py:549-930`, `wf_*.py:82-510`); `agy` `gdocs` bash prompt (`prepare_manifest.py:194-197`). | Externalize 100% into declarative `PromptCatalog` (`prompts.json` + `system.md`/`user.md` + Mustache `{{vars}}`) + Langfuse versioning. |
| **Topic-Specific Rules** | Hardcoded `NB_ID`s (4 notebooks), absolute workspace paths, `CHAPTER_META` / `GLOBAL_SPINE` / `SSOT_MAP` / `ACTS` (16 Refraction chapters, 15 Strabismus chapters, 6 Ontology chapters, 18 Software/AI chapters), `CUSTOM_LEAF_SLICES`, `HBO_ATROPINE_LEAVES`, `NUMERIC_TABLE_GROUPS`, `SURGICAL_CLINICAL_RE`, `DOSAGE_TABLE_GROUPS`, medical-term exemptions ("cirurgia"/"operar o olho"), Gaucho PT-BR oral texture, CSM page bounds (`1..568`). | Declarative per-book `HandbookSpec` YAML/JSON config profiles (`config/handbooks/<book_id>.yaml`) loaded via Pydantic V2 validation. |

---

## 5. Implicit I/O Contracts & External Tool Couplings

### 5.1 Implicit Disk Schemas (Regression Anchors for Phase 2)

| Artifact Path | Schema Summary | Source Confirmation |
| :--- | :--- | :--- |
| `.cache/<video_id>.json` | `{ok: bool, video_id, title, url, duration: int\|float\|null, lang, source_kind: "subtitles"\|"automatic_captions"\|"seeded_md"\|null, body: str, seeded?: bool}` | 🟢 CONFIRMED (`extract_refraction_handbook.py:429-439`, sampled `.cache/-720Mg35lSI.json`) |
| `handbook/.cache/<task_id>.json` (Gen-2/3) | `{ok: bool, task_id: str, leaf_depth: 2..5, slice_mode?: str, leaves: list[str], body: str, seeded?: bool}` (`leaves` is exact cache-invalidation key) | 🟢 CONFIRMED (`extract_refraction_nlm_handbook.py:1254,1292-1304`, sampled `10_1.json`) |
| `.cache/<X_Y>.json` (Gen-1) | `{ok: true, prefix: "X.Y", topic: str, body: str, seeded?: true}` | 🟢 CONFIRMED (`extract_ontology_handbook.py:450-457`, `extract_software_platform_ai_handbook.py:510-517`) |
| `indice-*.json` / `mind_maps/mm_*.json` | Recursive tree `{name: str, children?: list[Node]}` (note: `mm_01.json` has data anomaly: MLOps child under Cap. 01 Servers) | 🟢 CONFIRMED (`extract_refraction_nlm_handbook.py:684-690`, `SPA:mind_maps/mm_01.json:1-15`) |
| `ocr/.ocr_cache/<stem>/page_XXXX.{txt,meta.json,vision.txt}` | `.meta.json`: `{status: "clean"\|"needs_vision"\|"blank_or_image", reasons: list[str], word_count: int, mean_conf: float, low_conf_count: int, low_conf_ratio: float}` | 🟢 CONFIRMED (`ocr/ocr_pdfs.py:132-222`, sampled `Landolt-1886.../page_0001.meta.json`) |
| `ocr/needs_vision.json` | `{summaries: [{pdf, total_pages, counts: {clean, needs_vision, blank_or_image}}], total_needs_vision: int, pages: [{pdf, page, status, reasons, word_count, mean_conf, ...}]}` | 🟢 CONFIRMED (`ocr/ocr_pdfs.py:318-329`, sampled `ocr/needs_vision.json`) |
| `strabismus/csm_manifest.json` | `{total_images, total_txts, arabic_unique_from_images, arabic_missing_count, duplicate_arabic_pages, orphan_txts, pages}` + `.csm_header_cache.json` (`{img: header_text}`) | 🟢 CONFIRMED (`reconstruct_csm.py:35-39,396-416`) |
| `narration_pipeline/manifest.json` | `{title, global_spine, ssot_map, acts: list[Act], paths: dict, total_chapters, total_units, total_words, chapters: list[{..., units: list[UnitRec]}]}`; `UnitRec` carries `id, task_id, slice_mode, leaf_depth, leaves, boundary flags (is_first/last_in_chapter/act), words, src/s1/s2/s3_path, prev/next_unit_id` | 🟢 CONFIRMED (`prepare_manifest.py:368-466`, sampled `manifest.json:1-120`) |
| `narration_pipeline/.cache/{unit_id}__{stage}.json` | `{unit_id, stage: "bp"\|"s1"\|"s2"\|"s3"\|"audit", input_hash: sha256, output_path, output_hash: sha256, output_bytes, words, model_used, conversation_id, tokens, quality_ok, metrics: dict, updated_at}` | 🟢 CONFIRMED (`quota_and_cache.py:431-467`, sampled `ch01_u01_1_1_1__b1__*.json`) |
| `narration_pipeline/logs/audit_*.json` | `{target, src_words, words, ratio, headings, avg_words_per_heading, paragraphs, avg_para_words, max_para_words, total_issues, counts: dict, missing_nums_count, missing_nums_sample, missing_acronyms, issues: [{kind, line, text}]}` | 🟢 CONFIRMED (`assemble_and_audit.py:213-231`, sampled `audit_ch01_u01_1_1_1__b1.json`) |
| `narration_pipeline/stage1..3/{unit_id}.md` & `blueprints/` | S1: continuous prose + `### Extra Info`; S2: Dual-Helix narrative + `### Extra Info`; S3: 100% TTS-safe spoken PT-BR (no markdown emphasis, no `Extra Info`, `##`/`###` slide headings only) | 🟢 CONFIRMED (`main.py:617-900`, sampled `ch01_u01_1_1_1__b1.md` across stages) |

### 5.2 External Tool, Skill, Google Docs SSOT & Env Var Couplings (Transversal Audit)

| External Dependency | Static References (`file:line`) | Existing Adapter/ACL in `src/`? | Fragility / Side Effects |
| :--- | :--- | :--- | :--- |
| **Google Docs SSOT (4 docs)** | `.agents/skills/universal-antipattern-style-guide/SKILL.md:8-15` (`1jGIsvA8Vt4ddFNmyPxPxJNDDM33MjCD5mzIwnu3tN18`, `--tab t.0`); `teleprompter-telling/SKILL.md:8-20` (`1y7D2RaQCeOYw0UqoVE71uongQ8CG4N841aF6JI3I_V4`); `elementar-telling/SKILL.md:8-20` (`1RVybDkeEr0Y_QOS5WctaA9xfjuikZS0S0aduPZlZBlo`); `veritassium-telling/SKILL.md:7-19` (`1M5dC_9We_AuGrUpKZIwzMZsDx8qSESMdW9ruMgSBN8I`) | **YES** — `GDocsCliDocFetcher` + `GDocSyncCache` + `SkillDocumentLoader` (`src/cresmo/infrastructure/adapters/prompts/gdoc_sync.py:44-191`, `skill_loader.py:54-181`) | Playgrounds re-implement `SKILL.md` regex + shell out to `gdocs` / `agy` + hardcode ephemeral brain fallback `/home/stangler/.gemini/antigravity/brain/34b3db18-.../scratch/ssot` (`prepare_manifest.py:47`). |
| **Local Skills (`.agents/skills/cresmo-*`)** | `cresmo-gap-filler`, `cresmo-expander`, `cresmo-style-guide` referenced in `main.py:641-643`, `wf_run_chapter.py:221-223` | **YES** — `SkillDocumentLoader` recursively resolves `../<skill>/SKILL.md` + GDocs (`skill_loader.py:105-138`) | Playgrounds pass raw file paths to `agy` prompts instead of injecting resolved content via `PromptCatalog`. |
| **NotebookLM (`nlm` CLI + Private RPC)** | `extract_*_nlm_handbook.py`, `extract_ontology_handbook.py`, `extract_software_platform_ai_handbook.py` (`nlm query notebook`, `nlm chat configure`, `nlm usage --json`) | **NO** (0 hits in `src/` or `tools/`) | Mutates remote notebook chat settings; invokes `nlm` venv Python to call undocumented private RPC `c._call_rpc(c.RPC_GET_USAGE, ...)`; active `nlm usage --json` schema drift between `ONT` and `SPA`. Zero MCP calls in playgrounds. |
| **Antigravity CLI (`agy`) & IDE `run_workflow`** | `narration_pipeline/main.py:285-350`, `prepare_manifest.py:197-218`, `quota_and_cache.py:102-109`, `wf_*.py` | **NO** (0 hits in `src/`) | Relies on `--dangerously-skip-permissions`, ANSI scraping of `agy usage`, >90KB prompt spill files, and brain-dir recovery scans (`~/.gemini/antigravity/brain/<conv_id>`). |
| **Gemini API (`google-genai`)** | `ocr/gemini_vision_ocr.py:19-20,60-77,108-144` (`gemini-3.5-flash-lite`) | **YES** — `GeminiApiCredentialPool`, `GeminiLlmSynthesisAdapter`, `gemini_common.py` | Playgrounds manually parse `<REPO_ROOT>/.env` for `CRESMO_LLM_PROVIDERS__GEMINI_API__API_KEYS` / `GEMINI_API_KEY` instead of reusing `GeminiApiCredentialPool`. |
| **Gemini Web (`gemini_web`, Playwright)** | Zero usage in the 5 playgrounds (only in `src/cresmo/`) | **YES** — `GeminiWebLlmSynthesisAdapter`, `GeminiWebBrowserSession`, `gemini_web_profile/` | Ready for shared reuse if promoted to `shared_kernel`. |
| **Ollama / Langfuse / OTel / Prometheus** | Zero usage in the 5 playgrounds | **YES** — Full adapters in `src/cresmo/infrastructure/adapters/` | Ready for shared reuse once decoupled from `CRESMO_` prefix & `cresmo` VOs. |
| **Tesseract / Poppler (`pdfinfo`, `pdftoppm`)** | `ocr/ocr_pdfs.py:21-23,43,160,195`, `strabismus/reconstruct_csm.py:133` | **NO** (0 hits in `src/`) | Hardcodes ephemeral `TESSDATA_DIR` in `/home/stangler/.gemini/antigravity/brain/40c44314-.../scratch/tessdata_best`; sets `OMP_THREAD_LIMIT=1`. |
| **YouTube (`yt-dlp`, `httpx`)** | `extract_refraction_handbook.py:37-38` | **YES** — `src/cresmo/infrastructure/adapters/media/` (`NativeMediaIngestionAdapter`) | Duplicated subtitle/429 logic outside `src/cresmo/`. |
| **VoiceStudio TTS** | Mentioned in `teleprompter-telling/SKILL.md:4,20` | **NO** (0 hits in `src/`) | Downstream audio generation not yet wired into Python runtime. |

**Environment Variables Summary**:
- 🟢 CONFIRMED: Only `ocr/gemini_vision_ocr.py:60-77` reads env vars (`GEMINI_API_KEY`, `CRESMO_LLM_PROVIDERS__GEMINI_API__API_KEYS` + manual `.env` parsing). All other 20 playground scripts read **zero** custom env vars, relying on `PATH`, `HOME`, ambient CLI auth (`nlm`, `agy`, `gdocs`), and hardcoded absolute `/home/stangler/...` paths.
- 🟢 CONFIRMED (`src/cresmo/infrastructure/config/settings.py:36-65`): Production config uses `CRESMO_<SECTION>__<SUBSECTION>__<FIELD>`. (`CONTEXT-MAP.md:13` references a non-existent `src/config.py` — `DROP_LEGACY` doc drift.)

---

## 6. Reuse Matrix vs. `src/cresmo/` & `src/shared_kernel/` (DRY)

### 6.1 Unified Comparative Matrix

*(Legend — 6 closed DRY labels: `REUSE_SHARED` | `PROMOTE_TO_SHARED` | `EXTEND_PORT` | `NEW_IN_HANDBOOK` | `EXTERNALIZE_TO_CONFIG` | `DROP_LEGACY`)*

| Capability / Block | `refraction_handbook` | `strabismus_handbook` | `strabismus` | `ontology_handbook` | `software_platform_ai` | Exists in `src/cresmo/` or `shared_kernel/`? | DRY Action |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **Principal / Security (`AuthenticatedUser`)** | — | — | — | — | — | **YES** (`src/shared_kernel/security.py`) | `REUSE_SHARED` |
| **Mutation Quality Gate (`run_mutation_gate.py`)** | — | — | — | — | — | **YES** (`tools/quality/run_mutation_gate.py:49` supports `shared_kernel`) | `REUSE_SHARED` |
| **LLM Synthesis Ports & Adapters (`Gemini`, `GeminiWeb`, `Ollama`, `Fallback`, `GeminiApiCredentialPool`)** | Direct `google.genai` in OCR | — | Direct `google.genai` in OCR | — | — | **YES** (`src/cresmo/application/ports/llm_synthesis_port.py`, `adapters/llm_providers/`, `adapters/llm_synthesis/`) | `PROMOTE_TO_SHARED` |
| **Google Docs SSOT Sync + Recursive `.agents/skills/` Loader** | Re-implemented (`prepare_manifest.py`) | Re-implemented (`prepare_manifest.py`) | — | — | — | **YES** (`src/cresmo/infrastructure/adapters/prompts/gdoc_sync.py`, `skill_loader.py`) | `PROMOTE_TO_SHARED` |
| **Prompt Catalog + Mustache Renderer + Langfuse Provider** | Hardcoded f-strings | Hardcoded f-strings | Hardcoded strings | Hardcoded f-string | Hardcoded f-string | **YES** (`adapters/prompts/catalog.py`, `template_renderer.py`, `langfuse_provider.py`) — coupled to `PromptKey` | `PROMOTE_TO_SHARED` (engine) + `EXTERNALIZE_TO_CONFIG` (prompts) |
| **Telemetry, Metrics, Structlog & LGPD Anonymizer** | Print/JSON logs | Print/JSON logs | Print logs | Print logs | Print logs | **YES** (`adapters/telemetry/`, `metrics/`, `anonymization/`, `logging_config.py`) | `PROMOTE_TO_SHARED` |
| **Atomic Checkpoints & Cooldown Store** | `StageCache` + `QuotaManager` | Ad-hoc `.cache/` | `.ocr_cache/`, `.csm_header_cache.json` | Ad-hoc `.cache/` | Ad-hoc `.cache/` | **YES (partial)** (`adapters/evals/json_checkpoint_store.py`) | `PROMOTE_TO_SHARED` + `EXTEND_PORT` (content-hash invalidation) |
| **JSON Parser, YAML Frontmatter, Atomic Write, Filename Sanitizer** | Ad-hoc regex/JSON | Ad-hoc regex/JSON | Ad-hoc JSON | Ad-hoc JSON | Ad-hoc JSON | **YES** (`services/json_parser.py`, `frontmatter.py`, `adapters/obsidian/utils.py`, `paths.py`) | `PROMOTE_TO_SHARED` |
| **YouTube Subtitle Ingestion (`yt-dlp`, `tlang=` filter, 429 cooldown)** | `extract_refraction_handbook.py` | — | — | — | — | **YES** (`src/cresmo/infrastructure/adapters/media/`) | `PROMOTE_TO_SHARED` (if shared) |
| **Multimodal Vision OCR (`LlmSynthesisPort` / `VisionOcrPort`)** | `ocr/gemini_vision_ocr.py` | — | `gemini_vision_ocr.py` | — | — | **PARTIAL** (`GeminiLlmSynthesisAdapter` is text-only) | `EXTEND_PORT` (or `NEW_IN_HANDBOOK`) |
| **NotebookLM Mining & Multi-Profile Quota (`nlm` / MCP)** | Gen-2/3 (`extract_*_nlm_handbook.py`) | Gen-2 + v0 | — | Gen-1 | Gen-1.5 | **NO** (0 hits in `src/`) | `EXTEND_PORT` / `NEW_IN_HANDBOOK` |
| **Hybrid PDF OCR + Tesseract TSV Triage (`ocr_pdfs.py`)** | Gen-3 (PIL crop+autocontrast) | — | Gen-2 (no PIL crop) | — | — | **NO** (0 hits in `src/`) | `NEW_IN_HANDBOOK` |
| **Screenshot Book Reconstructor (`reconstruct_csm.py`)** | — | — | Unique (`reconstruct_csm.py`) | — | — | **NO** (0 hits in `src/`) | `NEW_IN_HANDBOOK` |
| **Mind-Map Tree Slicer, Drift Validators & Leaf Coverage Auditor** | Gen-3 (`case`/`analogy`, balanced) | Gen-2 (basic) | — | Hardcoded list | `mm_*.json` loader | **NO** (0 hits in `src/`) | `NEW_IN_HANDBOOK` |
| **Narration Pipeline (`bp -> s1 -> s2 -> s3`) & `agy` Runner + `QuotaManager`** | Gen-3 (`main.py` + `quota_and_cache.py`) | Gen-2 (`main.py` w/o quota/cache) | — | Manual external outputs | Manual external outputs | **NO** (0 hits in `src/`) | `NEW_IN_HANDBOOK` |
| **Unified TTS Hygiene & Style Auditor + Chapter Assembler** | `assemble_and_audit.py` + duplicated in `main.py` | Near-clone (`0.996`) | — | — | — | **NO** (only prose syntax guard in `cresmo`) | `NEW_IN_HANDBOOK` |
| **LaTeX-to-Unicode & `[1]` Citation Cleaner** | `extract_*_nlm_handbook.py` | Both extractors | — | `extract_ontology_handbook.py` | `extract_software_platform_ai_handbook.py` | **NO** (0 hits in `src/`) | `NEW_IN_HANDBOOK` |
| **Domain Taxonomies (`CHAPTER_META`, `ACTS`, `SSOT_MAP`, `CUSTOM_LEAF_SLICES`, `NB_ID`, Prompts)** | Hardcoded in `.py` | Hardcoded in `.py` | Hardcoded in `.py` | Hardcoded in `.py` | Partially split (`mm_*.json`) | **NO** | `EXTERNALIZE_TO_CONFIG` |
| **Legacy Prototypes & Ephemeral Hacks (`wf_*.py`, `extract_strabismus_handbook.py`, brain scratch paths, `CONTEXT-MAP.md` `src/config.py`)** | `wf_*.py`, hardcoded brain paths | `wf_*.py`, v0 extractor, brain paths | Hardcoded `tessdata_best` brain path | Unused `mind_map.json` | Broken `nlm usage` schema | `CONTEXT-MAP.md:13` stale ref | `DROP_LEGACY` |

### 6.2 `src/cresmo/` Infrastructure Couplings Blocking Clean Reuse (Must Promote to `src/shared_kernel/` First)

🟢 CONFIRMED (Agent 4 audit): Direct imports from `src/handbook/` into `src/cresmo/` are **strictly forbidden** (violates Modular Monolith Bounded Context isolation). Five concrete couplings inside `src/cresmo/` must be decoupled during promotion to `src/shared_kernel/`:
1. **LLM Ports & Adapters -> Cresmo VOs/Exceptions/Config**: `LlmSynthesisPort`, `GeminiApiCredentialPool`, `GeminiLlmSynthesisAdapter`, `GeminiWebLlmSynthesisAdapter`, and `OllamaLlmSynthesisAdapter` import `cresmo.domain.value_objects.ChatPrompt`, `cresmo.domain.exceptions.*`, `cresmo.application.ports.TelemetryPort`, and `cresmo.infrastructure.config.*` (`gemini_pool.py:31-32`, `gemini_synthesis.py:23-39`, `llm_providers.py:34` hardcodes `~/.cache/cresmo/gemini_web_profile`).
2. **Prompt Engine -> Closed `PromptKey` Enum & `"cresmo-"` Prefix**: `PromptCatalog`, `JsonPromptProvider`, `LangfusePromptProvider`, and `normalize_prompt_context` type-bind to Cresmo's 20-member `PromptKey` enum (`domain/value_objects/prompt.py:66-88`) and hardcode `_LANGFUSE_NAME_PREFIX = "cresmo-"` (`catalog.py:34`). Must be generalized to accept `str` / generic `PromptKeyProtocol` and configurable prefix/manifest path.
3. **Telemetry Port -> Cresmo Domain Entities**: `SessionTelemetrySpec` (`application/ports/telemetry.py:20-21,60-90`) imports `PipelineSessionId` and `UserIdentity` with YouTube/Cresmo fields (`channel_id`, `video_url`). Core `TelemetryPort` / `TelemetrySpan` must split from Cresmo-specific session mapper.
4. **Settings -> `CRESMO_` Env Prefix**: `CresmoSettings` (`config/settings.py:36-65`) locks all nested provider/observability settings under `CRESMO_*`. Shared `LlmProvidersSettings` & `ObservabilitySettings` need a shared prefix policy (e.g., `PES_*` with backward-compatible `CRESMO_*` alias).
5. **Judge Decorators -> Cresmo Prose Guards**: `MechanicalPreflightLlmJudgeDecorator` (`llm_judge/preflight_decorator.py:12-15`) and `TypeSafeLlmJudgeAdapter` (`typesafe_judge.py:198-242`) embed Cresmo stage registry and rubrics; only the generic runner/adapters should be promoted.

---

## 7. Preliminary ACL & Ports Boundary

Strict Cognitive Isolation (`legacy -> understanding -> ADR`; zero legacy code copied into clean Domain/Application layers):

```mermaid
flowchart LR
    subgraph SharedKernel["src/shared_kernel/ (Promoted DRY Core)"]
        SK_LLM["LlmSynthesisPort + GeminiPool/GeminiWeb/Ollama"]
        SK_PROMPT["PromptCatalog (generic) + GDocSyncCache + SkillDocumentLoader"]
        SK_OBS["TelemetryPort + MetricsPort + AnonymizerPort"]
        SK_CHK["CheckpointStorePort + AtomicIO"]
    end

    subgraph HandbookDomain["src/handbook/domain/ (Pure Python, Zero I/O)"]
        HD_SPEC["HandbookSpec / Act / Chapter / MindMapNode VOs"]
        HD_SLICE["TreeSlicer & DriftValidator & LeafCoverageService"]
        HD_CLEAN["ProseSanitizer (LaTeX->Unicode, CitationStripper)"]
        HD_AUDIT["TtsHygieneSpecification & CoverageAuditor"]
    end

    subgraph HandbookApp["src/handbook/application/ (Use Cases & Ports)"]
        HA_PORTS["KnowledgeNotebookPort | DocumentOcrPort | AgenticRunnerPort | StageCachePort | HandbookRepoPort"]
        HA_UC["ExtractHandbookUC | RunOcrTriageUC | PrepareManifestUC | RunNarrationPipelineUC | AssembleAuditUC"]
    end

    subgraph HandbookInfra["src/handbook/infrastructure/ (ACLs & Adapters)"]
        HI_NLM["NlmCliOrMcpAdapter (ACL)"]
        HI_OCR["HybridTesseractVisionOcrAdapter (ACL)"]
        HI_AGY["AgyCliRunnerAdapter / DirectLlmAdapter (ACL)"]
        HI_FS["FilesystemManifest & StageCacheAdapter"]
        HI_CFG["YAML/JSON Book Profiles (refraction, strabismus, ontology, software_ai)"]
    end

    HandbookApp --> HandbookDomain
    HandbookApp --> SharedKernel
    HandbookInfra --> HandbookApp
    HandbookInfra --> SharedKernel
```

### Preliminary Port Contracts

| Port (ABC) | Location | Responsibility | Candidate Adapters (ACL) |
| :--- | :--- | :--- | :--- |
| `LlmSynthesisPort` | `src/shared_kernel/` | Multi-turn chat completion + optional multimodal image input (`EXTEND_PORT`) | `GeminiLlmSynthesisAdapter` (with `GeminiApiCredentialPool`), `GeminiWebLlmSynthesisAdapter`, `OllamaLlmSynthesisAdapter`, `FallbackLlmSynthesisAdapter` |
| `PromptProviderPort` + `SkillDocumentLoader` | `src/shared_kernel/` | Declarative prompt rendering (`system.md`/`user.md`), `.agents/skills/` recursion, Google Docs SSOT TTL sync | `JsonPromptProvider`, `LangfusePromptProvider`, `GDocsCliDocFetcher` + `GDocSyncCache` |
| `KnowledgeNotebookPort` | `src/handbook/application/ports/` | Configure Layer-1 notebook instructions, query notebook with isolated conversation, inspect multi-profile quota windows | `NlmCliAdapter` (replacing raw private RPC or wrapping `gemini-notebook-mcp`) |
| `DocumentOcrPort` | `src/handbook/application/ports/` | Render PDF pages, run deterministic Tesseract TSV triage (`clean`/`needs_vision`/`blank_or_image`), escalate triaged pages to Vision LLM | `HybridTesseractVisionOcrAdapter` (Poppler + PIL + Tesseract + `LlmSynthesisPort` multimodal) |
| `AgenticRunnerPort` | `src/handbook/application/ports/` | Execute tool-enabled editorial stage turns (`bp`/`s1`/`s2`/`s3`/`fix`) with quota policy, fallback chain & structured result | `AgyCliRunnerAdapter` (wrapping `agy` CLI + `QuotaManager`) OR `DirectLlmStageAdapter` (wrapping `LlmSynthesisPort` + `SearchPort`) |
| `StageCachePort` | `src/handbook/application/ports/` | Content-hashed (`sha256`) stage caching (`strict`/`relaxed`/`off`), atomic persistence, legacy disk adoption | `JsonStageCacheAdapter` (generalized from `StageCache` + `JsonCalibrationCheckpointStore`) |
| `HandbookConfigRepositoryPort` | `src/handbook/application/ports/` | Load declarative `HandbookSpec` (acts, chapters, SSOT map, custom slices, task-mode rules, dialect rules) | `YamlHandbookSpecAdapter` (replaces all hardcoded Python `CHAPTER_META` / `ACTS` dicts) |

---

## 8. Open 🔴 GAPs for Lead Architect (Decisions Required Before Phase 1 ADR)

1. **Shared Kernel Promotion Boundary**: Approve promoting `ChatPrompt`, `LlmSynthesisPort`, `GeminiApiCredentialPool`, `Gemini`/`GeminiWeb`/`Ollama` adapters, `GDocSyncCache` + `SkillDocumentLoader`, generic `PromptCatalog`, `JsonCalibrationCheckpointStore`, and core `TelemetryPort`/`MetricsPort` from `src/cresmo/` into `src/shared_kernel/` (keeping Cresmo-specific `PromptKey`, `VaultRepositoryPort`, and media ingestion inside `src/cresmo/`)?
2. **Env Prefix Governance**: Should shared provider/observability settings adopt a shared prefix (e.g., `PES_LLM_PROVIDERS__*`) with backward-compatible fallback to `CRESMO_LLM_PROVIDERS__*` so `cresmo` and `handbook` share `.env` keys without duplication?
3. **Narration Runtime Backend (`agy` CLI vs. Direct `LlmSynthesisPort`)**: Should production `src/handbook/` narration stages (`bp -> s1 -> s2 -> s3`) keep `agy` CLI subprocess (`AgyCliRunnerAdapter` for autonomous `search_web`/`read_file`/`write_file`), migrate to direct `LlmSynthesisPort` (`google-genai`/`gemini_web`/`ollama`), or support both via `AgenticRunnerPort`?
4. **Blueprint Granularity**: Standardize on **per-unit micro-blueprints** (`main.py` pattern), **chapter-level blueprints with `bp_slices/`** (`wf_phase1_blueprints.py` pattern for cross-unit NER anti-repetition), or a two-level hierarchy?
5. **NotebookLM Integration & Quota Protocol**: Formalize a `KnowledgeNotebookPort` wrapping `nlm` CLI (replacing the fragile private `notebooklm_tools` `RPC_GET_USAGE` bypass and unifying the `ONT` vs `SPA` `nlm usage --json` schema drift), or migrate to `gemini-notebook-mcp`? Also confirm Gen-2/3 two-layer extraction (`nlm chat configure` + recursive L2–L5 slicer) as the sole extraction standard (deprecating Gen-1 `ONT`/`SPA` single-layer extractors).
6. **Multimodal OCR & Asset Packaging**: Should `LlmSynthesisPort` be extended for image inputs (`EXTEND_PORT`) or use a dedicated `DocumentOcrPort` (`NEW_IN_HANDBOOK`)? Where should `tessdata_best` live in production config (replacing ephemeral brain scratch `40c44314-...`)? Should `reconstruct_csm.py` be promoted into a generic screenshot-book reconstructor or archived as a one-off CSM utility?
7. **SSOT Cache Invalidation & TTS Audit Unification**: Should `StageCache` hash `ssot/*.md` and `SKILL.md` inputs (strict invalidation on style-guide edits) or intentionally exclude them? Confirm unifying `main.py` S3 auto-repair with the full 20+ rulebank in `assemble_and_audit.py`.
8. **Backward Compatibility & Legacy Deprecation**: Must `src/handbook/` read existing `handbook/.cache/*.json` (417 Refraction + 147 Strabismus + 97 Software/AI + 18 Ontology files) and `.ocr_cache/` for zero-cost migration? Confirm archiving legacy `extract_strabismus_handbook.py` (missing `mind_map.json`), `wf_*.py`, and `strabismus_v0/v1/v3`, and registering `src/handbook` + CLI entrypoint (`handbook`) in `pyproject.toml`.
9. **Upstream Media Ingestion & Downstream VoiceStudio Scope**: Should YouTube transcript extraction (`extract_refraction_handbook.py`) delegate to `src/cresmo/infrastructure/adapters/media/` (or a promoted shared media adapter)? Is VoiceStudio TTS inside `src/handbook/` runtime scope or kept IDE/MCP-only?
10. **Data Integrity Fix**: Confirm whether `"Práticas de MLOps em Produção"` inside `software_platform_ai_handbook/mind_maps/mm_01.json` (Cap. 01 Servers) is a misfiled mind-map node requiring cleanup before migration.

---

## 9. Phase 0 Angiography Checklist

- [x] Legacy code boundary mapped and documented across all 5 playgrounds, `src/cresmo/`, `src/shared_kernel/`, `.agents/skills/`, and `tools/`?
- [x] Deterministic Scout script + 5 parallel Discovery subagents (Scout + Archaeologist + Detective) executed?
- [x] Extracted business rules, implicit schemas, and external couplings written with epistemic stamps (`🟢`/`🟡`/`🔴`) without copying legacy code?
- [x] Discovery note saved under `docs/legacy_discovery/DISCO-002-handbooks.md`?
- [x] Zero legacy functions, variables, or structures copied into clean packages?
