# Software Requirements Specification (SRS)
**Product:** CreatorFlow Studio  
**Version:** 0.1 — Planning baseline

## 1. System context

The system consists of:
- Tauri desktop shell and React UI;
- FastAPI application backend;
- Python automation workers/adapters;
- SQLite metadata database;
- customer-controlled filesystem storage;
- OS credential vault or encrypted secret store;
- optional external AI and social APIs.

The same backend and workflow contracts should support desktop-local and customer-owned VPS deployments.

## 2. Functional requirements

### FR-001 Installation and diagnostics
- Detect supported OS and runtime requirements.
- Verify Python environment, FFmpeg, writable storage and available disk space.
- Display missing dependencies and safe remediation steps.
- Provide diagnostic export with secrets redacted.

### FR-002 Data directory
- Let the customer choose the data directory during setup.
- Store database, generated media, imports, logs and backups beneath the selected root, except secrets stored in the OS vault.
- Provide a visible storage location and disk usage.

### FR-003 AI provider management
- Support provider adapters rather than provider-specific logic throughout the app.
- Configure endpoint, model and credential references.
- Support local inference endpoints and customer-owned API keys.
- Test connectivity and show provider/model capability.
- Never expose secret values to frontend logs or normal API responses.

### FR-004 Social account management
- Provide “Connect account” flows using the application's registered developer integrations.
- Store customer authorization tokens securely.
- Display account identity, scopes/capabilities, expiry/reauthorization status.
- Support disconnect/revoke and token refresh where permitted.
- Show unavailable or restricted platform capabilities explicitly.

### FR-005 Workflow configuration
- Create, edit, enable, disable and duplicate workflow configurations.
- Store niche, language, brand settings, model choices, output format, schedule and target accounts.
- Validate configuration before execution.
- Version workflow configuration used by each job.

### FR-006 Automation execution
- Run existing Python pipelines through adapters.
- Each execution receives a job ID, validated config and customer-owned output directory.
- Capture structured progress events and logs.
- Persist job state transitions.
- Support safe cancellation and retry.
- Recover interrupted jobs after application restart.

### FR-007 Story generation
- Invoke existing Story Studio without changing its creative internals unnecessarily.
- Produce standardized output metadata and artifact references.
- Preserve standalone CLI execution during transition.

### FR-008 Clipping
- Import customer-provided source media.
- Invoke existing clipper through a standardized adapter.
- Produce candidate clip metadata and rendered outputs.
- Preserve source file and processing provenance.

### FR-009 Content library
- List, filter and preview source/generated content.
- Display title, workflow, duration, file location, creation time and status.
- Support approve/reject/archive.
- Keep generated files in customer-controlled storage.

### FR-010 Publishing
- Create a separate publishing job for each destination account/platform.
- Validate account capability and media constraints before upload.
- Persist remote post ID and platform result.
- Use idempotency keys and reconciliation before retrying uncertain uploads.
- Distinguish queued, uploading, processing, published, failed, needs-auth and unknown states.

### FR-011 Scheduling
- Persist schedule definitions and next-run timestamps.
- Use explicit timezone per schedule.
- Prevent duplicate concurrent runs for the same workflow unless explicitly allowed.
- Recover missed runs according to configurable policy; default should not burst-publish every missed item.

### FR-012 Analytics
- Retrieve only metrics supported by the connected platform and granted permissions.
- Store timestamped snapshots and source platform.
- Label unavailable metrics rather than inventing or estimating them.
- Display cross-platform comparisons only where metric definitions are comparable.

### FR-013 Backup and restore
- Back up database, workflow configuration and selected metadata.
- Allow media inclusion or separate media backup.
- Exclude secrets unless explicitly exported through a separately encrypted mechanism.
- Validate backup integrity and provide restore guidance.

### FR-014 Logs and support
- Provide per-job logs and system diagnostics.
- Redact tokens, keys, authorization codes and sensitive headers.
- Support customer-approved diagnostic export.
- Remote support must be opt-in and revocable.

## 3. Non-functional requirements

### NFR-001 Privacy
No mandatory CreatorFlow cloud service is required for local desktop operation. External providers receive only the data necessary for requested functions.

### NFR-002 Security
- Desktop API binds to loopback only.
- VPS deployment requires HTTPS, authentication, secure cookies/session handling and rate limiting.
- Protect against CSRF, unsafe CORS, DNS rebinding and unauthorized local API access.
- No arbitrary shell-command endpoint.
- Automation execution uses an allowlisted provider registry.
- Secrets are encrypted at rest or stored in OS credential facilities.
- Logs and support bundles redact secrets.

### NFR-003 Reliability
- Persist job state before launching external processes.
- Use bounded retries with backoff.
- Distinguish retryable, permanent and unknown outcomes.
- Avoid duplicate uploads after network timeouts by reconciling remote state where possible.
- Scheduler state survives restart.

### NFR-004 Portability
Initial targets: Windows and Linux desktop; Linux customer-owned VPS. macOS can be added after packaging and credential-vault validation.

### NFR-005 Performance
UI remains responsive during media processing. Long-running tasks execute outside request handlers. Large media files are streamed or referenced by path, not loaded wholly into API memory.

### NFR-006 Maintainability
- Existing scripts remain independently runnable.
- Adapters have documented contracts.
- Provider integrations have isolated tests and mocked API tests.
- Database schema changes use migrations.

## 4. Job state model

Suggested states:
`queued → validating → running → awaiting_review → publishing → completed`

Alternative terminal or exceptional states:
`failed`, `cancelled`, `needs_auth`, `unknown`, `partial_success`.

A content-generation job and each platform publishing job are separate records.

## 5. Acceptance test principles

- Test with mock providers before live accounts.
- Live publishing tests require explicit operator approval and a test account.
- Test application restart during generation and upload.
- Test token expiry and reauthorization.
- Test network timeout after upload initiation.
- Test duplicate retry prevention.
- Test backup/restore on a clean installation.
