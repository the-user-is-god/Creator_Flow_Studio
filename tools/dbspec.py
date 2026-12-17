"""Target database specification as DATA. Validated against the real C-flow models by build_docs.py.

Column shorthand: id=str(32) uuid-hex PK | fk:<table> | str | text | int | real | bool | utc | json | enum(a|b) | sha256 | relpath
Every table has created_at/updated_at (utc) unless noted. 'keep' = columns that already exist in C-flow migration 0001.
status: KEEP (unchanged) | EXTEND (additive columns only) | NEW
mig: migration slot in MIGRATION_PLAN.md (0002 .. 0013)
"""
T = {}

def t(name, status, domain, purpose, mig=None, keep=(), add=(), cols=(), uniq=(), idx=(), notes=""):
    T[name] = dict(status=status, domain=domain, purpose=purpose, mig=mig, keep=list(keep), add=list(add), cols=list(cols),
                   uniq=list(uniq), idx=list(idx), notes=notes)

# ------------------------------------------------------------------ EXISTING (verified against C-flow 0001)
t("users", "EXTEND", "identity", "Local owner and (later) team members.", "0013",
  keep="id username password_hash is_active is_owner created_at updated_at".split(),
  add=["role:enum(owner|admin|editor|viewer)=owner", "display_name:str?"], notes="Team capability is P3; v1 is single-owner. role defaults to owner so existing rows stay valid.")
t("user_sessions", "KEEP", "identity", "Server-side sessions (token hashes only).",
  keep="id user_id token_hash csrf_token_hash created_at expires_at revoked_at".split())
t("workflows", "KEEP", "engine", "Mirror of the static WorkflowRegistry.",
  keep="id workflow_key name description version enabled input_schema_json created_at updated_at".split())
t("jobs", "EXTEND", "engine", "Execution record owned by the C-flow supervisor.", "0002",
  keep="id owner_user_id workflow_id status config_snapshot input_paths requested_targets output_directory progress current_stage error_code error_message attempt_count worker_pid worker_marker has_external_side_effects started_at finished_at created_at updated_at".split(),
  add=["parent_job_id:fk:jobs?", "priority:int=0"],
  notes="Entity links go through job_links (no per-entity nullable FKs). input_paths currently stores ABSOLUTE resolved paths: new jobs store asset ids in job_links and keep input_paths for legacy/read-only compatibility (see SECURITY_AND_PRIVACY.md).")
t("job_events", "KEEP", "engine", "Append-only structured events; id is the SSE resume cursor.",
  keep="id job_id event_type stage progress message payload_json created_at".split())
t("content_items", "EXTEND", "media", "Library entry for a producible/publishable item. Retained; file registry moves to media_assets.", "0002",
  keep="id owner_user_id title description media_type file_path thumbnail_path duration width height metadata_json source_job_id created_at updated_at".split(),
  add=["media_asset_id:fk:media_assets?"],
  notes="Backfilled: one media_assets row per existing content_items row. file_path stays valid; new code reads via media_asset_id.")
t("social_accounts", "EXTEND", "social", "A connected destination (YouTube channel, FB Page, IG professional account, TikTok account).", "0008",
  keep="id owner_user_id provider provider_account_id display_name username avatar_url status capabilities_json created_at updated_at".split(),
  add=["developer_app_config_id:fk:developer_app_configs?", "timezone:str?"],
  notes="capabilities_json is superseded by social_account_capabilities rows; kept as a denormalised cache for the UI.")
t("oauth_connections", "EXTEND", "social", "Token metadata per account. Secret lives in the OS vault.", "0008",
  keep="id social_account_id credential_reference granted_scopes token_expires_at refresh_status connected_at last_refreshed_at".split(),
  add=["refresh_token_rotated_at:utc?", "revoked_at:utc?", "last_error_code:str?"])
t("oauth_states", "EXTEND", "social", "Single-use authorization transactions (hash only).", "0008",
  keep="id state_hash provider user_id code_verifier_reference redirect_uri created_at expires_at consumed_at".split(),
  add=["developer_app_config_id:fk:developer_app_configs?", "social_account_id:fk:social_accounts?"], notes="social_account_id set on reconnect flows.")
