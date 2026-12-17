# Data Dictionary

> **Generated** from `tools/dbspec.py` and validated against the real C-flow SQLAlchemy models by `tools/build_db_docs.py` (70 tables, 13 already implemented in C-flow revision 0002: 4 KEEP, 10 EXTEND, 56 NEW; 115 foreign keys; all foreign keys resolve and no migration references a table created later). Do not edit by hand; edit the spec and regenerate. Design rationale lives in [DATABASE.md](DATABASE.md).

Conventions: `id` is a 32-char UUID-hex string PK on every table. Timestamps are timezone-aware UTC. `?` = nullable. Types: `fk:<table>`, `enum(a|b)`, `json`, `relpath` (POSIX path relative to the data directory), `sha256` (64 hex). Unless stated otherwise every table also has `created_at` and `updated_at`.

## Domain: identity

### `users`  — EXTEND (target slot 0012)

Local owner and (later) team members.

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `username` | existing | C-flow 0001 |
| `password_hash` | existing | C-flow 0001 |
| `is_active` | existing | C-flow 0001 |
| `is_owner` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `updated_at` | existing | C-flow 0001 |
| `role` | enum(owner|admin|editor|viewer)=owner | ADD @ 0012 |
| `display_name` | str? | ADD @ 0012 |

> Team capability is P3; v1 is single-owner. role defaults to owner so existing rows stay valid.

### `user_sessions`  — KEEP

Server-side sessions (token hashes only).

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `user_id` | existing | C-flow 0001 |
| `token_hash` | existing | C-flow 0001 |
| `csrf_token_hash` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `expires_at` | existing | C-flow 0001 |
| `revoked_at` | existing | C-flow 0001 |

## Domain: engine

### `workflows`  — KEEP

Mirror of the static WorkflowRegistry.

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `workflow_key` | existing | C-flow 0001 |
| `name` | existing | C-flow 0001 |
| `description` | existing | C-flow 0001 |
| `version` | existing | C-flow 0001 |
| `enabled` | existing | C-flow 0001 |
| `input_schema_json` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `updated_at` | existing | C-flow 0001 |

### `jobs`  — EXTEND (target slot 0002)

Execution record owned by the C-flow supervisor.

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `owner_user_id` | existing | C-flow 0001 |
| `workflow_id` | existing | C-flow 0001 |
| `status` | existing | C-flow 0001 |
| `config_snapshot` | existing | C-flow 0001 |
| `input_paths` | existing | C-flow 0001 |
| `requested_targets` | existing | C-flow 0001 |
| `output_directory` | existing | C-flow 0001 |
| `progress` | existing | C-flow 0001 |
| `current_stage` | existing | C-flow 0001 |
| `error_code` | existing | C-flow 0001 |
| `error_message` | existing | C-flow 0001 |
| `attempt_count` | existing | C-flow 0001 |
| `worker_pid` | existing | C-flow 0001 |
| `worker_marker` | existing | C-flow 0001 |
| `has_external_side_effects` | existing | C-flow 0001 |
| `started_at` | existing | C-flow 0001 |
| `finished_at` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `updated_at` | existing | C-flow 0001 |
| `parent_job_id` | fk:jobs? | ADD @ 0002 |
| `priority` | int=0 | ADD @ 0002 |

> Entity links go through job_links (no per-entity nullable FKs). input_paths currently stores ABSOLUTE resolved paths: new jobs store asset ids in job_links and keep input_paths for legacy/read-only compatibility (see SECURITY_AND_PRIVACY.md).

### `job_events`  — KEEP

Append-only structured events; id is the SSE resume cursor.

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `job_id` | existing | C-flow 0001 |
| `event_type` | existing | C-flow 0001 |
| `stage` | existing | C-flow 0001 |
| `progress` | existing | C-flow 0001 |
| `message` | existing | C-flow 0001 |
| `payload_json` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |

### `schedules`  — EXTEND (target slot 0010)

Persisted schedules (workflow or publishing target).

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `workflow_id` | existing | C-flow 0001 |
| `publishing_job_id` | existing | C-flow 0001 |
| `enabled` | existing | C-flow 0001 |
| `schedule_expression` | existing | C-flow 0001 |
| `timezone` | existing | C-flow 0001 |
| `next_run_at` | existing | C-flow 0001 |
| `last_run_at` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `updated_at` | existing | C-flow 0001 |
| `misfire_policy` | enum(skip|run_once|run_all_capped)=skip | ADD @ 0010 |
| `automation_policy_id` | fk:automation_policies? | ADD @ 0010 |
| `last_job_id` | fk:jobs? | ADD @ 0010 |

### `app_settings`  — KEEP

Key/value settings (including the automation kill switch).

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `key` | existing | C-flow 0001 |
| `value_json` | existing | C-flow 0001 |
| `updated_at` | existing | C-flow 0001 |

### `job_links`  — NEW (target slot 0002)

Generic job <-> entity links (replaces per-entity nullable FKs on jobs).

| Column | Type / default | Origin |
|---|---|---|
| `job_id` | fk:jobs | NEW @ 0002 |
| `entity_type` | enum(media_asset|edit_project|render_artifact|clip_analysis|style_profile|publishing_job|analytics_snapshot|recommendation) | NEW @ 0002 |
| `entity_id` | str | NEW @ 0002 |
| `role` | enum(input|output|subject) | NEW @ 0002 |

Unique: (job_id, entity_type, entity_id, role)

Indexes: (entity_type, entity_id)

## Domain: media

### `content_items`  — EXTEND (target slot 0003)

Library entry for a producible/publishable item. Retained; file registry moves to media_assets.

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `owner_user_id` | existing | C-flow 0001 |
| `title` | existing | C-flow 0001 |
| `description` | existing | C-flow 0001 |
| `media_type` | existing | C-flow 0001 |
| `file_path` | existing | C-flow 0001 |
| `thumbnail_path` | existing | C-flow 0001 |
| `duration` | existing | C-flow 0001 |
| `width` | existing | C-flow 0001 |
| `height` | existing | C-flow 0001 |
| `metadata_json` | existing | C-flow 0001 |
| `source_job_id` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `updated_at` | existing | C-flow 0001 |
| `media_asset_id` | fk:media_assets? | ADD @ 0003 |

> Backfilled: one media_assets row per existing content_items row. file_path stays valid; new code reads via media_asset_id.

### `media_assets`  — NEW (target slot 0003)  ✅ **IMPLEMENTED** in C-flow revision `0002`

Registry of every media file (source, reference, generated, clip, export, proxy, thumbnail). Files stay on disk.

