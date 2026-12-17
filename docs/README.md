# CreatorFlow Studio — Documentation Package

**Document set version:** 0.3.0 (2026-12-15) · **Status:** engineering specification (no application code changed by this revision)
**Supersedes:** v0.1 (`docs/*.md` of 2026-12-14) and v0.2 (`CreatorFlow_Studio_Docs_v0.2/`). Both are preserved unchanged under [`archive/`](archive/).
**Evidence base:** `C-flow@fece656` (backend), `short_distribution@b983604` (legacy automation), `Creator_Flow_Studio@003991c` (docs), and official platform documentation retrieved 2026-12-15 (see [PLATFORM_CAPABILITY_MATRIX.md](PLATFORM_CAPABILITY_MATRIX.md)).

## How to read this package
Facts are tagged: **[V]** verified against source code or an official document; **[P]** planned/specified, not implemented; **[A]** assumption needing confirmation (collected in [DECISIONS_AND_OPEN_QUESTIONS.md](DECISIONS_AND_OPEN_QUESTIONS.md)).
Each topic has ONE owning document; other documents link to it rather than restating it (ownership table below). If two documents disagree, the owner wins and the other is a bug.

| Area | Owning document | Also read |
|---|---|---|
| Why / who / scope | [PRODUCT_VISION](PRODUCT_VISION.md), [PRD](PRD.md) | |
| Numbered requirements (FR/NFR) | [PRODUCT_REQUIREMENTS](PRODUCT_REQUIREMENTS.md) | [SRS](SRS.md) (system view) |
| System & backend structure, **workflow list** | [SYSTEM_ARCHITECTURE](SYSTEM_ARCHITECTURE.md), [BACKEND_ARCHITECTURE](BACKEND_ARCHITECTURE.md) | |
| Shared editing engine | [CORE_EDITING_ENGINE](CORE_EDITING_ENGINE.md) | |
| Timeline / EDL (the source of truth) | [EDIT_TIMELINE_AND_EDL](EDIT_TIMELINE_AND_EDL.md) | [schemas/](../schemas/) |
| Media, analysis, assets | [MEDIA_ASSET_ARCHITECTURE](MEDIA_ASSET_ARCHITECTURE.md) | |
| The four systems | [VIDEO_PRODUCTION_ENGINE](VIDEO_PRODUCTION_ENGINE.md), [REFERENCE_BASED_EDITING](REFERENCE_BASED_EDITING.md), [INTELLIGENT_CLIPPING](INTELLIGENT_CLIPPING.md), [CHANNEL_INTELLIGENCE](CHANNEL_INTELLIGENCE.md) | [STYLE_PROFILE_SPECIFICATION](STYLE_PROFILE_SPECIFICATION.md) |
| AI providers | [AI_PROVIDER_ARCHITECTURE](AI_PROVIDER_ARCHITECTURE.md) | |
| Database | [DATABASE](DATABASE.md) (design), [DATA_DICTIONARY](DATA_DICTIONARY.md) (generated, validated) | |
| Typed contracts | [DATA_CONTRACTS](DATA_CONTRACTS.md) | `data-contracts/`, `schemas/` |
| HTTP API | [API_SPECIFICATION](API_SPECIFICATION.md) | |
| OAuth / platforms / publishing | [OAUTH_AND_DEVELOPER_APP_SETUP](OAUTH_AND_DEVELOPER_APP_SETUP.md), [PLATFORM_CAPABILITY_MATRIX](PLATFORM_CAPABILITY_MATRIX.md), [PUBLISHING_AND_SCHEDULING](PUBLISHING_AND_SCHEDULING.md) | |
| Security, privacy, storage, automation | [SECURITY_AND_PRIVACY](SECURITY_AND_PRIVACY.md), [STORAGE_AND_BACKUP](STORAGE_AND_BACKUP.md), [AUTOMATION_POLICIES](AUTOMATION_POLICIES.md) | |
| Legacy, migration, tests, roadmap | [LEGACY_INTEGRATION](LEGACY_INTEGRATION.md), [MIGRATION_PLAN](MIGRATION_PLAN.md), [TESTING_STRATEGY](TESTING_STRATEGY.md), [IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md) | |
| Decisions & open questions | [DECISIONS_AND_OPEN_QUESTIONS](DECISIONS_AND_OPEN_QUESTIONS.md) | |
| **Audit report (Part 17)** | [AUDIT_REPORT](AUDIT_REPORT.md) | start here if you only read one file |

## Implementation status (what is real)
| Area | State |
|---|---|
| Job engine, auth, storage (C-flow baseline) | **Built, tested** (99 tests) |
| **Core Editing Engine** — typed timeline, FFmpeg renderer, 13-check QC, planners | **Built, tested** with real FFmpeg for the supported feature set ([CORE_EDITING_ENGINE](CORE_EDITING_ENGINE.md) §2 lists what is *not* supported) |
| **Intelligent clipping** (analyze → plan → review → render) | **Vertical slice built and tested end-to-end**; layouts split/blur, B-roll, speaker-aware framing missing; ranking quality on real footage **unmeasured** |
| **Reference-based editing** (analysis → draft profile → versions → apply) | **Vertical slice built and tested**; fidelity to real references **unmeasured**; music/ducking/zoom-intensity detection absent |
| Binding to backend (4 workflows, 17 endpoints, 13 tables, ingest, LLM key isolation) | **Built, tested** (11 end-to-end tests) |
| Face tracking, local ASR, real LLM | Code present; **not verified on real footage/models** |
| Vault, AI registry, OAuth, publishing, scheduling, analytics, automation | **Specified only** |
| Legacy story pipeline integration | **Not started** |
Detailed status per phase: [IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md).

## Machine-checked artefacts (regenerate, do not hand-edit)
* `schemas/*.schema.json` (20) ← generated from `data-contracts/src/creatorflow_contracts` (Pydantic v2). `cd data-contracts && python generate.py && pytest` — 69 tests including negative cases and mutation checks. `tools/gen_api_spec.py` regenerates the endpoint table from the live OpenAPI.
* [DATA_DICTIONARY.md](DATA_DICTIONARY.md) ← generated from `tools/dbspec.py`; `tools/build_db_docs.py <C-flow checkout> docs/` fails if an "existing" column disagrees with the real C-flow models, if a foreign key dangles, or if a migration references a table created later.

## Conventions
Product name: **CreatorFlow Studio** (repo `Creator_Flow_Studio`; backend repo `C-flow`). IDs: `FR-xxx`/`NFR-xxx` requirements, `D-nn` decisions, `Q-nn` open questions, `R-nn` risks.
