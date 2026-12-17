# API Specification

*Version 0.3. **Generated from the running application's OpenAPI** (`app.openapi()`) so it cannot drift; regenerate with `tools/gen_api_spec.py`. Base path `/api/v1`. Errors: `{"error":{"code","message","details","request_id"}}` (422 validation, 401/403 auth, 404 not found/not owned, 409 state conflict, 413 size, 429 throttle).*

**37 endpoints implemented** (20 from Milestones 1–2, 17 added for the editing engine). Auth: desktop = `Authorization: Bearer <session>`; browser/VPS = HttpOnly cookie + `X-CSRF-Token` on non-GET. Ownership: every resource is scoped to the authenticated user; other users' ids return 404.

| Method | Path | Auth | Request schema | Success response | Query parameters |
|---|---|---|---|---|---|
| GET | `/artifacts/{art_id}` | session | — | 200 object | — |
| GET | `/artifacts/{art_id}/file` | session | — | 200 object | — |
| GET | `/artifacts/{art_id}/quality` | session | — | 200 object | — |
| POST | `/auth/login` | public | LoginRequest | 200 LoginResponse | — |
| POST | `/auth/logout` | session + CSRF if cookie | — | 200 OkResponse | — |
| POST | `/auth/password/change` | session + CSRF if cookie | PasswordChangeRequest | 200 OkResponse | — |
| GET | `/auth/session` | public | — | 200 SessionResponse | — |
| GET | `/clipping/analyses` | session | — | 200 object | asset_id |
| GET | `/clipping/analyses/{analysis_id}/candidates` | session | — | 200 object | — |
| GET | `/health` | public | — | 200 HealthResponse | — |
| POST | `/jobs` | session + CSRF if cookie | JobCreate | 201 JobOut | — |
| GET | `/jobs` | session | — | 200 JobList | status, workflow, limit, offset |
| GET | `/jobs/{job_id}` | session | — | 200 JobOut | — |
| GET | `/jobs/{job_id}/artifacts` | session | — | 200 list[ArtifactOut] | — |
| POST | `/jobs/{job_id}/cancel` | session + CSRF if cookie | — | 200 JobOut | — |
| GET | `/jobs/{job_id}/events` | session | — | 200 list[JobEventOut] | after_id, limit |
| GET | `/jobs/{job_id}/events/stream` | session | — | 200 object | after_id |
| POST | `/jobs/{job_id}/retry` | session + CSRF if cookie | (free JSON) | 200 JobOut | — |
| GET | `/media` | session | — | 200 list[MediaOut] | role, kind, limit |
| POST | `/media/import` | session + CSRF if cookie | ImportRequest | 201 MediaOut | — |
| GET | `/media/{asset_id}` | session | — | 200 MediaOut | — |
| POST | `/media/{asset_id}/transcript` | session + CSRF if cookie | (free JSON) | 200 MediaOut | — |
| GET | `/projects` | session | — | 200 object | status |
| GET | `/projects/{project_id}` | session | — | 200 object | — |
| POST | `/projects/{project_id}/approve` | session + CSRF if cookie | — | 200 object | — |
| POST | `/projects/{project_id}/render` | session + CSRF if cookie | RenderRequest | 201 JobOut | — |
| GET | `/styles` | session | — | 200 list[StyleOut] | — |
| GET | `/styles/{style_id}` | session | — | 200 StyleOut | — |
| POST | `/styles/{style_id}/rollback` | session + CSRF if cookie | Rollback | 200 StyleOut | — |
| POST | `/styles/{style_id}/versions` | session + CSRF if cookie | NewVersion | 201 StyleOut | — |
| GET | `/system/diagnostics` | session | — | 200 DiagnosticsResponse | — |
| GET | `/system/info` | session | — | 200 SystemInfo | — |
| GET | `/system/storage` | session | — | 200 object | — |
| GET | `/workflows` | session | — | 200 list[WorkflowOut] | — |
| GET | `/workflows/{workflow_id}` | session | — | 200 WorkflowOut | — |
| GET | `/workflows/{workflow_id}/schema` | session | — | 200 WorkflowSchemaOut | — |
| POST | `/workflows/{workflow_id}/validate` | session + CSRF if cookie | WorkflowValidateRequest | 200 WorkflowValidateResponse | — |

## Side effects worth knowing
* `POST /media/import` copies the file into the data directory (original untouched), hashes it, probes it, de-duplicates by SHA-256 per role; accepted source paths must lie in the data directory or `CFS_ALLOWED_INPUT_ROOTS`.
* `POST /jobs` with an editing workflow key runs `prepare()` in the API process (resolves asset ids → files, style/render profiles, LLM endpoint; refuses external LLMs without the disclosure acknowledgement) and stores the **non-secret** resources in the job's config snapshot.
* `POST /projects/{id}/render` requires an **approved** project unless `preview=true`.
* `GET /artifacts/{id}/file` streams the MP4 (authenticated).

## Specified but NOT yet implemented ([P])
AI providers (`/ai/*`), developer apps, OAuth, accounts/capabilities, publishing and scheduling, analytics, recommendations/experiments, automation policies, `PATCH /clipping/candidates/{id}/bounds`, candidate re-weighting, project version creation/editing (`POST /projects/{id}/versions`), media delete/thumbnail/search, style duplicate/archive.
These endpoint families keep the naming and conventions above; their request/response models are the contracts in [DATA_CONTRACTS](DATA_CONTRACTS.md).