| Column | Type / default | Origin |
|---|---|---|
| `owner_user_id` | fk:users | NEW @ 0003 |
| `media_kind` | enum(video|audio|image|subtitle|other) | NEW @ 0003 |
| `role` | enum(source|reference|generated|clip|export|thumbnail|proxy|b_roll|music|sfx) | NEW @ 0003 |
| `file_path` | relpath | NEW @ 0003 |
| `sha256` | sha256 | NEW @ 0003 |
| `size_bytes` | int | NEW @ 0003 |
| `original_filename` | str | NEW @ 0003 |
| `imported_at` | utc | NEW @ 0003 |
| `immutable` | bool=true | NEW @ 0003 |
| `parent_asset_id` | fk:media_assets? | NEW @ 0003 |
| `rights_declared` | bool=false | NEW @ 0003 |
| `tags_json` | json | NEW @ 0003 |
| `metadata_json` | json | NEW @ 0003 |
| `file_state` | enum(present|missing|deleted)=present | NEW @ 0003 |
| `deleted_at` | utc? | NEW @ 0003 |

Unique: (owner_user_id, file_path)

Indexes: (sha256); (role, media_kind); (parent_asset_id)

> MediaMetadata is NOT a separate table: it is metadata_json + tags_json (no independent lifecycle or queries). Deduplication = same sha256 -> link, do not copy.

### `media_probes`  — NEW (target slot 0003)

ffprobe result per asset (MediaProbe contract).

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0003 |
| `probe_json` | json | NEW @ 0003 |
| `probe_tool` | str | NEW @ 0003 |
| `duration_seconds` | real | NEW @ 0003 |
| `has_video` | bool | NEW @ 0003 |
| `has_audio` | bool | NEW @ 0003 |
| `variable_frame_rate` | bool | NEW @ 0003 |
| `probed_at` | utc | NEW @ 0003 |

Indexes: (asset_id)

### `media_thumbnails`  — NEW (target slot 0003)

Generated stills for an asset.

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0003 |
| `thumb_asset_id` | fk:media_assets | NEW @ 0003 |
| `at_frame` | int | NEW @ 0003 |
| `width` | int | NEW @ 0003 |
| `height` | int | NEW @ 0003 |
| `purpose` | enum(grid|poster|candidate|publish) | NEW @ 0003 |

Indexes: (asset_id)

### `media_proxies`  — NEW (target slot 0003)

Low-resolution editing/preview proxies.

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0003 |
| `proxy_asset_id` | fk:media_assets | NEW @ 0003 |
| `profile` | str | NEW @ 0003 |
| `width` | int | NEW @ 0003 |
| `height` | int | NEW @ 0003 |
| `status` | enum(pending|ready|failed) | NEW @ 0003 |

Unique: (asset_id, profile)

### `media_fingerprints`  — NEW (target slot 0003)

Integrity and near-duplicate fingerprints.

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0003 |
| `kind` | enum(sha256|video_phash|audio_chroma) | NEW @ 0003 |
| `value` | str | NEW @ 0003 |

Unique: (asset_id, kind)

Indexes: (kind, value)

### `media_source_references`  — NEW (target slot 0003)

Where an asset came from (provenance, rights).

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0003 |
| `origin_type` | enum(local_import|job_artifact|generated|derived) | NEW @ 0003 |
| `origin_ref` | str? | NEW @ 0003 |
| `origin_job_id` | fk:jobs? | NEW @ 0003 |
| `rights_note` | text? | NEW @ 0003 |
| `attested_at` | utc? | NEW @ 0003 |

Indexes: (asset_id)

> No URL-download origin in v1 (no scraping of third-party platforms).

## Domain: social

### `social_accounts`  — EXTEND (target slot 0009)

A connected destination (YouTube channel, FB Page, IG professional account, TikTok account).

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `owner_user_id` | existing | C-flow 0001 |
| `provider` | existing | C-flow 0001 |
| `provider_account_id` | existing | C-flow 0001 |
| `display_name` | existing | C-flow 0001 |
| `username` | existing | C-flow 0001 |
| `avatar_url` | existing | C-flow 0001 |
| `status` | existing | C-flow 0001 |
| `capabilities_json` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `updated_at` | existing | C-flow 0001 |
| `developer_app_config_id` | fk:developer_app_configs? | ADD @ 0009 |
| `timezone` | str? | ADD @ 0009 |

> capabilities_json is superseded by social_account_capabilities rows; kept as a denormalised cache for the UI.

### `oauth_connections`  — EXTEND (target slot 0009)

Token metadata per account. Secret lives in the OS vault.

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `social_account_id` | existing | C-flow 0001 |
| `credential_reference` | existing | C-flow 0001 |
| `granted_scopes` | existing | C-flow 0001 |
| `token_expires_at` | existing | C-flow 0001 |
| `refresh_status` | existing | C-flow 0001 |
| `connected_at` | existing | C-flow 0001 |
| `last_refreshed_at` | existing | C-flow 0001 |
| `refresh_token_rotated_at` | utc? | ADD @ 0009 |
| `revoked_at` | utc? | ADD @ 0009 |
| `last_error_code` | str? | ADD @ 0009 |

### `oauth_states`  — EXTEND (target slot 0009)

Single-use authorization transactions (hash only).

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `state_hash` | existing | C-flow 0001 |
| `provider` | existing | C-flow 0001 |
| `user_id` | existing | C-flow 0001 |
| `code_verifier_reference` | existing | C-flow 0001 |
| `redirect_uri` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `expires_at` | existing | C-flow 0001 |
| `consumed_at` | existing | C-flow 0001 |
| `developer_app_config_id` | fk:developer_app_configs? | ADD @ 0009 |
| `social_account_id` | fk:social_accounts? | ADD @ 0009 |

> social_account_id set on reconnect flows.

### `credentials`  — EXTEND (target slot 0009)

Registry of vault references (no secret material).

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `owner_user_id` | existing | C-flow 0001 |
| `provider` | existing | C-flow 0001 |
| `secret_reference` | existing | C-flow 0001 |
| `encryption_version` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `updated_at` | existing | C-flow 0001 |
| `kind` | enum(oauth_tokens|client_secret|api_key|master_key_check)=oauth_tokens | ADD @ 0009 |
| `last_verified_at` | utc? | ADD @ 0009 |

### `publishing_jobs`  — EXTEND (target slot 0010)

One logical publication to one destination (idempotent).

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `content_item_id` | existing | C-flow 0001 |
| `social_account_id` | existing | C-flow 0001 |
| `platform` | existing | C-flow 0001 |
| `status` | existing | C-flow 0001 |
| `idempotency_key` | existing | C-flow 0001 |
| `remote_post_id` | existing | C-flow 0001 |
| `caption` | existing | C-flow 0001 |
| `scheduled_at` | existing | C-flow 0001 |
| `published_at` | existing | C-flow 0001 |
| `attempt_count` | existing | C-flow 0001 |
| `retry_classification` | existing | C-flow 0001 |
| `last_error` | existing | C-flow 0001 |
| `created_at` | existing | C-flow 0001 |
| `updated_at` | existing | C-flow 0001 |
| `render_artifact_id` | fk:render_artifacts? | ADD @ 0010 |
| `request_json` | json? | ADD @ 0010 |
| `metadata_sha256` | sha256? | ADD @ 0010 |
| `approval_state` | enum(not_required|pending|approved|rejected)=not_required | ADD @ 0010 |
| `approved_by_user_id` | fk:users? | ADD @ 0010 |
| `approved_at` | utc? | ADD @ 0010 |
| `automation_policy_id` | fk:automation_policies? | ADD @ 0010 |

