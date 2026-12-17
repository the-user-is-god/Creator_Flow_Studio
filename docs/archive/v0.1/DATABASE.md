# Database and Data Ownership
**Product:** CreatorFlow Studio  
**Version:** 0.1 — Planning baseline

## 1. Storage principles

One installation initially represents one customer workspace. There is no central multi-tenant database.

- SQLite stores structured metadata and job state.
- Filesystem stores source media, generated media, thumbnails, logs and exports.
- OS credential vault stores desktop secrets.
- VPS secrets use encrypted storage with restrictive permissions.
- Database stores secret references, never raw API keys or OAuth refresh tokens.

## 2. Proposed entities

### `app_settings`
- `id`
- `key` (unique)
- `value_json`
- `updated_at`

### `ai_provider_configs`
- `id`
- `provider_key`
- `display_name`
- `endpoint`
- `model`
- `credential_ref`
- `is_local`
- `enabled`
- `created_at`, `updated_at`

### `social_accounts`
- `id`
- `platform`
- `platform_account_id`
- `display_name`
- `account_type`
- `credential_ref`
- `capabilities_json`
- `connection_status`
- `token_expires_at`
- `created_at`, `updated_at`

### `workflows`
- `id`
- `name`
- `workflow_type` (`story_studio`, `clipper`, etc.)
- `enabled`
- `config_json`
- `config_version`
- `created_at`, `updated_at`

### `content_items`
- `id`
- `workflow_id` nullable
- `source_content_id` nullable
- `title`
- `description`
- `media_path`
- `thumbnail_path`
- `duration_seconds`
- `status`
- `metadata_json`
- `created_at`, `updated_at`

### `jobs`
- `id`
- `workflow_id` nullable
- `content_id` nullable
- `job_type`
- `status`
- `progress`
- `config_snapshot_json`
- `started_at`, `finished_at`
- `error_code`
- `error_message`
- `created_at`

### `job_events`
- `id`
- `job_id`
- `event_type`
- `message`
- `payload_json`
- `created_at`

### `publishing_jobs`
- `id`
- `content_id`
- `social_account_id`
- `platform`
- `status`
- `idempotency_key` (unique per destination operation)
- `platform_post_id`
- `attempt_count`
- `last_error`
- `published_at`
- `created_at`, `updated_at`

### `publishing_attempts`
- `id`
- `publishing_job_id`
- `attempt_number`
- `status`
- `request_summary_json` (redacted)
- `response_summary_json` (redacted)
- `error`
- `created_at`

### `schedules`
- `id`
- `workflow_id`
- `enabled`
- `timezone`
- `schedule_json`
- `next_run_at`
- `last_run_at`
- `misfire_policy`
- `created_at`, `updated_at`

### `analytics_snapshots`
- `id`
- `content_id`
- `social_account_id`
- `platform`
- `metric_window`
- `metrics_json`
- `captured_at`

### `file_assets`
- `id`
- `content_id` nullable
- `asset_type`
- `relative_path`
- `sha256`
- `size_bytes`
- `created_at`

## 3. Relationships

- One workflow creates many jobs.
- One workflow can have many schedules.
- One content item can have many publishing jobs.
- One social account can receive many publishing jobs.
- One publishing job has many publishing attempts.
- One content item can have many analytics snapshots.
- One job has many job events.
- A content item can reference a source content item, allowing clips to retain source provenance.

## 4. Data directory

```text
creatorflow-data/
├── database/
│   └── creatorflow.sqlite3
├── media/
│   ├── sources/
│   ├── generated/
│   ├── approved/
│   ├── published/
│   └── thumbnails/
├── workflows/
├── logs/
├── backups/
├── exports/
└── cache/
```

Secrets are not stored in this tree as plaintext. Credential references in the database point to the OS vault or encrypted VPS secret store.

## 5. Migration and existing history

Existing `history.json` and per-script output metadata must not be discarded.

Migration plan:
1. preserve original files read-only;
2. inspect schema and sample records;
3. map each video to a `content_items` row;
4. map each platform result to a `publishing_jobs` row;
5. preserve original platform post IDs and timestamps;
6. record provenance and migration version;
7. compare counts and sample records before enabling the new database as canonical.

Do not let old scripts and the new backend independently write competing histories indefinitely. During transition, use a single adapter-owned synchronization path, then move canonical state to SQLite.

## 6. Backup and export

- SQLite backup should use a consistent database backup mechanism.
- Include workflow configs and manifests.
- Allow media to be included or backed up separately.
- Encrypt backups containing sensitive configuration.
- Secrets should be reauthorized or separately exported through a protected encrypted process.
- Test restore, not just backup creation.

## 7. Retention and deletion

Provide customer controls for:
- deleting generated media;
- deleting imported sources;
- clearing logs;
- deleting local account metadata;
- revoking provider access;
- deleting stored credentials;
- exporting metadata and content manifests.

Deleting local tokens does not revoke access at the platform unless the corresponding revocation endpoint is called or the customer revokes it through the platform.