t("credentials", "EXTEND", "social", "Registry of vault references (no secret material).", "0008",
  keep="id owner_user_id provider secret_reference encryption_version created_at updated_at".split(),
  add=["kind:enum(oauth_tokens|client_secret|api_key|master_key_check)=oauth_tokens", "last_verified_at:utc?"])
t("publishing_jobs", "EXTEND", "social", "One logical publication to one destination (idempotent).", "0009",
  keep="id content_item_id social_account_id platform status idempotency_key remote_post_id caption scheduled_at published_at attempt_count retry_classification last_error created_at updated_at".split(),
  add=["render_artifact_id:fk:render_artifacts?", "request_json:json?", "metadata_sha256:sha256?", "approval_state:enum(not_required|pending|approved|rejected)=not_required",
       "approved_by_user_id:fk:users?", "approved_at:utc?", "automation_policy_id:fk:automation_policies?"],
  notes="status vocabulary is extended (see PUBLISHING_AND_SCHEDULING.md): adds preflight_blocked, needs_reconcile.")
t("publishing_attempts", "EXTEND", "social", "Every network attempt, including ambiguous ones.", "0009",
  keep="id publishing_job_id attempt_number started_at finished_at outcome error_code error_message remote_post_id".split(),
  add=["http_status:int?", "phase:enum(preflight|upload|finalize|status_poll|reconcile)?", "request_fingerprint:str?"])
t("schedules", "EXTEND", "engine", "Persisted schedules (workflow or publishing target).", "0012",
  keep="id workflow_id publishing_job_id enabled schedule_expression timezone next_run_at last_run_at created_at updated_at".split(),
  add=["misfire_policy:enum(skip|run_once|run_all_capped)=skip", "automation_policy_id:fk:automation_policies?", "last_job_id:fk:jobs?"])
t("app_settings", "KEEP", "engine", "Key/value settings (including the automation kill switch).",
  keep="id key value_json updated_at".split())

# ------------------------------------------------------------------ MEDIA
t("media_assets", "NEW", "media", "Registry of every media file (source, reference, generated, clip, export, proxy, thumbnail). Files stay on disk.", "0003",
  cols=["owner_user_id:fk:users", "media_kind:enum(video|audio|image|subtitle|other)", "role:enum(source|reference|generated|clip|export|thumbnail|proxy|b_roll|music|sfx)",
        "file_path:relpath", "sha256:sha256", "size_bytes:int", "original_filename:str", "imported_at:utc", "immutable:bool=true",
        "parent_asset_id:fk:media_assets?", "rights_declared:bool=false", "tags_json:json", "metadata_json:json", "file_state:enum(present|missing|deleted)=present", "deleted_at:utc?"],
  uniq=[("owner_user_id", "file_path")], idx=[("sha256",), ("role", "media_kind"), ("parent_asset_id",)],
  notes="MediaMetadata is NOT a separate table: it is metadata_json + tags_json (no independent lifecycle or queries). Deduplication = same sha256 -> link, do not copy.")
t("media_probes", "NEW", "media", "ffprobe result per asset (MediaProbe contract).", "0003",
  cols=["asset_id:fk:media_assets", "probe_json:json", "probe_tool:str", "duration_seconds:real", "has_video:bool", "has_audio:bool", "variable_frame_rate:bool", "probed_at:utc"],
  idx=[("asset_id",)])
t("media_thumbnails", "NEW", "media", "Generated stills for an asset.", "0003",
  cols=["asset_id:fk:media_assets", "thumb_asset_id:fk:media_assets", "at_frame:int", "width:int", "height:int", "purpose:enum(grid|poster|candidate|publish)"], idx=[("asset_id",)])
t("media_proxies", "NEW", "media", "Low-resolution editing/preview proxies.", "0003",
  cols=["asset_id:fk:media_assets", "proxy_asset_id:fk:media_assets", "profile:str", "width:int", "height:int", "status:enum(pending|ready|failed)"], uniq=[("asset_id", "profile")])
t("media_fingerprints", "NEW", "media", "Integrity and near-duplicate fingerprints.", "0003",
  cols=["asset_id:fk:media_assets", "kind:enum(sha256|video_phash|audio_chroma)", "value:str"], uniq=[("asset_id", "kind")], idx=[("kind", "value")])