> status vocabulary is extended (see PUBLISHING_AND_SCHEDULING.md): adds preflight_blocked, needs_reconcile.

### `publishing_attempts`  — EXTEND (target slot 0010)

Every network attempt, including ambiguous ones.

| Column | Type / default | Origin |
|---|---|---|
| `id` | existing | C-flow 0001 |
| `publishing_job_id` | existing | C-flow 0001 |
| `attempt_number` | existing | C-flow 0001 |
| `started_at` | existing | C-flow 0001 |
| `finished_at` | existing | C-flow 0001 |
| `outcome` | existing | C-flow 0001 |
| `error_code` | existing | C-flow 0001 |
| `error_message` | existing | C-flow 0001 |
| `remote_post_id` | existing | C-flow 0001 |
| `http_status` | int? | ADD @ 0010 |
| `phase` | enum(preflight|upload|finalize|status_poll|reconcile)? | ADD @ 0010 |
| `request_fingerprint` | str? | ADD @ 0010 |

### `developer_app_configs`  — NEW (target slot 0009)

Layer 1: customer's own developer app metadata (DeveloperAppConfig contract). Secrets only in vault.

| Column | Type / default | Origin |
|---|---|---|
| `owner_user_id` | fk:users | NEW @ 0009 |
| `platform` | enum(youtube|instagram|facebook|tiktok) | NEW @ 0009 |
| `integration_mode` | enum(byo) | NEW @ 0009 |
| `client_id` | str | NEW @ 0009 |
| `app_id` | str? | NEW @ 0009 |
| `client_secret_vault_ref` | str? | NEW @ 0009 |
| `redirect_uri` | str | NEW @ 0009 |
| `redirect_kind` | enum(loopback|custom_scheme|https_registered) | NEW @ 0009 |
| `pkce` | enum(required|supported|unsupported) | NEW @ 0009 |
| `configured_scopes_json` | json | NEW @ 0009 |
| `verification_status` | enum(unverified|testing_mode|in_review|verified|unknown) | NEW @ 0009 |
| `api_products_json` | json | NEW @ 0009 |
| `version` | int | NEW @ 0009 |

Unique: (owner_user_id, platform, client_id)

### `social_account_capabilities`  — NEW (target slot 0009)

Layer 3: per (account, operation) status with a reason.

| Column | Type / default | Origin |
|---|---|---|
| `account_id` | fk:social_accounts | NEW @ 0009 |
| `operation` | enum(read_profile|list_videos|read_analytics|publish_video) | NEW @ 0009 |
| `status` | str | NEW @ 0009 |
| `reason` | text | NEW @ 0009 |
| `required_scopes_json` | json | NEW @ 0009 |
| `granted_scopes_json` | json | NEW @ 0009 |
| `limits_json` | json | NEW @ 0009 |
| `checked_at` | utc | NEW @ 0009 |
| `evidence` | enum(api_probe|scope_check|static_rule|user_reported) | NEW @ 0009 |

Unique: (account_id, operation)

### `publishing_results`  — NEW (target slot 0010)

CONFIRMED outcome of a publishing job (0..1 per job). Absence = not confirmed.

| Column | Type / default | Origin |
|---|---|---|
| `publishing_job_id` | fk:publishing_jobs | NEW @ 0010 |
| `remote_post_id` | str | NEW @ 0010 |
| `permalink` | str? | NEW @ 0010 |
| `confirmed_at` | utc | NEW @ 0010 |
| `confirmed_by` | enum(api_response|status_poll|reconciliation|manual) | NEW @ 0010 |
| `raw_status` | str? | NEW @ 0010 |

Unique: (publishing_job_id)

## Domain: analysis

### `analysis_runs`  — NEW (target slot 0005)

One execution of an analyzer on an asset; records engine and whether it ran locally.

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0005 |
| `analysis_type` | enum(probe|transcription|scene|audio|visual|reference|clip) | NEW @ 0005 |
| `engine` | str | NEW @ 0005 |
| `engine_version` | str? | NEW @ 0005 |
| `location` | enum(local|external) | NEW @ 0005 |
| `params_json` | json | NEW @ 0005 |
| `params_sha256` | sha256 | NEW @ 0005 |
| `status` | enum(running|completed|failed) | NEW @ 0005 |
| `result_ref` | str? | NEW @ 0005 |
| `job_id` | fk:jobs? | NEW @ 0005 |
| `ai_usage_record_id` | fk:ai_usage_records? | NEW @ 0005 |
| `started_at` | utc | NEW @ 0005 |
| `finished_at` | utc? | NEW @ 0005 |

Unique: (asset_id, analysis_type, params_sha256)

Indexes: (asset_id, analysis_type)

> Unique (asset, type, params hash) = analysis cache key.

### `transcripts`  — NEW (target slot 0005)

Transcript header (Transcript contract).

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0005 |
| `analysis_run_id` | fk:analysis_runs | NEW @ 0005 |
| `language` | str? | NEW @ 0005 |
| `engine` | str | NEW @ 0005 |
| `engine_location` | enum(local|external) | NEW @ 0005 |
| `segment_count` | int | NEW @ 0005 |

Indexes: (asset_id)

### `transcript_segments`  — NEW (target slot 0005)

Sentence/utterance segments; word timings stored as JSON (words are only read within a segment).

| Column | Type / default | Origin |
|---|---|---|
| `transcript_id` | fk:transcripts | NEW @ 0005 |
| `seg_index` | int | NEW @ 0005 |
| `start_ms` | int | NEW @ 0005 |
| `end_ms` | int | NEW @ 0005 |
| `text` | text | NEW @ 0005 |
| `speaker_id` | fk:speakers? | NEW @ 0005 |
| `words_json` | json | NEW @ 0005 |
| `is_sentence_end` | bool | NEW @ 0005 |

Unique: (transcript_id, seg_index)

Indexes: (transcript_id, start_ms)

> No created_at/updated_at (immutable rows).

### `speakers`  — NEW (target slot 0005)

Diarized or user-labelled speakers per transcript.

| Column | Type / default | Origin |
|---|---|---|
| `transcript_id` | fk:transcripts | NEW @ 0005 |
| `speaker_key` | str | NEW @ 0005 |
| `label` | str? | NEW @ 0005 |
| `identification` | enum(diarization|user_assigned|unknown) | NEW @ 0005 |

