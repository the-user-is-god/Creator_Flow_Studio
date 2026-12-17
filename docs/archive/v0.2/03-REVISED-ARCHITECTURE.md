# System Architecture — CreatorFlow Studio
**Version:** 0.2

## 1. Architecture decisions
- Local-first desktop application; no central SaaS backend.
- Tauri + React/TypeScript UI.
- FastAPI local application backend.
- Python worker supervisor and existing automation scripts behind adapters.
- SQLite for one local installation.
- Customer-controlled filesystem for media and derived artifacts.
- OS credential vault for OAuth tokens and API credentials.
- Local model endpoints and external AI providers behind provider interfaces.
- Platform-specific social adapters.
- Optional customer-owned VPS deployment for always-on operation.

## 2. Runtime architecture

```text
┌────────────────────────────────────────────────────────────┐
│                  CUSTOMER DEVICE                            │
│                                                            │
│  Tauri / React UI                                           │
│       │ local authenticated IPC / loopback API              │
│       ▼                                                    │
│  FastAPI Local Backend                                      │
│   ├── Setup & Diagnostics                                   │
│   ├── Provider Configuration                                │
│   ├── Social Account / OAuth Manager                        │
│   ├── Content & Asset Library                               │
│   ├── Style Profile Manager                                 │
│   ├── Job Orchestrator                                      │
│   ├── Publishing & Scheduling                               │
│   ├── Analytics & Recommendation Engine                     │
│   └── Backup / Export / Support                              │
│       │                                                    │
│       ├────────────── SQLite                                │
│       ├────────────── Customer Data Directory               │
│       ├────────────── OS Credential Vault                   │
│       ▼                                                    │
│  Local Worker Supervisor                                    │
│   ├── Source Analyzer                                       │
│   ├── Reference Style Analyzer                              │
│   ├── Edit Planner / Timeline                               │
│   ├── Renderer (FFmpeg and existing scripts)                │
│   ├── Clipper                                              │
│   ├── Quality Control                                       │
│   ├── Analytics Collector                                   │
│   └── Platform Publishers                                   │
└───────────┬──────────────────────┬─────────────────────────┘
            │                      │
            ▼                      ▼
      Optional AI APIs       Social Platform APIs
      (only selected)        (OAuth + app access)
```

## 3. Deployment modes

### Desktop-local (default)
Everything except explicitly selected external services runs on the customer's device. The local API is not exposed publicly. The machine must be awake and the application/worker running for scheduled jobs to execute.

### Customer-owned VPS (optional)
The customer installs the application on a server they control. The same services run in containers or supervised processes. HTTPS, authentication, persistent storage, firewalling and backup are required. This is the correct option when the customer needs schedules to run while their personal computer is off.

## 4. Social authorization model

Keep three concerns separate:

1. **Integration registration:** developer app/client configuration and API product access.
2. **Creator authorization:** OAuth grant for a specific social account.
3. **Feature capability:** whether this app + scope + account + media combination can perform the requested operation now.

A user may have a connected account but lack publishing permission. An app may be approved but a specific account may be ineligible. The UI must show the exact missing condition.

### Credential modes
- **Publisher-managed integration:** CreatorFlow operator maintains the developer app and obtains required platform approvals. Customers authorize their accounts. Use only where platform terms and OAuth flow support this distribution model.
- **Bring-your-own developer app:** advanced setup where the customer supplies their own app/client configuration. Store credentials in the local vault. This is a fallback/choice, not a universal requirement.
- Never embed a confidential client secret in the distributed binary.
- Use PKCE and public-client/installed-app flows where the provider supports them.
- If a platform requires a confidential client or public HTTPS callback, document the trade-off. A purely local architecture may require BYO credentials and a provider-supported local redirect, or an optional separately operated callback relay. The relay must not become a hidden mandatory data backend.

## 5. Analytics and learning architecture

```text
Platform API + OAuth scopes
          │
          ▼
Platform Analytics Adapters
          │ normalized metrics + source definitions
          ▼
Local Analytics Store (SQLite)
          │
          ├── Published content identity
          ├── Metric snapshots and time windows
          ├── Content feature vectors / tags
          ├── Edit profile version and timeline features
          └── Channel baseline and cohorts
          │
          ▼
Local Recommendation Engine
          │ evidence, sample size, confidence, trade-offs
          ▼
User review / controlled experiment
          │
          ▼
Future content planning and metadata suggestions
```

Do not compare unlike metrics across platforms without explicit normalization and caveats. Do not treat correlation as proof that a hashtag, edit, or posting time caused higher performance.

## 6. Reference-style editing architecture

1. **Reference Ingest:** probe reference media; store metadata and authorized file path.
2. **Style Extraction:** detect observable editing characteristics.
3. **Style Profile:** save normalized settings as versioned JSON.
4. **Source Analysis:** transcript, scenes, speakers, silence, actions and candidate moments.
5. **Edit Planner:** map source moments to a timeline using style constraints.
6. **Human Review:** allow timeline/profile correction.
7. **Renderer:** execute deterministic edit instructions.
8. **Quality Control:** validate technical and visual constraints.
9. **Feedback:** user corrections can update a profile only after explicit approval.

A style profile should describe editable properties, not merely contain a prompt such as “make it like this video.”

## 7. Suggested repository structure

```text
creatorflow/
├── apps/
│   ├── desktop/                 # Tauri shell
│   └── ui/                      # React application
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── modules/
│   │   │   ├── setup/
│   │   │   ├── providers/
│   │   │   ├── social_accounts/
│   │   │   ├── oauth/
│   │   │   ├── content/
│   │   │   ├── styles/
│   │   │   ├── editing/
│   │   │   ├── clipping/
│   │   │   ├── publishing/
│   │   │   ├── scheduling/
│   │   │   ├── analytics/
│   │   │   ├── recommendations/
│   │   │   └── backup/
│   │   ├── integrations/
│   │   │   ├── ai/
│   │   │   └── social/
│   │   ├── engine/
│   │   └── workers/
│   └── tests/
├── automation/
│   ├── story_studio/
│   ├── clipping/
│   ├── editing/
│   └── shared/
├── data-contracts/
│   ├── style-profile.schema.json
│   ├── edit-timeline.schema.json
│   └── artifact-manifest.schema.json
├── deployment/
│   └── customer-vps/
├── docs/
└── scripts/
```

This is a target structure, not an instruction to rewrite or move all existing files immediately.

## 8. Existing prototype integration

Preserve current generation and clipping behavior behind adapters. First standardize:
- non-interactive config input;
- job ID and output directory;
- structured progress events;
- artifact manifest;
- source provenance;
- deterministic output metadata;
- safe cancellation and error reporting.

Do not replace working creative internals until regression tests prove the replacement is better.
