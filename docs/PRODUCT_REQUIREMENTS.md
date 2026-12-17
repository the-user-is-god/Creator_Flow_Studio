# Product Requirements (canonical)
*Owner of: FR/NFR numbering. Version 0.3. Supersedes the FR-001…FR-021 / NFR-001…007 of v0.2 (mapping in §5).*
Priority: P0 foundation · P1 core value · P2 intelligence · P3 automation maturity. Phase = [IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md).

## 1. Platform and operations
| ID | Requirement | Pri | Phase | Owner doc |
|---|---|---|---|---|
| FR-001 | Installation diagnostics: OS, Python, FFmpeg **with subtitles filter**, disk, credential-vault availability, optional GPU. Plain-language remedies. | P0 | 0 | SYSTEM_ARCHITECTURE |
| FR-002 | Customer-selected data root holds DB, media, projects, profiles, jobs, logs, backups; code and data are separate. | P0 | 0 | STORAGE_AND_BACKUP |
| FR-003 | Persistent job system: states, structured progress, cancel, retry, crash recovery, artifact manifests. **[V] exists in C-flow.** | P0 | 0 | BACKEND_ARCHITECTURE |
| FR-004 | Local owner auth (desktop pairing) and password auth (VPS); sessions; CSRF/Origin/Host protection. **[V]** | P0 | 0 | SECURITY_AND_PRIVACY |
| FR-005 | OS credential vault abstraction; no plaintext secrets in DB, logs, API, exports. | P0 | 1 | SECURITY_AND_PRIVACY |
| FR-006 | AI provider registry with capability model, task routing, local-only mode, usage records, data-disclosure acknowledgement. | P0 | 1 | AI_PROVIDER_ARCHITECTURE |
| FR-007 | Backup/restore/export/delete; secrets excluded unless explicit encrypted export. | P1 | 2 | STORAGE_AND_BACKUP |
| FR-008 | Redacted diagnostic bundle only on user approval. | P2 | 6 | SECURITY_AND_PRIVACY |

## 2. Core Editing Engine
| ID | Requirement | Pri | Phase |
|---|---|---|---|
| FR-020 | Media import with SHA-256, probe, dedupe, thumbnails, proxies; sources immutable. | P0 | 1 |
| FR-021 | Transcription with word timings (local default), optional diarization, scene/shot detection, audio analysis. Each run records engine and local/external. | P0 | 1 |
| FR-022 | Canonical `EditProject`/`EditTimeline`/`EditDecision` with exact time (frames/rational), typed closed effect/transition sets, versioned immutably. | P0 | 2 |
| FR-023 | Timeline validation rejects invalid AI output **before** rendering; no free-form FFmpeg filters or shell. | P0 | 2 |
| FR-024 | Renderer abstraction with FFmpeg implementation: composition, reframe/crop, transitions, overlays, captions, keyframes, mixing, ducking, loudness, encode, thumbnails; preview renders from proxies. | P0 | 2 |
| FR-025 | `QualityReport` on every render (13 checks, see CORE_EDITING_ENGINE §7). | P0 | 2 |
| FR-026 | Provenance: artifact ↔ timeline hash ↔ source assets ↔ style version ↔ job ↔ candidate. | P0 | 2 |

## 3. The four systems
| ID | Requirement | Pri | Phase |
|---|---|---|---|
| FR-030 | **Reference analysis** extracts observable properties, each *measured / estimated / unknown* with confidence; never claims original layers. | P1 | 3 |
| FR-031 | **Style Profile**: structured, versioned (immutable versions), editable, duplicable, rollback-as-new-version, per-channel defaults, provenance per field. | P1 | 3 |
| FR-032 | **Apply style** to new footage: analyze → plan → timeline → review → render → QC → save provenance; source never overwritten. | P1 | 3 |
| FR-040 | **Clip candidates** with sentence-boundary integrity, transparent per-dimension scores, user-adjustable weights; history may inform but never override integrity/accuracy. | P1 | 4 |
| FR-041 | Clip rendering: full/split/blur layouts, face/subject tracking, captions with keyword highlight, B-roll, loudness, ducking, transitions; multiple candidates; lineage retained. | P1 | 4 |
| FR-050 | **Video production** from topic/script/footage/assets using reusable components; existing story pipeline preserved behind an adapter; multiple production formats (animated-character is one). | P1 | 5 |
| FR-060 | **Channel intelligence**: local analytics store, per-platform metric definitions, baselines, cohorts, recommendations with evidence/sample size/confidence/limitations, feedback loop, experiments. | P2 | 7 |

## 4. Social, publishing, automation
| ID | Requirement | Pri | Phase |
|---|---|---|---|
| FR-070 | **BYO developer app** (Option B): customer registers own app; non-secret metadata in DB, secrets in vault. | P1 | 6 |
| FR-071 | Per-account OAuth: state (hashed), PKCE with the **provider-specific** challenge encoding, loopback callback, refresh, rotation, revoke, reconnect, scope tracking, discovery. | P1 | 6 |
| FR-072 | **Capability evaluation** per (account, operation) with a human-readable reason (statuses in `SocialAccountCapability`). | P1 | 6 |
| FR-073 | One independent, idempotent publishing job per destination; outcomes: published / retryable / permanent / **ambiguous** / authorization / unsupported; ambiguous is reconciled, never blindly retried. | P1 | 6 |
| FR-074 | Persistent schedules with timezone and misfire policy (default: skip). | P2 | 6 |
| FR-075 | Metadata per platform incl. disclosures (YouTube synthetic media & paid placement; TikTok branded content). | P1 | 6 |
| FR-080 | Automation levels 1–5 with limits, quality thresholds, approvals, spending caps and a global kill switch. | P2 | 8 |

## 5. Non-functional
| ID | Requirement |
|---|---|
| NFR-001 | Loopback-only API by default; Host/Origin allow-lists; no localhost trust. **[V]** |
| NFR-002 | Secrets only in OS vault (or master-key-encrypted store in VPS mode); never embedded in the binary. |
| NFR-003 | Desktop is a public client: PKCE + loopback; client secret entered by the customer is stored in the vault but not treated as confidential. |
| NFR-004 | Data minimisation to external AI/social services; per-task local/external visibility. |
| NFR-005 | Reliability: bounded retries, idempotency, reconciliation; HTTP timeout ≠ failure. |
| NFR-006 | Platforms: Windows, macOS, Linux desktop (all three required); optional customer VPS. *(v0.2 deferred macOS — superseded, D-07.)* |
| NFR-007 | Frame-accurate edits: ≤ 1 frame tolerance between planned and rendered cut points; no float-seconds in timeline math. |
| NFR-008 | Rendering and analysis run in worker processes, never in the API process; UI stays responsive. |
| NFR-009 | Every external call is observable (job events / `ai_usage_records` / `publishing_attempts`) with secrets redacted. |

**Mapping from v0.2:** FR-001→FR-001, FR-002→FR-002, FR-003→FR-006, FR-004–006→FR-070–072, FR-007–008→FR-030–031, FR-009–011→FR-021–025, FR-012→FR-040, FR-013→FR-020/API, FR-014→FR-073, FR-015→FR-074, FR-016–018→FR-060, FR-019→FR-003, FR-020→FR-007, FR-021→FR-008.
