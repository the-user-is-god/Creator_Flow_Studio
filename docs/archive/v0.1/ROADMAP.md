# Development Roadmap
**Product:** CreatorFlow Studio  
**Version:** 0.1 — Planning baseline

## Delivery strategy

Build one reliable vertical slice before broadening scope. Do not start with autonomous agents, a workflow canvas, or every social platform.

Indicative schedule for a focused solo developer: 8–12 weeks for a useful pilot, assuming existing Python pipelines are functional and API access is available. Packaging, platform review and production hardening can extend this.

## Phase 0 — Repository and pipeline audit
**Indicative: 2–4 days**

- Confirm current repository branch and exact file tree.
- Inspect story pipeline, distributor, clipper, configuration and dependencies.
- Identify side effects, CLI prompts, environment assumptions and output formats.
- Run baseline tests and record known-good commands.
- Create regression fixtures and sample output manifests.

**Exit criteria:** audited integration notes and a baseline test report. No code migration yet.

## Phase 1 — Standardize automation contracts
**Indicative: 3–5 days**

- Add non-interactive CLI/config mode to existing pipelines.
- Define input config schema and output manifest.
- Add job ID, output directory and structured progress events.
- Keep standalone CLI behavior working.
- Add safe cancellation where possible.

**Exit criteria:** story and clip workflows can be invoked deterministically by an external process.

## Phase 2 — Local backend foundation
**Indicative: 1 week**

- FastAPI application.
- SQLite and migrations.
- Data directory manager.
- Job supervisor and persistent job/event records.
- Automation adapter registry.
- Health and diagnostics endpoints.

**Exit criteria:** API can launch Story Studio, persist progress and return artifacts after restart.

## Phase 3 — First usable UI
**Indicative: 1–2 weeks**

- Tauri shell and React UI.
- Dashboard and job monitor.
- Workflow settings.
- Content library and video preview.
- Logs and retry controls.
- Basic setup wizard.

**Exit criteria:** run and inspect a story-generation job without terminal use.

## Phase 4 — OAuth and publishing
**Indicative: 1–2 weeks plus platform approval time**

- Select first integration, recommended: YouTube.
- Implement provider-specific OAuth with PKCE/approved flow.
- Secure token storage.
- Account capability display.
- Publishing adapter and idempotent job records.
- Test with a dedicated account.
- Add Meta after its permissions/app review requirements are understood.

**Exit criteria:** connect an account, approve a video and publish once with traceable result.

## Phase 5 — Clipper and multi-platform distribution
**Indicative: 1–2 weeks**

- Integrate clipper adapter.
- Import source videos.
- Display clip candidates and outputs.
- Add independent per-platform publishing jobs.
- Add retries and uncertain-outcome reconciliation.

**Exit criteria:** both content workflows use the same library, job and publishing systems.

## Phase 6 — Scheduler, analytics and VPS
**Indicative: 1–2 weeks**

- Persistent scheduler with timezone handling.
- Basic analytics snapshots.
- Linux VPS Docker Compose deployment.
- HTTPS reverse proxy and authentication.
- Backup/restore.
- Restart and failure-recovery testing.

**Exit criteria:** a customer-owned VPS installation can run the same workflows safely.

## Phase 7 — Pilot
**Indicative: 2–4 weeks, can overlap**

- Use the application on your own channels.
- Install for 1–3 pilot creators.
- Measure setup time and support burden.
- Record platform authorization failures.
- Improve diagnostics and onboarding.
- Validate whether customers value managed setup enough to pay.

**Exit criteria:** repeatable installation and documented support procedure.

## MVP acceptance checklist

- [ ] Fresh desktop installation passes system diagnostics.
- [ ] Existing Story Studio runs through UI.
- [ ] Existing clipper runs through UI.
- [ ] Generated media appears in content library.
- [ ] Jobs and events survive app restart.
- [ ] OAuth connection works for the first approved platform.
- [ ] Publishing is explicit and traceable.
- [ ] Retry cannot knowingly create duplicate posts.
- [ ] Secrets do not appear in UI logs or API responses.
- [ ] Backup and restore are tested.
- [ ] VPS mode uses HTTPS and authentication.
- [ ] Customer can locate, export and delete their data.

## Development guardrails

- No mass-commenting feature in MVP.
- No eight-agent autonomous system before deterministic workflow reliability.
- No repository-wide rewrite before audit and regression tests.
- No claim of universal platform publishing support.
- No hidden cloud data transfer.