t("media_source_references", "NEW", "media", "Where an asset came from (provenance, rights).", "0003",
  cols=["asset_id:fk:media_assets", "origin_type:enum(local_import|job_artifact|generated|derived)", "origin_ref:str?", "origin_job_id:fk:jobs?", "rights_note:text?", "attested_at:utc?"],
  idx=[("asset_id",)], notes="No URL-download origin in v1 (no scraping of third-party platforms).")

# ------------------------------------------------------------------ ANALYSIS
t("analysis_runs", "NEW", "analysis", "One execution of an analyzer on an asset; records engine and whether it ran locally.", "0004",
  cols=["asset_id:fk:media_assets", "analysis_type:enum(probe|transcription|scene|audio|visual|reference|clip)", "engine:str", "engine_version:str?", "location:enum(local|external)",
        "params_json:json", "params_sha256:sha256", "status:enum(running|completed|failed)", "result_ref:str?", "job_id:fk:jobs?", "ai_usage_record_id:fk:ai_usage_records?", "started_at:utc", "finished_at:utc?"],
  idx=[("asset_id", "analysis_type")], uniq=[("asset_id", "analysis_type", "params_sha256")], notes="Unique (asset, type, params hash) = analysis cache key.")
t("transcripts", "NEW", "analysis", "Transcript header (Transcript contract).", "0004",
  cols=["asset_id:fk:media_assets", "analysis_run_id:fk:analysis_runs", "language:str?", "engine:str", "engine_location:enum(local|external)", "segment_count:int"], idx=[("asset_id",)])
t("transcript_segments", "NEW", "analysis", "Sentence/utterance segments; word timings stored as JSON (words are only read within a segment).", "0004",
  cols=["transcript_id:fk:transcripts", "seg_index:int", "start_ms:int", "end_ms:int", "text:text", "speaker_id:fk:speakers?", "words_json:json", "is_sentence_end:bool"],
  uniq=[("transcript_id", "seg_index")], idx=[("transcript_id", "start_ms")], notes="No created_at/updated_at (immutable rows).")
t("speakers", "NEW", "analysis", "Diarized or user-labelled speakers per transcript.", "0004",
  cols=["transcript_id:fk:transcripts", "speaker_key:str", "label:str?", "identification:enum(diarization|user_assigned|unknown)"], uniq=[("transcript_id", "speaker_key")])
t("shots", "NEW", "analysis", "Detected shots (frame-based).", "0004",
  cols=["asset_id:fk:media_assets", "analysis_run_id:fk:analysis_runs", "shot_index:int", "start_frame:int", "end_frame:int", "boundary_type:enum(cut|fade|dissolve|wipe|unknown)", "boundary_confidence:real", "features_json:json"],
  uniq=[("analysis_run_id", "shot_index")], idx=[("asset_id", "start_frame")])
t("scenes", "NEW", "analysis", "Groups of shots.", "0004",
  cols=["asset_id:fk:media_assets", "analysis_run_id:fk:analysis_runs", "scene_index:int", "start_frame:int", "end_frame:int", "label:str?", "label_confidence:real"],
  uniq=[("analysis_run_id", "scene_index")])
t("audio_analyses", "NEW", "analysis", "Loudness, silence spans, speech/music activity.", "0004",
  cols=["asset_id:fk:media_assets", "analysis_run_id:fk:analysis_runs", "integrated_lufs:real?", "true_peak_db:real?", "silence_spans_json:json", "activity_json:json"], idx=[("asset_id",)])
t("visual_features", "NEW", "analysis", "Per-shot or sampled visual features (faces, motion, luma).", "0004",
  cols=["asset_id:fk:media_assets", "analysis_run_id:fk:analysis_runs", "at_frame:int", "feature_type:enum(face|motion|luma|text|saliency)", "value_json:json", "confidence:real"], idx=[("asset_id", "feature_type", "at_frame")])

# ------------------------------------------------------------------ EDITING
t("edit_projects", "NEW", "editing", "A named editing project; current_version points at the latest immutable version.", "0005",
  cols=["owner_user_id:fk:users", "name:str", "workflow:enum(video_production|video_editing|intelligent_clipping)", "status:enum(draft|planned|awaiting_review|approved|rendering|rendered|failed)",
        "current_version:int", "style_profile_version_id:fk:style_profile_versions?", "render_profile_id:fk:render_profiles?", "clip_candidate_id:fk:clip_candidates?", "archived_at:utc?"],
  idx=[("owner_user_id", "status")])
