# Product Requirements Document (PRD)
**Product:** CreatorFlow Studio  
**Version:** 0.1 — Planning baseline  
**Status:** Draft for implementation planning

## 1. Vision

CreatorFlow Studio is a local-first AI content operations studio that helps creators configure, run, and monitor content workflows without needing to understand Python environments, API tokens, OAuth details, or command-line operations.

The product packages the developer's setup and integration work into a repeatable customer-operated application and managed service.

## 2. Problem

Creators want to automate content production and distribution, but technical setup creates friction:
- installing runtimes and media dependencies;
- configuring AI model providers and API keys;
- creating and maintaining social-platform developer applications and tokens;
- configuring publishing permissions;
- coordinating generation, clipping, rendering, scheduling and analytics;
- diagnosing failures and preventing duplicate posts.

The product should hide unnecessary technical complexity while keeping advanced settings available.

## 3. Target users

### Primary
- Creators with existing channels and audiences.
- Podcast and long-form video creators who want clipping workflows.
- Niche channel operators who want repeatable AI-assisted video production.
- Creators managing multiple social accounts.

### Secondary
- Small businesses and social media operators.
- Small content agencies managing customer-owned installations.

## 4. Product model

CreatorFlow is initially delivered as a **managed installation and configuration service**:
1. customer chooses desktop or customer-owned VPS;
2. provider installs and configures the application;
3. customer authorizes their own social accounts;
4. customer supplies or selects AI providers/local models;
5. provider configures and tests workflows;
6. customer operates the application;
7. optional support/maintenance is provided.

Customers pay their own AI usage and VPS costs. CreatorFlow does not subsidize model inference or host customer media by default.

## 5. Product principles

- Local-first and customer-controlled data.
- Existing Python automation is preserved, not rewritten wholesale.
- One application supports multiple automation workflows.
- Desktop-first experience with optional local browser UI and customer-owned VPS deployment.
- Provider adapters isolate AI and social-platform differences.
- Reliable deterministic job orchestration before agent autonomy.
- Approval gates and transparent execution logs.
- Explicit disclosure when a feature sends data to an external provider.

## 6. MVP scope

### P0 — required for first useful release
- Desktop application shell using Tauri.
- React/TypeScript UI.
- Local FastAPI backend.
- Local SQLite database and customer-selected data directory.
- System diagnostics for Python, FFmpeg, disk space and permissions.
- Secure credential storage using OS credential facilities where supported.
- AI provider configuration and connection test.
- Social account connection UX for the first approved integration.
- Existing Story Studio launched through a Python adapter.
- Content library with preview and metadata.
- Persistent job status, logs, cancellation where safe, and retry controls.
- Human approval before publishing.
- One reliable publishing path end-to-end.
- Backup/export and restore of application metadata and configuration.

### P1 — MVP expansion
- Existing clipper workflow integrated through a second adapter.
- YouTube, Facebook and Instagram integrations, subject to app review, account eligibility and permissions.
- Platform-specific publishing jobs and duplicate protection.
- Scheduling and restart-safe scheduler.
- Basic analytics from platform-authorized APIs.
- Local model discovery/configuration (e.g. supported local inference server).
- Customer-owned VPS deployment using Docker Compose and HTTPS reverse proxy.
- Browser UI for VPS and local access.

### P2 — post-MVP
- TikTok and Pinterest publishing after required approvals.
- Content research and channel-analysis assistants.
- Hook/script optimization agents.
- Multi-step agent-assisted planning.
- Performance feedback loops.
- Additional workflows and provider integrations.
- Optional remote support tools with explicit customer consent.

## 7. Explicit exclusions

- Centralized multi-tenant SaaS hosting.
- CreatorFlow-hosted video rendering.
- CreatorFlow-funded AI credits.
- Autonomous mass commenting, liking, following or messaging.
- Scraping private or unauthorized content.
- General-purpose n8n-style visual workflow builder.
- Fully autonomous publishing without configurable safeguards.
- Team permissions, billing and enterprise tenancy in the first release.

## 8. Core user journeys

### First-run setup
1. Install application.
2. Run system check.
3. Select data directory.
4. Select workflow.
5. Configure AI provider or local model.
6. Connect eligible social account through OAuth.
7. Run connection tests.
8. Run a sample generation job.
9. Preview and approve output.
10. Publish or schedule.

### Story Studio
Configure niche and output settings → generate topic/script → produce voice and visuals → render → quality check → review → approve → publish to selected accounts.

### Clipper
Import customer-owned source video → transcribe locally where configured → identify candidate segments → rank/review candidates → render vertical clips → add captions/branding → approve → publish.

### Failure handling
Show failed stage, useful diagnostic, logs and safe retry action. Never silently mark a failed platform upload as successful.

## 9. Success measures

- Time from fresh install to first successful generated video.
- Time from install to first successful authorized publication.
- Percentage of jobs completed successfully.
- Per-platform publishing success rate.
- Duplicate publication rate (target: zero known duplicates).
- Support time per installation.
- Customer's ability to complete routine operation without terminal access.
- Customer retention and support revenue.

## 10. Product positioning

**“A personal AI content studio. Configure once, create locally, automate intelligently, publish through your own accounts, and keep control of your data.”**

Do not position it as “fully private” without qualification: social networks, cloud AI providers, OAuth services, and any online research sources receive the data necessary for their functions.
