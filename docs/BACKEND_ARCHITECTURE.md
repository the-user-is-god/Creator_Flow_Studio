# Backend Architecture
*Version 0.3. Describes the **verified** C-flow backend and the specified extensions. Tags: **[V]** exists at `C-flow@fece656`; **[P]** planned.*

## 1. Verified foundation (C-flow)
> *Baseline below = `C-flow@fece656` as pushed. The working copy delivered with this package adds the editing engine (`app/editing`, `app/workflows`, `app/contracts`, 13 tables, 17 endpoints) and has **131 passing tests / 37 endpoints / 27 tables** — see [AUDIT_REPORT](AUDIT_REPORT.md).*
| Area | Facts | Files |
|---|---|---|
| App | factory `create_app`; middleware: request-id, body limit, security headers, Host allow-list, CORS allow-list | `main.py`, `core/middleware.py` |
| Config | pydantic-settings `CFS_*`; refuses wildcard CORS, insecure production | `core/config.py` |
| DB | SQLAlchemy 2, WAL+FK pragmas, Alembic `0001` (14 tables), migration-vs-model drift test | `core/database.py`, `migrations/` |
| Auth | desktop pairing token → session; VPS Argon2id password; hashed session tokens; CSRF; throttle | `modules/auth/service.py`, `api/v1/auth.py` |
| Job engine | contracts, static registry, runner subprocess, supervisor, recovery, state machine, SSE | `engine/*`, `modules/jobs/state.py`, `api/v1/jobs.py` |
| Storage | layout, traversal/symlink-safe resolution, per-job dirs | `services/storage_service.py` |
| API | **20 endpoints** (health, auth×4, system×3, workflows×4, jobs×8) | `api/v1/*` |
| Tests | 99 passing (re-run on a fresh clone 2026-12-15) | `tests/` |
| **Modelled but unused** | `SocialAccount, OAuthConnection, OAuthState, Credential, PublishingJob, PublishingAttempt, Schedule, AppSetting` have **no service/API code** | `models/*` |
| Not present | OAuth, vault, keyring use (diagnostics only), httpx use, AI providers, media/editing, publishing, scheduler loop, content API | — |

## 2. Package layout (target) — additive
```
backend/app/
  api/v1/            + media, styles, projects, clipping, ai, accounts, oauth, publishing, analytics, recommendations, automation
  core/              (unchanged) + vault.py            [P]
  engine/            job engine (unchanged) + ingest.py, pipeline.py   [P]
  editing/           ★ Core Editing Engine  [P]  (see CORE_EDITING_ENGINE.md)
     media/ analysis/ style/ planning/ timeline/ render/ qc/ provenance/
  integrations/
     ai/             base, openai_compatible, openrouter, nvidia, local
     social/         base, youtube, instagram, facebook, tiktok
     oauth/          base, google, meta, tiktok
  modules/           pure domain logic: auth [V], jobs.state [V], capability, automation, stats(recommendation)
  services/          transactional orchestration: job [V], workflow [V], storage [V], content [V], + media, style, project, clip, ai, account, publishing, analytics
  workflows/         adapters (one file per workflow key) — thin: validate config, call editing/ or integrations/
automation/legacy/   vendored short_distribution modules, read-only until adapted (D-02)
```
Name decision: **`app/editing/`** is the Core Editing Engine; **`app/engine/`** stays the job/worker engine, to avoid the two meanings of "engine" colliding [D-05].

## 3. Workflow set (owner of this list)
Eleven candidates were requested; resolved to **nine** executable workflows and three non-workflows [D-06].
| Key | Kind | Side effects | Purpose / notes |
|---|---|---|---|
| `media_analysis` | workflow | none | probe→transcribe→scenes→audio for an asset; cached by `(asset, type, params_sha256)`. Other workflows call the same code **inline** (no nested jobs). |
| `reference_analysis` | workflow | none | reference → `ReferenceAnalysis` + **draft** `StyleProfile` version. *Absorbs requested `style_profile_creation`.* |
| `video_production` | workflow | none | script/topic/footage → planned+rendered project (Phase 5). |
| `video_editing` | workflow | none | apply profile to new footage → **planned** `EditProject` version (AI planning only; stops at `awaiting_review` or continues per policy). |
| `intelligent_clipping` | workflow, 2 modes | none | `analyze` → candidates (stops for review); `plan` → one project per selected candidate. |
| `project_render` | workflow | none | **deterministic** render of an approved project version → artifact + `QualityReport`. *Separates AI planning from rendering.* Absorbs requested `quality_control`. |
| `publishing` | workflow | **external** | one destination per job; idempotent; never auto-retried when ambiguous **[V flag mechanism]**. |
| `analytics_collection` | workflow | external reads | scheduled snapshot sync. |
| `channel_intelligence` | workflow | none | baselines → cohorts → recommendations. *Absorbs requested `recommendation_generation`.* |
Non-workflows: **`style_profile_creation`** (CRUD/versioning is API + service, drafts come from `reference_analysis`); **`quality_control`** (stage of `project_render`, re-runnable via small job); **`recommendation_generation`** (stage of `channel_intelligence`).
Legacy keys `story_studio`, `clipping` remain as **compatibility adapters** until `video_production`/`intelligent_clipping` supersede them ([LEGACY_INTEGRATION](LEGACY_INTEGRATION.md)).

## 4. Extending the verified contracts (minimal, additive)
| Existing contract [V] | Gap found | Change | Class |
|---|---|---|---|
| `ArtifactKind` = video/audio/image/metadata/text/other | no kind for timeline, captions, transcript, report | add `timeline, captions, transcript, report` | EXTEND |
| `ExecutionContext` (ids, config, input_paths, output_dir, work_dir, cancel) | no resolved asset map, AI endpoints, input dir | add `inputs: dict[asset_id→Path]`, `input_dir`, `ai: AIResources`, `secrets` (env only) built by the parent before launch | EXTEND |
| `request.json` persisted on disk | must not hold secrets | secrets injected **only** into the worker's `Popen env`; request.json carries references | RULE |
| Worker never touches DB (good) | workflows must persist structured results | worker writes typed `documents/*.json`; parent **ingestor** validates against contracts and writes DB rows in one transaction, *then* marks job completed | NEW |
| `ProgressEvent.stage` free text | UI needs a stable vocabulary | standard stages: `validating, analyzing, planning, rendering, quality_check, publishing, awaiting_review` | EXTEND |
| Supervisor FIFO, global `max_concurrent_jobs=2` | one 4K render can starve analysis | add `resource_class` (`cpu_heavy`, `io`, `network`) with per-class limits; `jobs.priority` | EXTEND |
| `Job.input_paths` stores **absolute** paths; `JobOut.input_paths` returns them | leaks local paths via API | new jobs reference assets via `job_links`; API returns asset ids; legacy field kept read-only | REFACTOR |
| No job chaining | automation needs plan→render→publish | `PipelineOrchestrator` service creates the next job after ingestion when policy allows; link via `jobs.parent_job_id` + `job_links` (no new queue) | NEW |
| `has_external_side_effects` + retry confirmation **[V]** | — | KEEP; `publishing` sets it | KEEP |

## 5. Transaction and consistency rules
1. A workflow result is **ingested then** the job is completed; if ingestion fails the job is `failed` (`ingest_error`) and artifacts remain on disk for inspection.
2. Version rows (`edit_project_versions`, `style_profile_versions`) and snapshots are **insert-only**; "current" pointers move in the same transaction.
3. State changes use the compare-and-set `transition()` **[V]**.
4. File writes are atomic (tmp + `os.replace`) **[V pattern]**; DB rows referencing a file are written only after the file is durable.
