# Software Requirements Specification — CreatorFlow Studio
**Version:** 0.2  
**Status:** Revised implementation baseline

## 1. System context

The default installation consists of:
- Tauri desktop shell and React/TypeScript UI;
- FastAPI local backend;
- local Python automation workers and editing engine;
- SQLite database;
- customer-controlled filesystem;
- OS credential vault;
- optional local AI inference endpoints;
- optional external AI provider APIs;
- social platform APIs accessed using app-level integration credentials and creator-specific OAuth authorization.

No central CreatorFlow application server is required for core local operation. A customer-owned VPS is an optional deployment target.

## 2. Functional requirements

### FR-001 Installation and diagnostics
Detect supported OS/runtime, Python, FFmpeg/FFprobe, storage permissions, available disk, GPU/VRAM where relevant, and required model dependencies. Explain failures and safe remediation.

### FR-002 Local data ownership
Allow the customer to select a data root. Store database, source media, generated media, style profiles, analytics snapshots, job records, logs, and backups beneath it. Secrets must be stored in the OS vault or a protected encrypted store, not as plaintext files.

### FR-003 AI provider configuration
Support provider adapters for LLM, transcription, TTS, image/video generation, embeddings, and other required capabilities. Each provider configuration must declare endpoint, model, credential reference, local/cloud classification, supported tasks, and data-transfer disclosure. Test connectivity and model capability before use.

### FR-004 Social integration configuration
Maintain a provider integration registry with:
- app/client identifier;
- credential reference where applicable;
- redirect/callback strategy;
- supported OAuth grant type and PKCE support;
- configured API products and scopes;
- app review/verification state;
- provider-specific restrictions;
- integration mode (publisher-managed app or customer BYO app).

Never ship a confidential client secret inside a distributed binary.

### FR-005 Creator OAuth authorization
For each creator account:
- launch the provider authorization flow;
- validate state and PKCE where supported;
- exchange authorization code using the provider-approved client type/flow;
- store access/refresh tokens securely;
- record granted scopes, account identity, expiry and authorization status;
- refresh tokens where permitted;
- support disconnect and provider revocation;
- request only the minimum scopes required for the selected features.

A connected account does not imply that every API feature is available.

### FR-006 Capability and eligibility preflight
Before publishing or analytics retrieval, check:
- app integration configured and approved for the requested API product;
- creator OAuth authorization present;
- required scopes granted;
- account type/ownership eligibility;
- content format and duration constraints;
- privacy/visibility support;
- current platform capability and quota state.

Return precise actionable statuses such as `needs_authorization`, `scope_missing`, `app_review_required`, `account_ineligible`, `unsupported_media`, `quota_exceeded`, and `ready`.

### FR-007 Reference-style ingestion
Accept a user-provided reference video or a previously edited output. Probe technical properties and derive a structured style profile containing, where detectable:
- aspect ratio and framing strategy;
- average shot length and cut rhythm;
- transition types and frequency;
- zoom/pan/reframe behavior;
- caption font/placement/size/density/highlighting;
- overlays, lower thirds, callouts and motion graphics;
- audio levels, music/speech balance and ducking;
- color treatment;
- intro/outro conventions;
- pacing and scene sequencing.

Show the extracted profile for user correction. Do not silently assume that visual analysis can perfectly infer editable source layers.

### FR-008 Style profile library
Store named, versioned style profiles locally. Profiles must be reusable, editable, duplicable, exportable and removable. Store source reference provenance and user-approved settings. A job must record the exact profile version used.

### FR-009 Source analysis
Analyze source media using configurable local/cloud components: metadata probe, transcript, timestamps, scene boundaries, silence, speakers, visual actions, object/scene cues, and candidate B-roll opportunities. Record which components ran locally and which used external services.

### FR-010 Edit planning
Generate a structured, deterministic edit decision list/timeline. The plan must include source ranges, output timing, crop/reframe, captions, overlays, transitions, audio operations, and asset references. The user can inspect and modify the plan before rendering.

### FR-011 Rendering and quality control
Render through local media tooling where possible. Run validation for output dimensions, codec, duration, audio clipping/loudness, caption bounds, black frames, missing media, and platform constraints. Preserve source files and processing provenance.

### FR-012 Clipping
Generate candidate segments with start/end, transcript, hook, context completeness, payoff, topic, duration, confidence and reason for ranking. Support user-defined scoring weights and channel-history-informed ranking. Preserve source-to-clip lineage.

### FR-013 Content library
List, filter, preview and manage source assets, edits, clips, thumbnails, metadata, style profile versions, and publish state.