t("edit_project_versions", "NEW", "editing", "IMMUTABLE versions. The canonical EditTimeline JSON lives here and is hashed.", "0005",
  cols=["project_id:fk:edit_projects", "version:int", "parent_version:int?", "timeline_json:json", "timeline_sha256:sha256", "schema_version:str", "created_by:enum(ai|user|system)", "planned_by_job_id:fk:jobs?", "change_summary:text?"],
  uniq=[("project_id", "version")], notes="Deliberately NOT normalised into timeline/track/clip/transition/effect/keyframe/caption tables (see DATABASE.md §5). No updated_at: rows are never updated.")
t("project_asset_usage", "NEW", "editing", "Derived index: which assets each project version uses (provenance + safe-delete checks).", "0005",
  cols=["project_version_id:fk:edit_project_versions", "asset_id:fk:media_assets", "clip_count:int", "usage:enum(video|audio|overlay|caption_source)"],
  uniq=[("project_version_id", "asset_id", "usage")], idx=[("asset_id",)], notes="Rebuilt from timeline_json on every version save; never edited by hand.")
t("edit_decisions", "NEW", "editing", "Reviewable AI/rule/user decisions with rationale (EditDecision contract).", "0005",
  cols=["project_version_id:fk:edit_project_versions", "decision_key:str", "type:str", "source:enum(ai|rule|user|style_profile)", "clip_ids_json:json", "rationale:text", "confidence:real", "evidence_json:json", "ai_usage_record_id:fk:ai_usage_records?", "review_state:enum(unreviewed|accepted|rejected|modified)=unreviewed"],
  uniq=[("project_version_id", "decision_key")])
t("render_profiles", "NEW", "editing", "Reusable output settings (RenderProfile contract).", "0005",
  cols=["owner_user_id:fk:users?", "name:str", "profile_json:json", "target_platform:str", "is_preview:bool", "is_builtin:bool"], uniq=[("owner_user_id", "name")])
t("render_artifacts", "NEW", "editing", "Rendered outputs with full lineage (RenderArtifact contract).", "0005",
  cols=["project_id:fk:edit_projects", "project_version:int", "render_profile_id:fk:render_profiles", "job_id:fk:jobs", "asset_id:fk:media_assets", "timeline_sha256:sha256", "renderer_json:json", "duration_frames:int", "width:int", "height:int", "is_preview:bool", "clip_candidate_id:fk:clip_candidates?"],
  idx=[("project_id", "project_version"), ("job_id",)],
  notes="The QualityReport is found via quality_reports.artifact_id (a back-pointer column here would create a circular FK).")
t("quality_reports", "NEW", "editing", "QC result per artifact (QualityReport contract); checks stored as JSON.", "0005",
  cols=["artifact_id:fk:render_artifacts", "passed:bool", "checks_json:json", "tools_json:json"], idx=[("artifact_id",)])

# ------------------------------------------------------------------ STYLE
t("style_profiles", "NEW", "style", "Profile identity; current_version -> style_profile_versions.", "0006",
  cols=["owner_user_id:fk:users", "name:str", "description:text", "current_version:int", "archived_at:utc?"], uniq=[("owner_user_id", "name")])
t("style_profile_versions", "NEW", "style", "IMMUTABLE versions (StyleProfileVersion contract). Rollback creates a NEW version.", "0006",
  cols=["profile_id:fk:style_profiles", "version:int", "parent_version:int?", "profile_json:json", "schema_version:str", "created_by:enum(analysis|user|rollback|import)", "change_summary:text", "user_approved:bool", "rolled_back_to:int?"],
  uniq=[("profile_id", "version")])
t("reference_analyses", "NEW", "style", "ReferenceAnalysis documents.", "0006",
  cols=["asset_id:fk:media_assets", "analysis_run_id:fk:analysis_runs", "analysis_json:json", "schema_version:str"], idx=[("asset_id",)])
