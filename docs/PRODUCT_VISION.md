# Product Vision
*Owner of: positioning, principles, non-goals. Version 0.3.*

CreatorFlow Studio is an **installable, local-first video production and social-publishing studio** for individual creators and small teams/agencies. The customer owns the installation, the database, the media, the AI configuration and the social credentials. There is **no CreatorFlow-operated backend, database, media server or storage** [D-01].

> *Learn a creator's editing language, turn raw footage into consistent polished videos and clips, publish through the creator's own authorized accounts, and improve future content from that channel's own results — while the working data stays under the creator's control.*

## Four intelligence systems, one engine
1. **Video Production** — script/topic/footage → finished video ([VIDEO_PRODUCTION_ENGINE](VIDEO_PRODUCTION_ENGINE.md)).
2. **Reference-Based Editing** — reference video → editable, versioned Style Profile → applied to new footage ([REFERENCE_BASED_EDITING](REFERENCE_BASED_EDITING.md)).
3. **Intelligent Clipping** — long video → ranked, explainable short-form candidates → rendered clips ([INTELLIGENT_CLIPPING](INTELLIGENT_CLIPPING.md)).
4. **Channel Intelligence** — the channel's own analytics → evidence-backed recommendations and experiments ([CHANNEL_INTELLIGENCE](CHANNEL_INTELLIGENCE.md)).

All four share **one Core Editing Engine** ([CORE_EDITING_ENGINE](CORE_EDITING_ENGINE.md)) whose single source of truth is a typed, versioned timeline ([EDIT_TIMELINE_AND_EDL](EDIT_TIMELINE_AND_EDL.md)). AI proposes; deterministic code validates and renders.

## Principles
1. Local-first; data leaves the device only through an explicitly configured AI provider or social platform, and the UI says what leaves ([SECURITY_AND_PRIVACY](SECURITY_AND_PRIVACY.md) §6).
2. Source media is immutable; every output keeps source→output provenance.
3. Structured data, not prompts, is the editing model.
4. Never claim a capability that has not been verified: connected ≠ permitted to publish ([PLATFORM_CAPABILITY_MATRIX](PLATFORM_CAPABILITY_MATRIX.md)).
5. Explainable recommendations; correlation is never presented as causation.
6. Full automation is a **configurable policy**, never a default, and never overrides failed validation or ambiguous publish outcomes ([AUTOMATION_POLICIES](AUTOMATION_POLICIES.md)).
7. Preserve and wrap working code; no wholesale rewrite ([LEGACY_INTEGRATION](LEGACY_INTEGRATION.md)).
8. A small team (2–3 engineers) must be able to build it: modular monolith, SQLite, one job supervisor.

## Non-goals
Hosted multi-tenant SaaS; CreatorFlow-funded AI credits; guaranteed virality; mass engagement automation; scraping other platforms; publishing without valid platform authorization; a general-purpose visual node editor; a bundled model zoo.