Unique: (transcript_id, speaker_key)

### `shots`  — NEW (target slot 0005)

Detected shots (frame-based).

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0005 |
| `analysis_run_id` | fk:analysis_runs | NEW @ 0005 |
| `shot_index` | int | NEW @ 0005 |
| `start_frame` | int | NEW @ 0005 |
| `end_frame` | int | NEW @ 0005 |
| `boundary_type` | enum(cut|fade|dissolve|wipe|unknown) | NEW @ 0005 |
| `boundary_confidence` | real | NEW @ 0005 |
| `features_json` | json | NEW @ 0005 |

Unique: (analysis_run_id, shot_index)

Indexes: (asset_id, start_frame)

### `scenes`  — NEW (target slot 0005)

Groups of shots.

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0005 |
| `analysis_run_id` | fk:analysis_runs | NEW @ 0005 |
| `scene_index` | int | NEW @ 0005 |
| `start_frame` | int | NEW @ 0005 |
| `end_frame` | int | NEW @ 0005 |
| `label` | str? | NEW @ 0005 |
| `label_confidence` | real | NEW @ 0005 |

Unique: (analysis_run_id, scene_index)

### `audio_analyses`  — NEW (target slot 0005)

Loudness, silence spans, speech/music activity.

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0005 |
| `analysis_run_id` | fk:analysis_runs | NEW @ 0005 |
| `integrated_lufs` | real? | NEW @ 0005 |
| `true_peak_db` | real? | NEW @ 0005 |
| `silence_spans_json` | json | NEW @ 0005 |
| `activity_json` | json | NEW @ 0005 |

Indexes: (asset_id)

### `visual_features`  — NEW (target slot 0005)

Per-shot or sampled visual features (faces, motion, luma).

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0005 |
| `analysis_run_id` | fk:analysis_runs | NEW @ 0005 |
| `at_frame` | int | NEW @ 0005 |
| `feature_type` | enum(face|motion|luma|text|saliency) | NEW @ 0005 |
| `value_json` | json | NEW @ 0005 |
| `confidence` | real | NEW @ 0005 |

Indexes: (asset_id, feature_type, at_frame)

## Domain: editing

### `edit_projects`  — NEW (target slot 0008)  ✅ **IMPLEMENTED** in C-flow revision `0002`

A named editing project; current_version points at the latest immutable version.

| Column | Type / default | Origin |
|---|---|---|
| `owner_user_id` | fk:users | NEW @ 0008 |
| `name` | str | NEW @ 0008 |
| `workflow` | enum(video_production|video_editing|intelligent_clipping) | NEW @ 0008 |
| `status` | enum(draft|planned|awaiting_review|approved|rendering|rendered|failed) | NEW @ 0008 |
| `current_version` | int | NEW @ 0008 |
| `style_profile_version_id` | fk:style_profile_versions? | NEW @ 0008 |
| `render_profile_id` | fk:render_profiles? | NEW @ 0008 |
| `clip_candidate_id` | fk:clip_candidates? | NEW @ 0008 |
| `archived_at` | utc? | NEW @ 0008 |

Indexes: (owner_user_id, status)

### `edit_project_versions`  — NEW (target slot 0008)  ✅ **IMPLEMENTED** in C-flow revision `0002`

IMMUTABLE versions. The canonical EditTimeline JSON lives here and is hashed.

| Column | Type / default | Origin |
|---|---|---|
| `project_id` | fk:edit_projects | NEW @ 0008 |
| `version` | int | NEW @ 0008 |
| `parent_version` | int? | NEW @ 0008 |
| `timeline_json` | json | NEW @ 0008 |
| `timeline_sha256` | sha256 | NEW @ 0008 |
| `schema_version` | str | NEW @ 0008 |
| `created_by` | enum(ai|user|system) | NEW @ 0008 |
| `planned_by_job_id` | fk:jobs? | NEW @ 0008 |
| `change_summary` | text? | NEW @ 0008 |

Unique: (project_id, version)

> Deliberately NOT normalised into timeline/track/clip/transition/effect/keyframe/caption tables (see DATABASE.md §5). No updated_at: rows are never updated.

### `project_asset_usage`  — NEW (target slot 0008)

Derived index: which assets each project version uses (provenance + safe-delete checks).

| Column | Type / default | Origin |
|---|---|---|
| `project_version_id` | fk:edit_project_versions | NEW @ 0008 |
| `asset_id` | fk:media_assets | NEW @ 0008 |
| `clip_count` | int | NEW @ 0008 |
| `usage` | enum(video|audio|overlay|caption_source) | NEW @ 0008 |

Unique: (project_version_id, asset_id, usage)

Indexes: (asset_id)

> Rebuilt from timeline_json on every version save; never edited by hand.

### `edit_decisions`  — NEW (target slot 0008)  ✅ **IMPLEMENTED** in C-flow revision `0002`; deferred columns: `ai_usage_record_id`

Reviewable AI/rule/user decisions with rationale (EditDecision contract).

| Column | Type / default | Origin |
|---|---|---|
| `project_version_id` | fk:edit_project_versions | NEW @ 0008 |
| `decision_key` | str | NEW @ 0008 |
| `type` | str | NEW @ 0008 |
| `source` | enum(ai|rule|user|style_profile) | NEW @ 0008 |
| `clip_ids_json` | json | NEW @ 0008 |
| `rationale` | text | NEW @ 0008 |
| `confidence` | real | NEW @ 0008 |
| `evidence_json` | json | NEW @ 0008 |
| `ai_usage_record_id` | fk:ai_usage_records? | NEW @ 0008 |
| `review_state` | enum(unreviewed|accepted|rejected|modified)=unreviewed | NEW @ 0008 |

Unique: (project_version_id, decision_key)

### `render_profiles`  — NEW (target slot 0008)  ✅ **IMPLEMENTED** in C-flow revision `0002`

Reusable output settings (RenderProfile contract).

| Column | Type / default | Origin |
|---|---|---|
| `owner_user_id` | fk:users? | NEW @ 0008 |
| `name` | str | NEW @ 0008 |
| `profile_json` | json | NEW @ 0008 |
| `target_platform` | str | NEW @ 0008 |
| `is_preview` | bool | NEW @ 0008 |
| `is_builtin` | bool | NEW @ 0008 |

Unique: (owner_user_id, name)

### `render_artifacts`  — NEW (target slot 0008)  ✅ **IMPLEMENTED** in C-flow revision `0002`

Rendered outputs with full lineage (RenderArtifact contract).