t("style_references", "NEW", "style", "Links profiles to the reference analyses/assets they came from.", "0006",
  cols=["profile_id:fk:style_profiles", "reference_analysis_id:fk:reference_analyses", "used_in_version:int"], uniq=[("profile_id", "reference_analysis_id")])
t("style_observations", "NEW", "style", "Queryable per-property observations (measured/estimated/unknown, confidence).", "0006",
  cols=["reference_analysis_id:fk:reference_analyses", "property_path:str", "status:enum(measured|estimated|unknown)", "confidence:real", "value_json:json", "observations_json:json"],
  uniq=[("reference_analysis_id", "property_path")])
t("style_profile_changes", "NEW", "style", "Field-level change log between versions (who/what/why).", "0006",
  cols=["profile_id:fk:style_profiles", "from_version:int", "to_version:int", "json_pointer:str", "old_value_json:json", "new_value_json:json", "actor:enum(analysis|user|rollback)"], idx=[("profile_id", "to_version")])

# ------------------------------------------------------------------ CLIPPING
t("clip_analyses", "NEW", "clipping", "One candidate-generation run over a long source.", "0007",
  cols=["source_asset_id:fk:media_assets", "transcript_id:fk:transcripts?", "job_id:fk:jobs", "weights_json:json", "config_json:json", "status:enum(running|completed|failed)", "candidate_count:int"], idx=[("source_asset_id",)])
t("clip_candidates", "NEW", "clipping", "Proposed segments (ClipCandidate contract).", "0007",
  cols=["analysis_id:fk:clip_analyses", "source_asset_id:fk:media_assets", "start_ticks:int", "end_ticks:int", "ticks_scale:int=90000", "seg_start:int", "seg_end:int", "starts_on_sentence:bool", "ends_on_sentence:bool", "title:str", "hook_text:text", "total_score:real", "rank:int", "status:enum(proposed|selected|rejected|rendered)", "user_adjusted_bounds:bool", "platform_fit_json:json", "keywords_json:json"],
  idx=[("analysis_id", "rank")])
t("clip_scores", "NEW", "clipping", "One row per scoring dimension (transparent breakdown).", "0007",
  cols=["candidate_id:fk:clip_candidates", "dimension:str", "value:real", "weight:real", "method:enum(heuristic|model|measured|historical)", "confidence:real", "rationale:text", "evidence_json:json"], uniq=[("candidate_id", "dimension")])
t("clip_selections", "NEW", "clipping", "User/automation decisions on candidates (audit trail).", "0007",
  cols=["candidate_id:fk:clip_candidates", "decision:enum(selected|rejected|adjusted)", "decided_by:enum(user|automation_policy)", "decided_by_user_id:fk:users?", "automation_policy_id:fk:automation_policies?", "old_bounds_json:json?", "new_bounds_json:json?", "note:text?"], idx=[("candidate_id",)])
t("clip_renders", "NEW", "clipping", "Candidate -> project version -> artifact lineage.", "0007",
  cols=["candidate_id:fk:clip_candidates", "project_id:fk:edit_projects", "project_version:int", "artifact_id:fk:render_artifacts?", "status:enum(planned|rendering|rendered|failed)"], idx=[("candidate_id",)])

# ------------------------------------------------------------------ AI
t("ai_provider_configs", "NEW", "ai", "Provider endpoints (no keys). Key referenced by vault ref.", "0010",
  cols=["owner_user_id:fk:users", "name:str", "provider_type:enum(local|openai_compatible|openrouter|nvidia|custom)", "endpoint_url:str", "locality:enum(local|external)", "vault_ref:str?", "enabled:bool", "config_version:int", "last_health_status:enum(ok|degraded|down|unknown)=unknown", "last_health_at:utc?", "data_disclosure_acknowledged_at:utc?"],
  uniq=[("owner_user_id", "name")], notes="data_disclosure_acknowledged_at must be set before any external provider receives media or transcripts.")
t("ai_model_configs", "NEW", "ai", "Models offered by a provider.", "0010",
  cols=["provider_id:fk:ai_provider_configs", "model_id:str", "display_name:str?", "context_tokens:int?", "cost_input_per_mtok:real?", "cost_output_per_mtok:real?", "enabled:bool"], uniq=[("provider_id", "model_id")])
