# System Architecture
*Version 0.3. Backend internals: [BACKEND_ARCHITECTURE](BACKEND_ARCHITECTURE.md). Editing: [CORE_EDITING_ENGINE](CORE_EDITING_ENGINE.md).*

## 1. Shape: modular monolith, local-first
```
┌─────────────────────────── CUSTOMER DEVICE ───────────────────────────┐
│  Tauri 2 shell + React/TS UI  ──(Bearer, loopback HTTP + SSE)──┐      │
│                                                                ▼      │
│  FastAPI backend (one process)                                        │
│   api/ → services/ → modules/ (state machines, policies)             │
│   ├─ SQLite (WAL)         ├─ OS credential vault   ├─ data directory  │
│   └─ Job supervisor ── spawns ──► worker processes (one per job)      │
│                                     ├─ editing/ (Core Editing Engine) │
│                                     ├─ legacy adapters (story, clip)  │
│                                     └─ FFmpeg / ffprobe / ML models   │
└───────────────┬───────────────────────────────┬──────────────────────┘
                ▼ (only if configured)          ▼ (only if connected)
          AI providers (local or cloud)    YouTube · Instagram · Facebook · TikTok APIs
```
**[V]** today: FastAPI app, SQLite, supervisor + worker isolation, auth, storage (C-flow). **[P]**: everything to the right of "jobs" except test workflows.

## 2. Responsibilities
| Component | Owns | Never does |
|---|---|---|
| UI | presentation, timeline/profile editors | execute media work, hold secrets, own job state |
| API layer | validation, auth, ownership, DTOs | business logic, long work |
| Services | transactions, orchestration, policy checks | shell out |
| Supervisor | claim/launch/monitor/cancel/recover jobs **[V]** | interpret media |
| Workers | run one workflow in isolation; emit events; write result docs | touch the DB; hold long-lived secrets |
| Result ingestor (parent) | validate result docs and write DB rows atomically [P] | trust a worker's exit code |
| Vault | secrets | appear in DB/logs |

## 3. Deployment modes
* **Desktop-local (default):** Tauri starts the backend as a sidecar on `127.0.0.1:<port>`, passes a per-launch pairing token; UI exchanges it for a session **[V mechanism]**. Schedules run only while the app is running.
* **Customer-owned VPS (optional):** same code, `CFS_APP_MODE=vps`, password auth, TLS reverse proxy, persistent volume, encrypted backups; used for unattended schedules. Requirements in [SECURITY_AND_PRIVACY](SECURITY_AND_PRIVACY.md) §9. Not a CreatorFlow tenant.
* **Browser UI on VPS:** cookie session + CSRF **[V]**.

## 4. Data-flow disclosure (what can leave the device)
| Flow | Data sent | When | Control |
|---|---|---|---|
| External LLM | transcript excerpts/metadata/analytics summaries (never raw video by default) | task routed to an `external` provider | per-provider disclosure acknowledgement; local-only switch |
| External transcription/vision | audio or sampled frames | only if routed externally | explicit per-task opt-in; `ai_usage_records.data_classes_json` |
| Social upload | the rendered video + metadata | publishing | approval policy; per-post consent where the platform requires it |
| Analytics sync | account tokens + queries | scheduled/manual | scopes minimised; read-only |
| Updates/downloads | version metadata, model downloads | optional | off by default for telemetry (no telemetry) |
Full policy: [SECURITY_AND_PRIVACY](SECURITY_AND_PRIVACY.md) §6.

## 5. Technology choices and rationale
| Choice | Why | Revisit when |
|---|---|---|
| FastAPI + Pydantic v2 **[V]** | already built; typed contracts → JSON Schema | — |
| SQLite WAL **[V]** | single-writer desktop; trivial backup | VPS multi-user concurrency or >~50 GB analytics → PostgreSQL (schema kept portable: string UUID PKs, no SQLite-only features) |
| Threads+subprocess supervisor **[V]** | isolation, cancellation, recovery already tested | need distributed workers (not planned) |
| FFmpeg renderer behind an interface | pragmatic, scriptable, legacy uses it | GPU/real-time preview needs |
| faster-whisper (local) | CPU-capable, word timestamps (already used by clipper) | external ASR option supported via provider interface |
| Tauri 2 + React | small binary, native vault access | — |
| **Packaging risk** | Bundling Python + FFmpeg + ML models for 3 OSes is the largest delivery risk (R-02) | decide sidecar strategy in Phase 0 spike (Q-05) |