| Column | Type / default | Origin |
|---|---|---|
| `project_id` | fk:edit_projects | NEW @ 0008 |
| `project_version` | int | NEW @ 0008 |
| `render_profile_id` | fk:render_profiles | NEW @ 0008 |
| `job_id` | fk:jobs | NEW @ 0008 |
| `asset_id` | fk:media_assets | NEW @ 0008 |
| `timeline_sha256` | sha256 | NEW @ 0008 |
| `renderer_json` | json | NEW @ 0008 |
| `duration_frames` | int | NEW @ 0008 |
| `width` | int | NEW @ 0008 |
| `height` | int | NEW @ 0008 |
| `is_preview` | bool | NEW @ 0008 |
| `clip_candidate_id` | fk:clip_candidates? | NEW @ 0008 |

Indexes: (project_id, project_version); (job_id)

> The QualityReport is found via quality_reports.artifact_id (a back-pointer column here would create a circular FK).

### `quality_reports`  — NEW (target slot 0008)  ✅ **IMPLEMENTED** in C-flow revision `0002`

QC result per artifact (QualityReport contract); checks stored as JSON.

| Column | Type / default | Origin |
|---|---|---|
| `artifact_id` | fk:render_artifacts | NEW @ 0008 |
| `passed` | bool | NEW @ 0008 |
| `checks_json` | json | NEW @ 0008 |
| `tools_json` | json | NEW @ 0008 |

Indexes: (artifact_id)

## Domain: style

### `style_profiles`  — NEW (target slot 0006)  ✅ **IMPLEMENTED** in C-flow revision `0002`

Profile identity; current_version -> style_profile_versions.

| Column | Type / default | Origin |
|---|---|---|
| `owner_user_id` | fk:users | NEW @ 0006 |
| `name` | str | NEW @ 0006 |
| `description` | text | NEW @ 0006 |
| `current_version` | int | NEW @ 0006 |
| `archived_at` | utc? | NEW @ 0006 |

Unique: (owner_user_id, name)

### `style_profile_versions`  — NEW (target slot 0006)  ✅ **IMPLEMENTED** in C-flow revision `0002`

IMMUTABLE versions (StyleProfileVersion contract). Rollback creates a NEW version.

| Column | Type / default | Origin |
|---|---|---|
| `profile_id` | fk:style_profiles | NEW @ 0006 |
| `version` | int | NEW @ 0006 |
| `parent_version` | int? | NEW @ 0006 |
| `profile_json` | json | NEW @ 0006 |
| `schema_version` | str | NEW @ 0006 |
| `created_by` | enum(analysis|user|rollback|import) | NEW @ 0006 |
| `change_summary` | text | NEW @ 0006 |
| `user_approved` | bool | NEW @ 0006 |
| `rolled_back_to` | int? | NEW @ 0006 |

Unique: (profile_id, version)

### `reference_analyses`  — NEW (target slot 0006)  ✅ **IMPLEMENTED** in C-flow revision `0002`; deferred columns: `analysis_run_id`

ReferenceAnalysis documents.

| Column | Type / default | Origin |
|---|---|---|
| `asset_id` | fk:media_assets | NEW @ 0006 |
| `analysis_run_id` | fk:analysis_runs | NEW @ 0006 |
| `analysis_json` | json | NEW @ 0006 |
| `schema_version` | str | NEW @ 0006 |

Indexes: (asset_id)

### `style_references`  — NEW (target slot 0006)

Links profiles to the reference analyses/assets they came from.

| Column | Type / default | Origin |
|---|---|---|
| `profile_id` | fk:style_profiles | NEW @ 0006 |
| `reference_analysis_id` | fk:reference_analyses | NEW @ 0006 |
| `used_in_version` | int | NEW @ 0006 |

Unique: (profile_id, reference_analysis_id)

### `style_observations`  — NEW (target slot 0006)

Queryable per-property observations (measured/estimated/unknown, confidence).

| Column | Type / default | Origin |
|---|---|---|
| `reference_analysis_id` | fk:reference_analyses | NEW @ 0006 |
| `property_path` | str | NEW @ 0006 |
| `status` | enum(measured|estimated|unknown) | NEW @ 0006 |
| `confidence` | real | NEW @ 0006 |
| `value_json` | json | NEW @ 0006 |
| `observations_json` | json | NEW @ 0006 |

Unique: (reference_analysis_id, property_path)

### `style_profile_changes`  — NEW (target slot 0006)

Field-level change log between versions (who/what/why).

| Column | Type / default | Origin |
|---|---|---|
| `profile_id` | fk:style_profiles | NEW @ 0006 |
| `from_version` | int | NEW @ 0006 |
| `to_version` | int | NEW @ 0006 |
| `json_pointer` | str | NEW @ 0006 |
| `old_value_json` | json | NEW @ 0006 |
| `new_value_json` | json | NEW @ 0006 |
| `actor` | enum(analysis|user|rollback) | NEW @ 0006 |

Indexes: (profile_id, to_version)

## Domain: clipping

### `clip_analyses`  — NEW (target slot 0007)  ✅ **IMPLEMENTED** in C-flow revision `0002`; deferred columns: `transcript_id`

One candidate-generation run over a long source.

| Column | Type / default | Origin |
|---|---|---|
| `source_asset_id` | fk:media_assets | NEW @ 0007 |
| `transcript_id` | fk:transcripts? | NEW @ 0007 |
| `job_id` | fk:jobs | NEW @ 0007 |
| `weights_json` | json | NEW @ 0007 |
| `config_json` | json | NEW @ 0007 |
| `status` | enum(running|completed|failed) | NEW @ 0007 |
| `candidate_count` | int | NEW @ 0007 |

Indexes: (source_asset_id)

### `clip_candidates`  — NEW (target slot 0007)  ✅ **IMPLEMENTED** in C-flow revision `0002`

Proposed segments (ClipCandidate contract).

| Column | Type / default | Origin |
|---|---|---|
| `analysis_id` | fk:clip_analyses | NEW @ 0007 |
| `source_asset_id` | fk:media_assets | NEW @ 0007 |
| `start_ticks` | int | NEW @ 0007 |
| `end_ticks` | int | NEW @ 0007 |
| `ticks_scale` | int=90000 | NEW @ 0007 |
| `seg_start` | int | NEW @ 0007 |
| `seg_end` | int | NEW @ 0007 |
| `starts_on_sentence` | bool | NEW @ 0007 |
| `ends_on_sentence` | bool | NEW @ 0007 |
| `title` | str | NEW @ 0007 |
| `hook_text` | text | NEW @ 0007 |
| `total_score` | real | NEW @ 0007 |
| `rank` | int | NEW @ 0007 |
| `status` | enum(proposed|selected|rejected|rendered) | NEW @ 0007 |
| `user_adjusted_bounds` | bool | NEW @ 0007 |
| `platform_fit_json` | json | NEW @ 0007 |
| `keywords_json` | json | NEW @ 0007 |

Indexes: (analysis_id, rank)

### `clip_scores`  — NEW (target slot 0007)  ✅ **IMPLEMENTED** in C-flow revision `0002`