t("ai_model_capabilities", "NEW", "ai", "Verified capability flags per model.", "0010",
  cols=["model_config_id:fk:ai_model_configs", "capability:enum(text|json_output|vision|audio_understanding|transcription|embeddings|tool_use)", "verified:bool", "verified_at:utc?"], uniq=[("model_config_id", "capability")])
t("ai_task_routing", "NEW", "ai", "Which model handles which task; local-only and fallback rules.", "0010",
  cols=["owner_user_id:fk:users", "task:enum(script_generation|fact_checking|video_understanding|reference_analysis|scene_classification|clip_ranking|metadata_suggestion|performance_analysis|transcription)", "model_config_id:fk:ai_model_configs", "fallback_model_config_id:fk:ai_model_configs?", "local_only:bool", "latency_cost_preference:enum(quality|balanced|cost|speed)"],
  uniq=[("owner_user_id", "task")])
t("ai_usage_records", "NEW", "ai", "Every model call: what data class left the device, tokens, cost estimate. Prompts/responses are NOT stored by default.", "0010",
  cols=["owner_user_id:fk:users", "model_config_id:fk:ai_model_configs", "task:str", "job_id:fk:jobs?", "locality:enum(local|external)", "data_classes_json:json", "input_tokens:int?", "output_tokens:int?", "cost_estimate_usd:real?", "latency_ms:int?", "status:enum(ok|error)"],
  idx=[("job_id",), ("locality", "created_at")])

# ------------------------------------------------------------------ SOCIAL (new)
t("developer_app_configs", "NEW", "social", "Layer 1: customer's own developer app metadata (DeveloperAppConfig contract). Secrets only in vault.", "0008",
  cols=["owner_user_id:fk:users", "platform:enum(youtube|instagram|facebook|tiktok)", "integration_mode:enum(byo)", "client_id:str", "app_id:str?", "client_secret_vault_ref:str?", "redirect_uri:str", "redirect_kind:enum(loopback|custom_scheme|https_registered)", "pkce:enum(required|supported|unsupported)", "configured_scopes_json:json", "verification_status:enum(unverified|testing_mode|in_review|verified|unknown)", "api_products_json:json", "version:int"],
  uniq=[("owner_user_id", "platform", "client_id")])
t("social_account_capabilities", "NEW", "social", "Layer 3: per (account, operation) status with a reason.", "0008",
  cols=["account_id:fk:social_accounts", "operation:enum(read_profile|list_videos|read_analytics|publish_video)", "status:str", "reason:text", "required_scopes_json:json", "granted_scopes_json:json", "limits_json:json", "checked_at:utc", "evidence:enum(api_probe|scope_check|static_rule|user_reported)"],
  uniq=[("account_id", "operation")])
t("publishing_results", "NEW", "social", "CONFIRMED outcome of a publishing job (0..1 per job). Absence = not confirmed.", "0009",
  cols=["publishing_job_id:fk:publishing_jobs", "remote_post_id:str", "permalink:str?", "confirmed_at:utc", "confirmed_by:enum(api_response|status_poll|reconciliation|manual)", "raw_status:str?"], uniq=[("publishing_job_id",)])
t("published_contents", "NEW", "analytics", "Identity of what is live on a platform; the join point for analytics and learning.", "0009",
  cols=["publishing_job_id:fk:publishing_jobs", "render_artifact_id:fk:render_artifacts?", "social_account_id:fk:social_accounts", "platform:str", "remote_post_id:str", "permalink:str?", "published_at:utc", "timezone:str", "title:str", "description:text", "hashtags_json:json", "topic:str?", "format:str?", "duration_ms:int", "aspect_ratio:str", "style_profile_version_id:fk:style_profile_versions?", "origin:enum(creatorflow|imported)=creatorflow"],
  uniq=[("social_account_id", "remote_post_id")], idx=[("social_account_id", "published_at")], notes="origin=imported lets channel history from before CreatorFlow be analysed (read-only).")

# ------------------------------------------------------------------ ANALYTICS / INTELLIGENCE
t("analytics_metric_definitions", "NEW", "analytics", "Original platform metric names + definitions + API version (never silently merged).", "0011",
  cols=["platform:str", "platform_metric_name:str", "definition:text", "unit:str?", "api_source:str", "api_version:str?", "normalized_name:str?", "normalization_note:text?"], uniq=[("platform", "platform_metric_name", "api_version")])
