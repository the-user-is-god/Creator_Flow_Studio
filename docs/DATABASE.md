# Database Design
*Version 0.3. Column-level detail: [DATA_DICTIONARY](DATA_DICTIONARY.md) (generated, validated against the real models). Engine: SQLite WAL, FKs on, UUID-hex string keys, UTC timestamps; portable to PostgreSQL.*

## 1. Principles applied
Relational tables for what is queried/filtered/related; JSON for provider payloads and immutable documents; media bytes never in the DB; relative paths + SHA-256 for every file; insert-only version/snapshot tables; additive reversible migrations; no secrets (references only); soft-delete (`deleted_at`, `file_state`) so provenance survives cleanup.

## 2. Inventory
70 target tables = 14 existing (4 KEEP, 10 EXTEND) + 56 NEW. **13 are implemented** in Alembic revision `0002` (`media_assets, style_profiles, style_profile_versions, reference_analyses, clip_analyses, clip_candidates, clip_scores, render_profiles, edit_projects, edit_project_versions, edit_decisions, render_artifacts, quality_reports`). Four columns are deferred because their FK target does not exist yet (`reference_analyses.analysis_run_id`, `clip_analyses.transcript_id`, `edit_decisions.ai_usage_record_id`); one was added to the spec after implementation (`clip_candidates.keywords_json`).

## 3. Decisions on the requested entities (all 70 mapped in the dictionary)
* **Timeline, tracks, clips, transitions, effects, keyframes, captions → not tables.** The canonical `EditTimeline` is an immutable JSON document per project version (hashed). Normalising it would create two sources of truth and thousands of rows per edit; the queries we need (which projects use asset X, review decisions) are served by `project_asset_usage` and `edit_decisions`.
* **MediaMetadata → folded** into `media_assets.metadata_json/tags_json`.
* **TranscriptSegment words → JSON** inside the segment row (words are only read within a segment).
* **ContentItem retained** as the library entry; `media_asset_id` added; files are registered once, in `media_assets`.
* **QualityReport ↔ RenderArtifact:** FK lives on the report only (a back-pointer would make the FKs circular).
* **Jobs ↔ domain objects** through `job_links`, not per-entity nullable FKs.
* **Style and project versions are immutable rows**; "current" is a pointer moved in the same transaction. Rollback appends.
* **Analytics are append-only** (`analytics_snapshots` + one row per metric) with versioned metric definitions, because platforms redefine metrics (YouTube changed Shorts view counting in 2026).

## 4. Migration order and rules
Slice `0002` is implemented; the remaining groups are ordered so no table references one created later (checked by `tools/build_db_docs.py`). Alembic ids may differ from the logical slot numbers in the dictionary. Every migration: additive, reversible, tested for up/down and model drift (existing test), backfill steps idempotent. Retention/backup: [STORAGE_AND_BACKUP](STORAGE_AND_BACKUP.md).
