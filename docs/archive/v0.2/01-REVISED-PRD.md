# Product Requirements Document — CreatorFlow Studio
**Version:** 0.2  
**Status:** Revised planning baseline

## 1. Vision

CreatorFlow Studio is a locally installed AI video operations studio. It helps an individual creator or small operator transform raw material into high-quality, stylistically consistent videos and clips, distribute them through the creator's own authorized social accounts, and improve future content using locally retained channel-performance history.

It is a boxed/customer-operated application, not a hosted multi-tenant SaaS.

## 2. Target users
- Individual creators and channel owners.
- Podcast and long-form video creators.
- Niche channel operators.
- Small businesses and social media operators.
- Small agencies installing separate instances for customers.

## 3. Product principles
- Local-first data ownership.
- Local backend and workers by default.
- Customer chooses local AI models or external AI providers.
- Existing automation scripts are preserved behind adapters where practical.
- Platform integrations are isolated and capability-aware.
- No false promise that OAuth alone unlocks publishing or analytics.
- Human review is available and enabled by default for new workflows.
- Channel-learning recommendations are evidence-based, explainable, and reversible.
- No hidden uploads to CreatorFlow infrastructure.

## 4. Main user experience

### 4.1 First-run setup
1. Install CreatorFlow Studio.
2. Run environment diagnostics (OS, Python/runtime, FFmpeg, disk, GPU/model compatibility).
3. Choose the local data directory.
4. Configure local and/or external AI providers.
5. Configure social integrations using the supported connection mode.
6. Connect the creator's social accounts through OAuth.
7. Show granted scopes, account eligibility, app approval state, and available capabilities.
8. Import a reference edit or configure an initial style profile.
9. Run a sample creation or clipping job.
10. Preview and approve output.

### 4.2 Reference-driven editing
1. User selects a reference video, an existing finished edit, or a manually created editing profile.
2. Engine probes the media and extracts a structured style description.
3. User reviews and adjusts the extracted profile.
4. The profile is saved locally with version history.
5. New raw footage is analyzed for scenes, speakers, transcript, silence, action, and candidate visual moments.
6. The planner creates an editable timeline using the selected profile.
7. Renderer applies the plan.
8. Quality checks inspect timing, captions, audio, framing, black frames, and output constraints.
9. User reviews, edits, approves, or asks for another pass.

The reference is a guide, not an instruction to copy copyrighted footage, music, logos, or another creator's identity. Users must have rights to source assets and reference materials.

### 4.3 Intelligent clipping
1. Import long-form source video.
2. Transcribe and detect scene/speaker boundaries.
3. Generate candidate segments with start/end time, hook, context completeness, payoff, and confidence.
4. Rank candidates using user-selected goals and the channel's historical performance.
5. Render candidates using a selected style profile and platform format.
6. Preview and approve clips.
7. Publish or schedule each destination independently.

### 4.4 Smarter publishing
- Generate platform-specific titles, descriptions, captions, tags/hashtags, thumbnails, and privacy settings.
- Use channel-specific historical evidence and platform constraints.
- Run a preflight check for account authorization, granted scopes, app approval, content format, and destination capability.
- Create one publishing job per destination.
- Record remote IDs, links, timestamps, attempts, and errors.
- Never treat partial success as total success or retry an uncertain upload blindly.

### 4.5 Channel analytics and learning
- Pull only metrics exposed by the relevant platform APIs and granted permissions.
- Store timestamped snapshots locally.
- Link metrics to the content version actually published.
- Store content features used in the recommendation process (topic, hook type, duration, caption density, edit profile, posting time, hashtags, etc.).
- Identify patterns within the creator's own channel history.
- Produce recommendations with evidence, sample size, confidence, and limitations.
- Allow the user to accept, reject, or test recommendations.
- Compare outcomes over time; do not claim causation from simple correlation.

## 5. Functional scope

### P0 — local foundation
- Desktop shell and local UI.
- Local FastAPI service and local worker supervisor.
- SQLite, migrations, customer-selected data directory.
- OS credential vault integration.
- Diagnostics, structured jobs, progress, logs, cancellation and recovery.
- AI provider registry supporting local endpoints and external providers.
- Content library and source/generated asset provenance.
- Adapter interfaces around existing Story Studio and clipper scripts.

### P1 — production editing and distribution
- Reference-style extraction and reusable style profiles.
- Timeline-based editing plan and renderer improvements.
- Clip candidate analysis and ranking.
- OAuth account connection for first supported platform.
- Platform capability checks and publishing jobs.
- Human approval, idempotency, retry classification and upload reconciliation.
- Platform-specific metadata mapping.

### P2 — analytics intelligence
- Platform analytics adapters.
- Local metric snapshots and content-feature records.
- Channel-specific recommendation engine.
- Hashtag/keyword/topic history and performance evidence.
- Controlled experiments and recommendation feedback.
- More social platform integrations.

### P3 — automation maturity
- Persistent scheduler and restart recovery.
- Configurable auto-approval policies for trusted workflows.
- Multi-platform scheduling.
- Optional customer-owned VPS deployment.
- Advanced style profiles and multi-source/B-roll workflows.
- Optional local model discovery and resource-aware inference planning.

## 6. Explicit exclusions
- Centralized multi-tenant SaaS as the default architecture.
- CreatorFlow-hosted media or inference.
- CreatorFlow-funded AI credits.
- Autonomous mass commenting, liking, following, or messaging.
- Unauthorized scraping or private-data collection.
- Guaranteed virality or guaranteed growth.
- Publishing without valid platform authorization and capability.
- A requirement that every customer create a developer app unless a specific platform/distribution constraint makes BYO credentials necessary.

## 7. Success measures
- Time from install to first useful generated edit.
- Time from install to first successful authorized publication.
- Percentage of clips accepted by the user.
- Editing changes required after first render.
- Per-platform publishing success and duplicate rate.
- Analytics coverage and freshness.
- Recommendation acceptance rate and measured lift in controlled tests.
- Support time per installation.
- User ability to operate without terminal access.

## 8. Data transfer disclosure
Local processing stays on the device. Data leaves the device only when required by a user-configured external AI provider, a social platform API, an optional update/download service, or a user-enabled support function. The UI must identify the provider, data category, and purpose before first use and expose settings to disable optional cloud features.
