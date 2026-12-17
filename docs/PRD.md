# Product Requirements Document (narrative)
*Version 0.3. Numbered requirements live in [PRODUCT_REQUIREMENTS](PRODUCT_REQUIREMENTS.md); this document covers users, journeys, scope and success measures.*

## Users
| Persona | Needs | Implication |
|---|---|---|
| **Solo creator** (podcast/talking-head/niche channel) | Turn long recordings into consistent Shorts/Reels/TikToks with little editing time | Clipping + style profiles are the first value (Phase 3–4) |
| **Small team / agency operator** (3–15 channels) | Different style per channel, review before publish, per-channel analytics | Per-channel profiles/accounts, approval workflow, roles (P3) |
| **Faceless/animated channel operator** | Scripted videos at volume | Video Production engine (Phase 5), legacy Story Studio preserved |

## Core journeys
1. **First run:** diagnostics → data folder → (optional) AI provider → import a video → *sample clip render + QC report* before any social setup. Social connection comes **after** the user has seen value (reordered from v0.2, which put OAuth in setup step 5–6) [D-12].
2. **Reference → profile → apply:** import reference → review *measured/estimated/unknown* properties → edit → save version → apply to new footage → review timeline → render → QC → approve.
3. **Long video → clips:** import → analyze → ranked candidates with score breakdown → adjust bounds/weights → pick → render with profile → approve → publish per destination.
4. **Publish:** preflight shows *exactly* why a destination cannot publish (scope missing, app unverified, account ineligible, quota) → approve → independent jobs → confirmed result or reconciliation.
5. **Learn:** analytics sync → baselines → recommendation with evidence → accept/reject/test → outcome evaluated later.

## Scope by release (detail in [IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md))
* **R1 "Edit locally" (Phases 0–4):** import, analyze, style profiles, timeline editing engine, clipping, render + QC, manual export. *No social dependency.*
* **R2 "Publish" (Phases 5–6):** production adapter, BYO apps, OAuth, capability checks, publishing.
* **R3 "Learn & automate" (Phases 7–8):** analytics, recommendations, experiments, automation policies.

## Honest limits shown to users
Not every platform exposes every metric; OAuth alone does not allow public posting (TikTok requires an audit for public Direct Post; per-post consent rules apply); a powered-off desktop cannot run schedules; recommendations are evidence, not guarantees; external AI/social services receive the data needed for the requested action.

## Success measures
Install→first rendered clip time; clip acceptance rate; edits needed after first render; QC pass rate; publish success and duplicate rate (target duplicates = 0); analytics coverage/freshness; recommendation acceptance and measured outcome; support time per installation; users operating with no terminal.