### FR-014 Publishing
Create an independent publishing job per destination account. Store metadata mapping, idempotency key, attempts, remote post ID, permalink, result, and errors. Reconcile uncertain upload outcomes before retrying.

### FR-015 Scheduling
Persist schedules and timezone. Execute only while the local app/worker is running, unless deployed on a customer-owned always-on server. On restart, apply configurable misfire policy; do not burst-publish missed jobs by default.

### FR-016 Analytics retrieval
Retrieve only supported metrics through platform APIs with the required OAuth scopes and app access. Record metric name, definition, source API, time window, retrieval timestamp, account, content ID, and data freshness. Missing metrics must be labeled unavailable, not fabricated.

### FR-017 Channel learning and recommendations
Maintain local records connecting content features and editing choices to observed performance. Generate explainable recommendations with:
- supporting sample size and date range;
- relevant historical examples;
- metric definition and source;
- confidence/uncertainty;
- expected trade-offs;
- suggested test and success measure.

Recommendations must distinguish correlation from causation. The user can accept, reject, defer, or run an experiment. Store recommendation outcomes.

### FR-018 Smarter metadata
Recommend title/description/keyword/hashtag/topic options using channel history and current user-configured sources. Show evidence and avoid presenting stale historic tags as currently trending. Do not claim real-time trend knowledge unless a configured, permitted source was queried.

### FR-019 Job orchestration
Persist job state before execution. Run long tasks outside request handlers. Emit structured progress. Support cancellation where safe, retry, crash recovery, and per-stage logs. Never expose tokens in events or logs.

### FR-020 Backup, restore, export and deletion
Back up database, style profiles, workflow settings and manifests. Media may be included or backed up separately. Secrets are excluded unless separately exported through an encrypted, explicit process. Support restore validation and customer-controlled deletion.

### FR-021 Support diagnostics
Generate redacted diagnostic bundles only after customer approval. Remote access is off by default, time-limited, visible and revocable.

## 3. Security and non-functional requirements

### NFR-001 Local network security
Local API binds to loopback only. Validate Origin/Host, use CSRF protections where browser cookies are involved, protect against DNS rebinding, and require a local pairing/session mechanism for browser UI access. Do not expose arbitrary shell execution.

### NFR-002 Secret management
Use Windows Credential Manager, macOS Keychain, or Linux Secret Service/libsecret where available. If unavailable, use a documented encrypted fallback with key protection. Never commit credentials or embed confidential secrets in the app binary.

### NFR-003 OAuth client security
Treat distributed desktop apps as public clients. Use PKCE and provider-approved installed-app flows where available. Do not rely on a client secret embedded in a desktop application. If a provider requires a confidential client or HTTPS callback, provide a supported customer-BYO-app flow or explicitly document the need for a separately operated callback/token-exchange component. Do not quietly introduce a mandatory CreatorFlow-hosted backend.

### NFR-004 Data minimization
Send only the minimum media, transcript, metadata, or metrics required to the selected external provider. Make local/cloud processing visible at task level.

### NFR-005 Reliability
Use bounded retries, backoff, idempotency and reconciliation. An HTTP timeout does not prove a publish failed. Store unknown outcomes distinctly.

### NFR-006 Performance
Keep UI responsive. Stream or path-reference large media. Support background jobs and resource-aware model selection.

### NFR-007 Portability
Initial target: Windows and Linux desktop. macOS after packaging and credential-vault validation. Optional customer-owned Linux VPS deployment.

## 4. Core state models

Generation job: `queued → validating → analyzing → planning → rendering → quality_check → awaiting_review → completed`

Publishing job: `queued → preflight → uploading → processing → published`

Exceptional publishing states: `needs_authorization`, `scope_missing`, `app_review_required`, `account_ineligible`, `failed_retryable`, `failed_permanent`, `unknown`, `cancelled`.

## 5. Acceptance criteria
- Fresh installation stores working data under the selected customer directory.
- No mandatory CreatorFlow cloud endpoint is called during normal local generation.
- A style profile can be extracted, edited, saved, versioned, and reused.
- A new video can be generated from raw footage using a saved profile.
- A clipper produces ranked candidate segments with reviewable reasons.
- Analytics retrieval uses the correct provider API and granted scopes.
- Recommendations show their evidence and sample size.
- OAuth and app-level approval failures are distinct.
- Tokens and keys never appear in logs, exports, or normal API responses.
- Jobs survive app restart without duplicate publishing.
- Backup/restore works on a clean installation.
