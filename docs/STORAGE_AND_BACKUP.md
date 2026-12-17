# Storage and Backup
*Version 0.3. Layout creation and path safety are **[V]** (`StorageService`); the rest is the required design.*
## 1. Layout (data root chosen by the customer; code separate)
`database/ media/{sources,references,generated,clips,thumbnails,proxies,exports,analysis}/ projects/ profiles/ jobs/<job>/attempt-N/{input?,work,output} workflows/ analytics/ cache/ logs/ backups/`. [V] today: `database, media/{sources,generated,clips,thumbnails,exports}, workflows, jobs, logs, backups, cache` plus `media/references` and `media/analysis` created on first use; `projects/profiles/proxies/analytics` arrive with their features.
## 2. File lifecycle
Import = copy (never move) → SHA-256 → probe → de-duplicate by `(owner, role, sha256)` [V]. Sources/references are `immutable`. Job outputs live under `jobs/<id>/attempt-N/output`; rendered MP4s are additionally registered as `media_assets(role=export)` [V]. Temp/work dirs are per attempt and removable. Proxies/thumbnails are derived assets pointing to their parent [P].
## 3. Deletion
Never automatic for sources. Deleting an asset checks `project_asset_usage`; if used, it is soft-deleted (`deleted_at`, `file_state`) so project provenance (hash, name) survives; the file is removed only on explicit confirmation. Cleanup of `work/`, `cache/`, old previews is a separate, user-triggered or policy-limited action.
## 4. Backup / restore [P]
Snapshot = consistent SQLite backup API copy + `profiles/ projects/` + (optional) media. Excluded: vault secrets (a separate, explicitly password-encrypted export may be offered), `cache/`, `work/`. Restore verifies schema version, runs migrations, then **re-hashes media and flags missing/changed files** rather than failing. Backups containing credentials must be encrypted.
## 5. Quotas and diagnostics
`/system/storage` reports free space and per-section usage [V]; diagnostics warn below 2 GiB free [V]. Retention defaults (proposed): previews 30 days, work dirs 7 days after job completion, failed-job outputs 14 days.