t("analytics_snapshots", "NEW", "analytics", "One observation of a post's metrics at a time/window (AnalyticsSnapshot contract). Append-only.", "0011",
  cols=["published_content_id:fk:published_contents", "social_account_id:fk:social_accounts", "observed_at:utc", "window:enum(1d|7d|28d|lifetime|custom)", "content_age_hours:real", "api_source:str", "collection_status:enum(complete|partial|failed)", "missing_reason:text?", "job_id:fk:jobs?"],
  uniq=[("published_content_id", "window", "observed_at")], idx=[("published_content_id", "window")], notes="No updated_at: snapshots are never edited.")
t("analytics_snapshot_metrics", "NEW", "analytics", "Metric values per snapshot (rows, so they can be queried).", "0011",
  cols=["snapshot_id:fk:analytics_snapshots", "definition_id:fk:analytics_metric_definitions", "value:real", "availability:enum(available|unavailable|restricted)"], uniq=[("snapshot_id", "definition_id")], idx=[("definition_id",)])
t("content_performance_features", "NEW", "analytics", "Content/edit feature vector for a published item.", "0011",
  cols=["published_content_id:fk:published_contents", "hook_type:str?", "topic:str?", "duration_ms:int", "cuts_per_minute:real?", "caption_words_per_minute:real?", "caption_density:real?", "has_music:bool?", "extra_json:json", "extracted_from:enum(timeline|reference_analysis|transcript|manual)"],
  uniq=[("published_content_id",)])
t("channel_baselines", "NEW", "analytics", "Per account/platform/format baseline per metric and window.", "0011",
  cols=["social_account_id:fk:social_accounts", "platform:str", "format:str", "metric_definition_id:fk:analytics_metric_definitions", "window:str", "n:int", "median:real?", "p25:real?", "p75:real?", "computed_at:utc", "period_start:utc", "period_end:utc"],
  uniq=[("social_account_id", "format", "metric_definition_id", "window", "period_end")])
t("content_cohorts", "NEW", "analytics", "Saved comparison groups (definition = typed filter, not free SQL).", "0011",
  cols=["social_account_id:fk:social_accounts", "name:str", "definition_json:json", "member_count:int", "computed_at:utc"])
t("content_cohort_members", "NEW", "analytics", "Cohort membership snapshot.", "0011",
  cols=["cohort_id:fk:content_cohorts", "published_content_id:fk:published_contents"], uniq=[("cohort_id", "published_content_id")])
t("recommendations", "NEW", "analytics", "Explainable recommendations (Recommendation contract).", "0011",
  cols=["social_account_id:fk:social_accounts", "platform:str", "category:str", "statement:text", "reasoning:text", "sample_size:int", "comparison_group:text", "confidence:enum(low|low_medium|medium|high)", "evidence_type:enum(correlational|experimental)", "limitations_json:json", "trade_offs_json:json", "suggested_experiment_json:json?", "status:enum(proposed|accepted|rejected|edited|ignored|testing|evaluated)", "superseded_by_id:fk:recommendations?", "generated_by_job_id:fk:jobs?"],
  idx=[("social_account_id", "status")])
t("recommendation_evidence", "NEW", "analytics", "Evidence rows backing a recommendation.", "0011",
  cols=["recommendation_id:fk:recommendations", "evidence_type:str", "metric_definition_id:fk:analytics_metric_definitions", "window:str", "group_a:str", "group_b:str?", "n_a:int", "n_b:int?", "value_a:real", "value_b:real?", "interval_low:real?", "interval_high:real?", "date_range_start:utc", "date_range_end:utc", "content_ids_json:json", "excluded_outliers:int"],
  idx=[("recommendation_id",)])
t("recommendation_feedback", "NEW", "analytics", "User response; links accepted recommendations to content that used them.", "0011",
  cols=["recommendation_id:fk:recommendations", "user_id:fk:users", "action:enum(accepted|rejected|edited|ignored|tested)", "note:text?", "applied_to_content_id:fk:published_contents?"], idx=[("recommendation_id",)])
