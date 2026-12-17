# CreatorFlow Studio — Planning Pack

This folder contains the initial product and engineering planning baseline for CreatorFlow Studio.

## Product direction

CreatorFlow Studio is a **local-first AI content operations application** for creators. It provides a friendly interface for configuring and operating content workflows, while execution and customer data remain in an environment controlled by the customer.

It is not initially a hosted SaaS, generic AI video generator, or visual workflow-builder competitor.

## Current decisions

- Product model: managed installation, configuration, and ongoing support.
- Installation: desktop and customer-owned VPS.
- Execution: local-device and customer-owned VPS execution.
- Interface: desktop app and browser interface.
- Desktop technology: Tauri + React/TypeScript.
- Backend: Python + FastAPI.
- Existing automation: preserve Python scripts and integrate through adapters.
- Data: customer-controlled storage; no mandatory CreatorFlow content server.
- AI: customer-provided API credentials and optional local models.
- Workflows: both niche/story video generation and long-video clipping.
- First objective: make existing pipelines operable from a UI before building autonomous agents.

## Documents

1. `PRD.md` — product vision, users, MVP scope and exclusions.
2. `SRS.md` — functional and non-functional requirements.
3. `ARCHITECTURE.md` — system design, deployment modes, modules and repository layout.
4. `DATABASE.md` — data model, relationships, storage and migration.
5. `ROADMAP.md` — milestones, sequencing and acceptance criteria.
6. `BUSINESS_MODEL.md` — managed-service offer, costs, pricing hypotheses and validation.

## Important status note

This is a **planning baseline**, not a code audit. The GitHub repository was not successfully retrieved in this session, so file-level implementation details, dependencies, function signatures, and platform API behavior must be verified against the actual repository before implementation. The existing project summary identifies `story_pipeline.py` and `distribute.py`; `clipper.py` was described as a separate local script and should be checked against the repository snapshot.

## Non-negotiable product principles

- Customer content, database, logs, and credentials are not sent to a CreatorFlow-operated server by default.
- Social platforms and selected cloud AI providers necessarily receive data required to perform the requested operation.
- OAuth removes the need for each customer to create their own developer application only when CreatorFlow's platform application is approved and the platform supports the required flow. The product owner still has to register, secure, verify, and maintain developer applications.
- Never promise that every social platform or account type can publish automatically. Show capability and authorization status per platform.
- Human approval is the default for publishing in the MVP.
- Never build autonomous mass-commenting as an MVP feature.

## Recommended first vertical slice

Open the app → connect one supported account using OAuth → run the existing Story Studio pipeline → preview the resulting video → approve it → publish it → see the platform result and local history.

Only after this works reliably should the second pipeline and agent workflows be expanded.
