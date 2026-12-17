# Publishing and Scheduling
*Version 0.3. **[P]** except the existing primitives: `has_external_side_effects`, confirmation-gated retry, `publishing_jobs.idempotency_key` unique constraint (model only).*
## 1. One job per destination
`PublishingRequest` (render artifact, account, platform, metadata, schedule, idempotency key = hash of artifact+account+metadata version, approval) → `publishing` workflow. A destination's failure never affects others.
## 2. Preflight (before any network upload)
account connected and token valid · capability `ready` for `publish_video` · QC passed · artifact meets platform limits (duration, size, aspect) · metadata complete incl. disclosures (`contains_synthetic_media`, `paid_product_placement` — **required explicit value for YouTube**, TikTok branded content) · quota available · policy allows. Failure → `preflight_blocked` with the capability reason; nothing is uploaded.
## 3. State machine
`pending → queued → preflight_blocked | publishing → published | failed_retryable | failed_permanent | ambiguous → needs_reconcile | authorization_failed | unsupported`.
## 4. Ambiguity (never guess)
Uncertain = the **final** publish/commit call timed out, connection dropped, or returned an unparsable result. Then: record attempt `phase=finalize`, status `ambiguous`; **do not retry**; run `reconcile_uncertain_result()` (list recent posts by the account / query the container or upload status, match on idempotency token in title/description or platform id) → `published` (store `publishing_results`) or `failed_retryable` (proved absent) or leave `needs_reconcile` for the user. Only proven-absent allows a retry. (Mirrors the legacy `UploadError(retryable=False)` semantic, plus the missing reconciliation.)
## 5. Platform adapter interface
`validate_account, validate_media, validate_metadata, publish, get_publish_status, reconcile_uncertain_result, refresh_account_capabilities`; uploads use resumable protocols where offered (Instagram resumable upload avoids needing a public URL).
## 6. Scheduling
`schedules` store IANA timezone + expression + `next_run_at` (UTC) + `misfire_policy` (default **skip**, never silently publish late content). A desktop scheduler runs only while the app runs (stated in UI); VPS mode covers unattended schedules. Restart-safety and duplicate-execution tests must pass before this is advertised. Daylight-saving rule: expressions evaluate in the schedule's zone; nonexistent local times run at the next valid instant, repeated times run once.