One row per scoring dimension (transparent breakdown).

| Column | Type / default | Origin |
|---|---|---|
| `candidate_id` | fk:clip_candidates | NEW @ 0007 |
| `dimension` | str | NEW @ 0007 |
| `value` | real | NEW @ 0007 |
| `weight` | real | NEW @ 0007 |
| `method` | enum(heuristic|model|measured|historical) | NEW @ 0007 |
| `confidence` | real | NEW @ 0007 |
| `rationale` | text | NEW @ 0007 |
| `evidence_json` | json | NEW @ 0007 |

Unique: (candidate_id, dimension)

### `clip_selections`  — NEW (target slot 0007)

User/automation decisions on candidates (audit trail).

| Column | Type / default | Origin |
|---|---|---|
| `candidate_id` | fk:clip_candidates | NEW @ 0007 |
| `decision` | enum(selected|rejected|adjusted) | NEW @ 0007 |
| `decided_by` | enum(user|automation_policy) | NEW @ 0007 |
| `decided_by_user_id` | fk:users? | NEW @ 0007 |
| `automation_policy_id` | fk:automation_policies? | NEW @ 0007 |
| `old_bounds_json` | json? | NEW @ 0007 |
| `new_bounds_json` | json? | NEW @ 0007 |
| `note` | text? | NEW @ 0007 |

Indexes: (candidate_id)

### `clip_renders`  — NEW (target slot 0008)

Candidate -> project version -> artifact lineage.

| Column | Type / default | Origin |
|---|---|---|
| `candidate_id` | fk:clip_candidates | NEW @ 0008 |
| `project_id` | fk:edit_projects | NEW @ 0008 |
| `project_version` | int | NEW @ 0008 |
| `artifact_id` | fk:render_artifacts? | NEW @ 0008 |
| `status` | enum(planned|rendering|rendered|failed) | NEW @ 0008 |

Indexes: (candidate_id)

## Domain: ai

### `ai_provider_configs`  — NEW (target slot 0004)

Provider endpoints (no keys). Key referenced by vault ref.

| Column | Type / default | Origin |
|---|---|---|
| `owner_user_id` | fk:users | NEW @ 0004 |
| `name` | str | NEW @ 0004 |
| `provider_type` | enum(local|openai_compatible|openrouter|nvidia|custom) | NEW @ 0004 |
| `endpoint_url` | str | NEW @ 0004 |
| `locality` | enum(local|external) | NEW @ 0004 |
| `vault_ref` | str? | NEW @ 0004 |
| `enabled` | bool | NEW @ 0004 |
| `config_version` | int | NEW @ 0004 |
| `last_health_status` | enum(ok|degraded|down|unknown)=unknown | NEW @ 0004 |
| `last_health_at` | utc? | NEW @ 0004 |
| `data_disclosure_acknowledged_at` | utc? | NEW @ 0004 |

Unique: (owner_user_id, name)

> data_disclosure_acknowledged_at must be set before any external provider receives media or transcripts.

### `ai_model_configs`  — NEW (target slot 0004)

Models offered by a provider.

| Column | Type / default | Origin |
|---|---|---|
| `provider_id` | fk:ai_provider_configs | NEW @ 0004 |
| `model_id` | str | NEW @ 0004 |
| `display_name` | str? | NEW @ 0004 |
| `context_tokens` | int? | NEW @ 0004 |
| `cost_input_per_mtok` | real? | NEW @ 0004 |
| `cost_output_per_mtok` | real? | NEW @ 0004 |
| `enabled` | bool | NEW @ 0004 |

Unique: (provider_id, model_id)

### `ai_model_capabilities`  — NEW (target slot 0004)

Verified capability flags per model.

| Column | Type / default | Origin |
|---|---|---|
| `model_config_id` | fk:ai_model_configs | NEW @ 0004 |
| `capability` | enum(text|json_output|vision|audio_understanding|transcription|embeddings|tool_use) | NEW @ 0004 |
| `verified` | bool | NEW @ 0004 |
| `verified_at` | utc? | NEW @ 0004 |

Unique: (model_config_id, capability)

### `ai_task_routing`  — NEW (target slot 0004)

Which model handles which task; local-only and fallback rules.

| Column | Type / default | Origin |
|---|---|---|
| `owner_user_id` | fk:users | NEW @ 0004 |
| `task` | enum(script_generation|fact_checking|video_understanding|reference_analysis|scene_classification|clip_ranking|metadata_suggestion|performance_analysis|transcription) | NEW @ 0004 |
| `model_config_id` | fk:ai_model_configs | NEW @ 0004 |
| `fallback_model_config_id` | fk:ai_model_configs? | NEW @ 0004 |
| `local_only` | bool | NEW @ 0004 |
| `latency_cost_preference` | enum(quality|balanced|cost|speed) | NEW @ 0004 |

Unique: (owner_user_id, task)

### `ai_usage_records`  — NEW (target slot 0004)

Every model call: what data class left the device, tokens, cost estimate. Prompts/responses are NOT stored by default.

| Column | Type / default | Origin |
|---|---|---|
| `owner_user_id` | fk:users | NEW @ 0004 |
| `model_config_id` | fk:ai_model_configs | NEW @ 0004 |
| `task` | str | NEW @ 0004 |
| `job_id` | fk:jobs? | NEW @ 0004 |
| `locality` | enum(local|external) | NEW @ 0004 |
| `data_classes_json` | json | NEW @ 0004 |
| `input_tokens` | int? | NEW @ 0004 |
| `output_tokens` | int? | NEW @ 0004 |
| `cost_estimate_usd` | real? | NEW @ 0004 |
| `latency_ms` | int? | NEW @ 0004 |
| `status` | enum(ok|error) | NEW @ 0004 |

Indexes: (job_id); (locality, created_at)

## Domain: analytics

### `published_contents`  — NEW (target slot 0010)

Identity of what is live on a platform; the join point for analytics and learning.

| Column | Type / default | Origin |
|---|---|---|
| `publishing_job_id` | fk:publishing_jobs | NEW @ 0010 |
| `render_artifact_id` | fk:render_artifacts? | NEW @ 0010 |
| `social_account_id` | fk:social_accounts | NEW @ 0010 |
| `platform` | str | NEW @ 0010 |
| `remote_post_id` | str | NEW @ 0010 |
| `permalink` | str? | NEW @ 0010 |
| `published_at` | utc | NEW @ 0010 |
| `timezone` | str | NEW @ 0010 |
| `title` | str | NEW @ 0010 |
| `description` | text | NEW @ 0010 |
| `hashtags_json` | json | NEW @ 0010 |
| `topic` | str? | NEW @ 0010 |
| `format` | str? | NEW @ 0010 |
| `duration_ms` | int | NEW @ 0010 |
| `aspect_ratio` | str | NEW @ 0010 |
| `style_profile_version_id` | fk:style_profile_versions? | NEW @ 0010 |
| `origin` | enum(creatorflow|imported)=creatorflow | NEW @ 0010 |