t("experiments", "NEW", "analytics", "Controlled test of a recommendation.", "0011",
  cols=["recommendation_id:fk:recommendations?", "social_account_id:fk:social_accounts", "spec_json:json", "status:enum(planned|running|completed|cancelled)", "result_json:json?", "started_at:utc?", "completed_at:utc?"])
t("experiment_observations", "NEW", "analytics", "Content assigned to an experiment arm with its outcome snapshot.", "0011",
  cols=["experiment_id:fk:experiments", "published_content_id:fk:published_contents", "arm:enum(control|variant)", "outcome_snapshot_id:fk:analytics_snapshots?"], uniq=[("experiment_id", "published_content_id")])

# ------------------------------------------------------------------ AUTOMATION, LEGACY, SUPPORT
t("automation_policies", "NEW", "automation", "Configured automation level and guard-rails (AUTOMATION_POLICIES.md).", "0012",
  cols=["owner_user_id:fk:users", "name:str", "level:enum(manual|assisted|review_and_publish|conditional|full)", "scope_json:json", "limits_json:json", "enabled:bool", "paused_at:utc?"], uniq=[("owner_user_id", "name")])
t("job_links", "NEW", "engine", "Generic job <-> entity links (replaces per-entity nullable FKs on jobs).", "0002",
  cols=["job_id:fk:jobs", "entity_type:enum(media_asset|edit_project|render_artifact|clip_analysis|style_profile|publishing_job|analytics_snapshot|recommendation)", "entity_id:str", "role:enum(input|output|subject)"],
  uniq=[("job_id", "entity_type", "entity_id", "role")], idx=[("entity_type", "entity_id")])
t("legacy_import_records", "NEW", "migration", "Idempotent record of imported legacy files (history.json, distribution_history.json, clips_state.json, token files).", "0013",
  cols=["source_kind:enum(history|distribution_history|clips_state|tokens|media)", "source_path_hash:sha256", "source_sha256:sha256", "entity_counts_json:json", "imported_at:utc", "original_retained:bool=true"], uniq=[("source_kind", "source_sha256")],
  notes="Originals are never deleted by the importer; token files are copied into the OS vault and the DB records only that it happened.")

# ------------------------------------------------------------------ migration slots (topologically valid; checked by build_db_docs.py)
GROUPS = {
    "0002": ["job_links", "automation_policies", "jobs"],
    "0003": ["media_assets", "media_probes", "media_thumbnails", "media_proxies", "media_fingerprints", "media_source_references", "content_items"],
    "0004": ["ai_provider_configs", "ai_model_configs", "ai_model_capabilities", "ai_task_routing", "ai_usage_records"],
    "0005": ["analysis_runs", "transcripts", "transcript_segments", "speakers", "shots", "scenes", "audio_analyses", "visual_features"],
    "0006": ["style_profiles", "style_profile_versions", "reference_analyses", "style_references", "style_observations", "style_profile_changes"],
    "0007": ["clip_analyses", "clip_candidates", "clip_scores", "clip_selections"],
    "0008": ["render_profiles", "edit_projects", "edit_project_versions", "project_asset_usage", "edit_decisions", "render_artifacts", "quality_reports", "clip_renders"],
    "0009": ["developer_app_configs", "social_accounts", "social_account_capabilities", "oauth_connections", "oauth_states", "credentials"],
    "0010": ["publishing_jobs", "publishing_attempts", "publishing_results", "published_contents", "schedules"],
    "0011": ["analytics_metric_definitions", "analytics_snapshots", "analytics_snapshot_metrics", "content_performance_features", "channel_baselines",
             "content_cohorts", "content_cohort_members", "recommendations", "recommendation_evidence", "recommendation_feedback", "experiments", "experiment_observations"],
    "0012": ["users", "legacy_import_records"],
}

# Tables implemented so far (Alembic revision 0002 "editing slice" in C-flow). Columns still deferred are those whose FK target table does not exist yet.
IMPLEMENTED_SLICE = ["media_assets", "style_profiles", "style_profile_versions", "reference_analyses", "clip_analyses", "clip_candidates", "clip_scores",
                     "render_profiles", "edit_projects", "edit_project_versions", "edit_decisions", "render_artifacts", "quality_reports"]
