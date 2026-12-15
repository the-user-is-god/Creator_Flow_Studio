# CreatorFlow Studio — Product Clarification
**Version:** 0.2  
**Status:** Revised product baseline

## 1. Product identity

CreatorFlow Studio is an installable, local-first AI video production, editing, clipping, publishing, and channel-optimization application.

It is **not a centralized multi-tenant SaaS platform**. Each customer installs and operates their own instance. The application backend, database, media library, job runner, editing engine, workflow configurations, style profiles, and performance history run on and are stored on the customer's device by default.

A customer-owned VPS is an optional deployment alternative, not the default and not a CreatorFlow-hosted service.

## 2. Product promise

“Learn the creator's preferred editing language, turn raw footage into consistent, polished videos and clips, distribute through the creator's own authorized accounts, and improve future content using that channel's own performance history — while keeping the working data under the creator's control.”

## 3. Core capabilities

1. **Video creation:** generate videos from prompts, scripts, source assets, voice, images, and configured AI providers.
2. **Reference-driven editing:** let a user provide a reference video or an edited example, inspect its editing characteristics, save a reusable style profile, and apply that profile to new source footage.
3. **Intelligent clipping:** analyze long-form footage, identify candidate segments, rank them using configurable criteria, and render polished short-form edits.
4. **Editing engine:** support meaningful edits, not merely crop-and-caption output: pacing, cut timing, reframing, speaker-aware layouts, captions, emphasis, transitions, overlays, B-roll, audio ducking, sound design, color treatment, and platform-safe composition where technically supported.
5. **Multi-platform distribution:** prepare platform-specific metadata and publish or schedule independently to authorized YouTube, Instagram, TikTok, and Facebook destinations, subject to each platform's current API eligibility and approvals.
6. **Channel analytics:** retrieve metrics that each platform exposes to the authorized account; store snapshots locally.
7. **Channel-specific learning:** connect content attributes and editing choices with observed channel outcomes; recommend and optionally apply improvements to future drafts.
8. **Local configuration:** configure local or external AI models, social integrations, storage, schedules, and automation policies.
9. **User control:** preview, approve, pause, retry, export, back up, disconnect, and delete.

## 4. Deployment and data ownership

### Default: desktop-local
- UI, local API, workers, scheduler, database, media, analytics history, style profiles, and logs run on the customer's device.
- SQLite stores structured metadata.
- Filesystem stores source and generated media.
- OS credential vault stores OAuth tokens and API secrets.
- The app does not require a CreatorFlow-hosted backend for normal local operation.

### Optional: customer-owned server
- The customer may install the same application on a VPS or private server they control.
- Data remains in that customer's server/storage account.
- This mode is useful for always-on schedules or machines that are not reliably powered on.
- It is not a centrally hosted CreatorFlow tenant.

## 5. Explicit distinction: app developer credentials vs user authorization

The platform integration has two different identities:

- **Developer application credentials:** identify the integration/application registered with Google, Meta, TikTok, etc. These are usually created and maintained by the software publisher. A bring-your-own-developer-app mode may be offered where required or preferred.
- **Creator OAuth authorization:** the individual creator signs in and grants the installed application access to their own social account. This produces user-specific access/refresh tokens and granted scopes.

A creator's OAuth grant does not automatically provide every API capability. The developer application must have the relevant API product, scopes, review/verification, and access level. The creator's account must also be eligible.

The product must not tell customers that every user always needs a separate API key. That is not a universal platform rule. Some integrations use OAuth without an API key for the user-facing operation; some use project/app identifiers; some require app-level credentials and approval. Treat each provider separately.

## 6. Product boundaries

CreatorFlow does not promise:
- that every platform exposes every analytics metric;
- that OAuth alone guarantees public publishing;
- that all platforms support the same media formats, privacy settings, scheduling, or analytics;
- that a recommendation will make a video viral;
- that a powered-off desktop can run scheduled jobs;
- that data remains local when the user chooses an external AI provider or a social platform API.

The app must visibly disclose every external destination that receives data.
