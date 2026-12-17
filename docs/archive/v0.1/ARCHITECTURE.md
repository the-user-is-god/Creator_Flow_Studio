# System Architecture
**Product:** CreatorFlow Studio  
**Version:** 0.1 — Planning baseline

## 1. Architecture decisions

- Monorepo.
- Tauri desktop shell + React/TypeScript UI.
- FastAPI backend in Python.
- Existing Python pipelines preserved behind adapters.
- SQLite for single-customer installation metadata.
- Customer-controlled filesystem for media and logs.
- OS credential vault for desktop secrets; encrypted secret storage for VPS.
- Same application contracts across desktop and VPS.
- No central CreatorFlow application server required for core operation.

## 2. Logical architecture

```text
Tauri Desktop / Browser UI
          |
          | localhost HTTP + WebSocket/SSE
          v
       FastAPI
          |
   +------+------------------+
   |                         |
Application Services     Job Orchestrator
   |                         |
   |                    Worker Supervisor
   |                         |
   |                  Automation Adapters
   |                    /           \
   |             Story Studio      Clipper
   |                    \           /
   +---------------------+---------+
                         |
          +--------------+--------------+
          |              |              |
       SQLite        Filesystem     Credential Vault
          |              |              |
          +--------------+--------------+
                         |
              Provider Integrations
                 /              \
             AI APIs          Social APIs
```

## 3. Deployment modes

### Desktop-local
- Tauri launches the UI and manages the local backend lifecycle.
- FastAPI binds to `127.0.0.1`.
- Python workers execute on the customer's computer.
- SQLite and media remain under the selected customer data directory.
- Credentials use Windows Credential Manager, macOS Keychain or Linux Secret Service/libsecret where available.
- No inbound public network access is required.

### Customer-owned VPS
- Customer owns the VPS account and persistent storage.
- Docker Compose runs the API and worker/scheduler processes.
- Reverse proxy terminates HTTPS.
- Authentication is mandatory.
- SQLite may be acceptable for a single-user, single-host pilot with persistent volume and careful backup; PostgreSQL should be considered if concurrency or multi-user requirements grow.
- No public unauthenticated API or exposed Docker socket.

### Local browser mode
- Browser UI connects to the local FastAPI instance.
- API remains loopback-only.
- Strict origin validation, CSRF protections and local pairing/session mechanism are required. A local web UI is not automatically safe merely because it runs on localhost.

## 4. OAuth architecture and constraints

The application owner registers developer applications with Google, Meta, TikTok, Pinterest, etc. Customers should not need to create their own developer apps if the product's app is approved and the platform permits this distribution model.

Important constraints:
- OAuth does not eliminate developer registration, platform review, verification, redirect URI configuration or permission approval for the product owner.
- Desktop apps are public clients; do not embed confidential client secrets in distributed binaries.
- Use PKCE and platform-approved installed-app/loopback flows where supported.
- Some providers require HTTPS callback endpoints or specific redirect arrangements; implement provider-specific OAuth strategies rather than assuming one universal callback.
- Store user access/refresh tokens locally and securely.
- Show platform/account capability states; never promise publishing for every account.
- OAuth tokens are customer data, but the app's client ID and any confidential server-side client secret belong to the application operator.

## 5. AI provider architecture

Define interfaces such as:
- `LLMProvider.generate()`
- `TranscriptionProvider.transcribe()`
- `TTSProvider.synthesize()`
- `ImageProvider.generate()`

Implement local endpoint providers and cloud providers behind the same interfaces. The UI should show whether a task is local or sends data to a cloud provider.

Local models are optional and hardware-dependent. Detect GPU/VRAM and present compatible recommendations rather than assuming every laptop can run large models.

## 6. Automation adapter contract

Each existing workflow is wrapped, not rewritten.

Recommended adapter responsibilities:
- validate workflow config;
- create an execution context;
- launch or call the existing pipeline;
- emit structured progress events;
- return artifact manifest and metadata;
- support cancellation where safe;
- expose health/capability information.

Standard job inputs:
- `job_id`
- `workflow_id`
- `config_snapshot`
- `input_paths`
- `output_dir`
- `requested_targets`

Standard result:
- `status`
- `artifacts[]`
- `metadata_path`
- `warnings[]`
- `error`
- `duration_seconds`

Prefer structured JSON progress/result files or stdout JSON-lines over parsing human-readable terminal text.

## 7. Publishing architecture

Each destination account receives an independent publishing job.

Required properties:
- platform adapter;
- account reference;
- content reference;
- metadata mapping;
- idempotency key;
- remote post ID;
- attempt history;
- last error and retry classification.

On uncertain upload outcomes, reconcile with platform state before retrying. A timeout does not prove the upload failed.

## 8. Repository structure

```text
creatorflow/
├── apps/
│   ├── desktop/                 # Tauri shell
│   └── web/                     # React UI shared with desktop
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── modules/
│   │   ├── integrations/
│   │   ├── engine/
│   │   └── workers/
│   └── tests/
├── automation/
│   ├── story_studio/             # Preserve existing pipeline
│   ├── clipping/                 # Preserve clipper
│   └── shared/
├── packages/
│   ├── ui/
│   ├── api-client/
│   └── shared-types/
├── deployment/
│   ├── docker/
│   └── reverse-proxy/
├── docs/
├── scripts/
└── pyproject.toml
```

This is a target structure. Do not move files until the current repository is audited and tests prove behavior is preserved.

## 9. Backend module responsibilities

- `system`: diagnostics, health, environment.
- `settings`: app and workflow preferences.
- `credentials`: vault references and secret operations.
- `accounts`: social account metadata and OAuth state.
- `ai_providers`: provider configuration and tests.
- `workflows`: workflow definitions and validation.
- `content`: source/generated media metadata.
- `jobs`: execution lifecycle and logs.
- `publishing`: platform-specific publishing jobs.
- `analytics`: platform metrics and snapshots.
- `scheduler`: persisted schedule execution.
- `storage`: paths, manifests, backup/restore.

## 10. Security boundaries

- Frontend never receives raw long-lived refresh tokens.
- API responses return credential status, not secret values.
- Never accept arbitrary executable paths or shell strings from UI.
- Use allowlisted workflow identifiers and validated arguments.
- Keep customer data directory permissions restrictive.
- Encrypt VPS secrets and backups.
- Redact credentials from logs.
- Provide explicit external-data disclosure for AI and research providers.