Unique: (social_account_id, remote_post_id)

Indexes: (social_account_id, published_at)

> origin=imported lets channel history from before CreatorFlow be analysed (read-only).

### `analytics_metric_definitions`  — NEW (target slot 0011)

Original platform metric names + definitions + API version (never silently merged).

| Column | Type / default | Origin |
|---|---|---|
| `platform` | str | NEW @ 0011 |
| `platform_metric_name` | str | NEW @ 0011 |
| `definition` | text | NEW @ 0011 |
| `unit` | str? | NEW @ 0011 |
| `api_source` | str | NEW @ 0011 |
| `api_version` | str? | NEW @ 0011 |
| `normalized_name` | str? | NEW @ 0011 |
| `normalization_note` | text? | NEW @ 0011 |

Unique: (platform, platform_metric_name, api_version)

### `analytics_snapshots`  — NEW (target slot 0011)

One observation of a post's metrics at a time/window (AnalyticsSnapshot contract). Append-only.

| Column | Type / default | Origin |
|---|---|---|
| `published_content_id` | fk:published_contents | NEW @ 0011 |
| `social_account_id` | fk:social_accounts | NEW @ 0011 |
| `observed_at` | utc | NEW @ 0011 |
| `window` | enum(1d|7d|28d|lifetime|custom) | NEW @ 0011 |
| `content_age_hours` | real | NEW @ 0011 |
| `api_source` | str | NEW @ 0011 |
| `collection_status` | enum(complete|partial|failed) | NEW @ 0011 |
| `missing_reason` | text? | NEW @ 0011 |
| `job_id` | fk:jobs? | NEW @ 0011 |

Unique: (published_content_id, window, observed_at)

Indexes: (published_content_id, window)

> No updated_at: snapshots are never edited.

### `analytics_snapshot_metrics`  — NEW (target slot 0011)

Metric values per snapshot (rows, so they can be queried).

| Column | Type / default | Origin |
|---|---|---|
| `snapshot_id` | fk:analytics_snapshots | NEW @ 0011 |
| `definition_id` | fk:analytics_metric_definitions | NEW @ 0011 |
| `value` | real | NEW @ 0011 |
| `availability` | enum(available|unavailable|restricted) | NEW @ 0011 |

Unique: (snapshot_id, definition_id)

Indexes: (definition_id)

### `content_performance_features`  — NEW (target slot 0011)

Content/edit feature vector for a published item.

| Column | Type / default | Origin |
|---|---|---|
| `published_content_id` | fk:published_contents | NEW @ 0011 |
| `hook_type` | str? | NEW @ 0011 |
| `topic` | str? | NEW @ 0011 |
| `duration_ms` | int | NEW @ 0011 |
| `cuts_per_minute` | real? | NEW @ 0011 |
| `caption_words_per_minute` | real? | NEW @ 0011 |
| `caption_density` | real? | NEW @ 0011 |
| `has_music` | bool? | NEW @ 0011 |
| `extra_json` | json | NEW @ 0011 |
| `extracted_from` | enum(timeline|reference_analysis|transcript|manual) | NEW @ 0011 |

Unique: (published_content_id)

### `channel_baselines`  — NEW (target slot 0011)

Per account/platform/format baseline per metric and window.

| Column | Type / default | Origin |
|---|---|---|
| `social_account_id` | fk:social_accounts | NEW @ 0011 |
| `platform` | str | NEW @ 0011 |
| `format` | str | NEW @ 0011 |
| `metric_definition_id` | fk:analytics_metric_definitions | NEW @ 0011 |
| `window` | str | NEW @ 0011 |
| `n` | int | NEW @ 0011 |
| `median` | real? | NEW @ 0011 |
| `p25` | real? | NEW @ 0011 |
| `p75` | real? | NEW @ 0011 |
| `computed_at` | utc | NEW @ 0011 |
| `period_start` | utc | NEW @ 0011 |
| `period_end` | utc | NEW @ 0011 |

Unique: (social_account_id, format, metric_definition_id, window, period_end)

### `content_cohorts`  — NEW (target slot 0011)

Saved comparison groups (definition = typed filter, not free SQL).

| Column | Type / default | Origin |
|---|---|---|
| `social_account_id` | fk:social_accounts | NEW @ 0011 |
| `name` | str | NEW @ 0011 |
| `definition_json` | json | NEW @ 0011 |
| `member_count` | int | NEW @ 0011 |
| `computed_at` | utc | NEW @ 0011 |

### `content_cohort_members`  — NEW (target slot 0011)

Cohort membership snapshot.

| Column | Type / default | Origin |
|---|---|---|
| `cohort_id` | fk:content_cohorts | NEW @ 0011 |
| `published_content_id` | fk:published_contents | NEW @ 0011 |

Unique: (cohort_id, published_content_id)

### `recommendations`  — NEW (target slot 0011)

Explainable recommendations (Recommendation contract).

| Column | Type / default | Origin |
|---|---|---|
| `social_account_id` | fk:social_accounts | NEW @ 0011 |
| `platform` | str | NEW @ 0011 |
| `category` | str | NEW @ 0011 |
| `statement` | text | NEW @ 0011 |
| `reasoning` | text | NEW @ 0011 |
| `sample_size` | int | NEW @ 0011 |
| `comparison_group` | text | NEW @ 0011 |
| `confidence` | enum(low|low_medium|medium|high) | NEW @ 0011 |
| `evidence_type` | enum(correlational|experimental) | NEW @ 0011 |
| `limitations_json` | json | NEW @ 0011 |
| `trade_offs_json` | json | NEW @ 0011 |
| `suggested_experiment_json` | json? | NEW @ 0011 |
| `status` | enum(proposed|accepted|rejected|edited|ignored|testing|evaluated) | NEW @ 0011 |
| `superseded_by_id` | fk:recommendations? | NEW @ 0011 |
| `generated_by_job_id` | fk:jobs? | NEW @ 0011 |

Indexes: (social_account_id, status)

### `recommendation_evidence`  — NEW (target slot 0011)

Evidence rows backing a recommendation.

| Column | Type / default | Origin |
|---|---|---|
| `recommendation_id` | fk:recommendations | NEW @ 0011 |
| `evidence_type` | str | NEW @ 0011 |
| `metric_definition_id` | fk:analytics_metric_definitions | NEW @ 0011 |
| `window` | str | NEW @ 0011 |
| `group_a` | str | NEW @ 0011 |
| `group_b` | str? | NEW @ 0011 |
| `n_a` | int | NEW @ 0011 |
| `n_b` | int? | NEW @ 0011 |
| `value_a` | real | NEW @ 0011 |
| `value_b` | real? | NEW @ 0011 |
| `interval_low` | real? | NEW @ 0011 |
| `interval_high` | real? | NEW @ 0011 |
| `date_range_start` | utc | NEW @ 0011 |
| `date_range_end` | utc | NEW @ 0011 |
| `content_ids_json` | json | NEW @ 0011 |
| `excluded_outliers` | int | NEW @ 0011 |

