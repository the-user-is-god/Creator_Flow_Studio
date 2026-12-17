# Migration Plan
*Version 0.3. Principle: additive, reversible, idempotent; never destroy customer data; never delete legacy originals.*

## 1. Backend (C-flow) — change classification
| Component | Class | Notes |
|---|---|---|
| job engine (contracts, registry, supervisor, recovery, state machine), auth, storage, logging, config | KEEP / EXTEND | extended with `resources`, `prepare/ingest` hooks, `WorkflowFailure`, secret env injection — 99 original tests unchanged and passing |
| `Job.input_paths` absolute paths | REFACTOR | new jobs use asset ids; legacy field read-only |
| 8 unused models (accounts, OAuth, credentials, publishing, schedules, settings) | KEEP → EXTEND in Phase 6 | no data yet, so low risk |
| Migration `0002` editing slice | NEW (done) | 13 tables |
| Remaining ~43 tables | NEW | order in DATABASE.md §4 |
| `ContentItem` | EXTEND | `media_asset_id`; backfill one `media_assets` row per existing item (idempotent) |
## 2. Legacy
See [LEGACY_INTEGRATION](LEGACY_INTEGRATION.md): `clipper.py` REPLACE (rebuilt), `story_pipeline.py` EXTEND, `distribute.py` EXTEND/port, art/animation modules KEEP, `check_setup.py`/`requirements.txt` PATCH.
## 3. Importers (Phase 6, one-time, recorded in `legacy_import_records`)
`history.json`, `distribution_history.json`, `clips_state.json`, token files and `.env` tokens (→ OS vault), `output/`+`sources/` media (→ `media_assets`). Dry-run report first; originals retained; re-running is a no-op (unique `(source_kind, source_sha256)`).
## 4. Docs
v0.1 and v0.2 preserved under `archive/`; C-flow `docs/` replaced by pointers to the canonical set plus a backend `STATUS.md`.
## 5. Order
(1) real-footage baseline → (2) media completeness + `transcripts/analysis_runs` → (3) vault + AI registry → (4) legacy patches + story adapter → (5) OAuth/publishing → (6) analytics → (7) automation.