Indexes: (recommendation_id)

### `recommendation_feedback`  — NEW (target slot 0011)

User response; links accepted recommendations to content that used them.

| Column | Type / default | Origin |
|---|---|---|
| `recommendation_id` | fk:recommendations | NEW @ 0011 |
| `user_id` | fk:users | NEW @ 0011 |
| `action` | enum(accepted|rejected|edited|ignored|tested) | NEW @ 0011 |
| `note` | text? | NEW @ 0011 |
| `applied_to_content_id` | fk:published_contents? | NEW @ 0011 |

Indexes: (recommendation_id)

### `experiments`  — NEW (target slot 0011)

Controlled test of a recommendation.

| Column | Type / default | Origin |
|---|---|---|
| `recommendation_id` | fk:recommendations? | NEW @ 0011 |
| `social_account_id` | fk:social_accounts | NEW @ 0011 |
| `spec_json` | json | NEW @ 0011 |
| `status` | enum(planned|running|completed|cancelled) | NEW @ 0011 |
| `result_json` | json? | NEW @ 0011 |
| `started_at` | utc? | NEW @ 0011 |
| `completed_at` | utc? | NEW @ 0011 |

### `experiment_observations`  — NEW (target slot 0011)

Content assigned to an experiment arm with its outcome snapshot.

| Column | Type / default | Origin |
|---|---|---|
| `experiment_id` | fk:experiments | NEW @ 0011 |
| `published_content_id` | fk:published_contents | NEW @ 0011 |
| `arm` | enum(control|variant) | NEW @ 0011 |
| `outcome_snapshot_id` | fk:analytics_snapshots? | NEW @ 0011 |

Unique: (experiment_id, published_content_id)

## Domain: automation

### `automation_policies`  — NEW (target slot 0002)

Configured automation level and guard-rails (AUTOMATION_POLICIES.md).

| Column | Type / default | Origin |
|---|---|---|
| `owner_user_id` | fk:users | NEW @ 0002 |
| `name` | str | NEW @ 0002 |
| `level` | enum(manual|assisted|review_and_publish|conditional|full) | NEW @ 0002 |
| `scope_json` | json | NEW @ 0002 |
| `limits_json` | json | NEW @ 0002 |
| `enabled` | bool | NEW @ 0002 |
| `paused_at` | utc? | NEW @ 0002 |

Unique: (owner_user_id, name)

## Domain: migration

### `legacy_import_records`  — NEW (target slot 0012)

Idempotent record of imported legacy files (history.json, distribution_history.json, clips_state.json, token files).

| Column | Type / default | Origin |
|---|---|---|
| `source_kind` | enum(history|distribution_history|clips_state|tokens|media) | NEW @ 0012 |
| `source_path_hash` | sha256 | NEW @ 0012 |
| `source_sha256` | sha256 | NEW @ 0012 |
| `entity_counts_json` | json | NEW @ 0012 |
| `imported_at` | utc | NEW @ 0012 |
| `original_retained` | bool=true | NEW @ 0012 |

Unique: (source_kind, source_sha256)

> Originals are never deleted by the importer; token files are copied into the OS vault and the DB records only that it happened.

## Entity disposition (every entity named in the product specification)

| Entity | Disposition |
|---|---|
| MediaAsset | `media_assets` |
| MediaProbe | `media_probes` |
| MediaThumbnail | `media_thumbnails` |
| MediaProxy | `media_proxies` |
| MediaMetadata | FOLDED into media_assets.metadata_json/tags_json |
| MediaAnalysis | `analysis_runs (+typed result tables)` |
| MediaFingerprint | `media_fingerprints` |
| MediaSourceReference | `media_source_references` |
| Transcript | `transcripts` |
| TranscriptSegment | `transcript_segments` |
| Speaker | `speakers` |
| Scene | `scenes` |
| Shot | `shots` |
| AudioAnalysis | `audio_analyses` |
| VisualFeature | `visual_features` |
| AnalysisRun | `analysis_runs` |
| EditProject | `edit_projects` |
| EditProjectVersion | `edit_project_versions` |
| Timeline | JSON document in edit_project_versions.timeline_json |
| TimelineTrack | JSON in timeline_json (indexed via project_asset_usage) |
| TimelineClip | JSON in timeline_json (indexed via project_asset_usage) |
| TimelineTransition | JSON in timeline_json |
| TimelineEffect | JSON in timeline_json |
| TimelineKeyframe | JSON in timeline_json |
| Caption | JSON (CaptionClip) in timeline_json |
| EditDecision | `edit_decisions` |
| RenderProfile | `render_profiles` |
| RenderArtifact | `render_artifacts` |
| QualityReport | `quality_reports` |
| StyleProfile | `style_profiles` |
| StyleProfileVersion | `style_profile_versions` |
| StyleReference | `style_references` |
| StyleObservation | `style_observations` |
| StyleProfileChange | `style_profile_changes` |
| ClipAnalysis | `clip_analyses` |
| ClipCandidate | `clip_candidates` |
| ClipScore | `clip_scores` |
| ClipSelection | `clip_selections` |
| ClipRender | `clip_renders` |
| AIProviderConfig | `ai_provider_configs` |
| AIModelConfig | `ai_model_configs` |
| AIModelCapability | `ai_model_capabilities` |
| AITaskRouting | `ai_task_routing` |
| AIUsageRecord | `ai_usage_records` |
| DeveloperAppConfig | `developer_app_configs` |
| OAuthConnection | `oauth_connections` |
| SocialAccount | `social_accounts` |
| SocialAccountCapability | `social_account_capabilities` |
| PublishingJob | `publishing_jobs` |
| PublishingAttempt | `publishing_attempts` |
| PublishingResult | `publishing_results` |
| AnalyticsMetricDefinition | `analytics_metric_definitions` |
| AnalyticsSnapshot | `analytics_snapshots` |
| ContentPerformanceFeature | `content_performance_features` |
| ChannelBaseline | `channel_baselines` |
| ContentCohort | `content_cohorts` |
| Recommendation | `recommendations` |
| RecommendationEvidence | `recommendation_evidence` |
| RecommendationFeedback | `recommendation_feedback` |
| Experiment | `experiments` |
| ExperimentObservation | `experiment_observations` |
| User | `users` |
| UserSession | `user_sessions` |
| Workflow | `workflows` |
| Job | `jobs` |
| JobEvent | `job_events` |
| ContentItem | `content_items` |
| OAuthState | `oauth_states` |
| Credential | `credentials` |
| Settings | `app_settings` |
