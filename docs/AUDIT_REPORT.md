# Audit Report (Part 17)
*Version 0.3 · 2026-12-15. Verified items cite code or commands run; assumptions are marked **[A]**.*

## 1. Repository-by-repository
**`Creator_Flow_Studio@003991c`** — documentation only: v0.1 docs (7 files, 3 of which also exist as drifted copies in C-flow), v0.2 package (6 files, in your upload). No code. Contradictions between v0.1/v0.2/the master prompt are resolved in [DECISIONS_AND_OPEN_QUESTIONS](DECISIONS_AND_OPEN_QUESTIONS.md) (naming, macOS timing, integration mode, job vs stage states, `unknown` vs `ambiguous`, "human review default" vs "full automation").
**`C-flow@fece656`** (as pushed) — FastAPI backend: 14 tables (Alembic `0001`), 20 endpoints, auth, job engine (contracts, registry, supervisor, recovery, state machine, SSE), storage service, **99 tests passing on a fresh clone**. Eight tables are modelled but have **no code using them** (`SocialAccount, OAuthConnection, OAuthState, Credential, PublishingJob, PublishingAttempt, Schedule, AppSetting`). No OAuth, vault, AI, media or editing code.
**`short_distribution@b983604`** — 19 files, working story/animation/TTS pipeline and distribution CLI; `clipper.py` cannot import (`pipeline` missing).

## 2. Verified existing capabilities
Job lifecycle with crash recovery and cancellation; desktop pairing/VPS password auth; path-safe storage; redaction; SQLite+Alembic with drift test. Legacy: `py_compile` of all scripts, `check_setup`, `distribute --check/--dry-run`, `make_characters` run; story render **not executed** (TTS endpoint unreachable in the sandbox).

## 3. Broken / incomplete
`clipper.py` (missing `pipeline`; `fetch_clip`/`save_history` absent; `upload()` signature/`fact_summary` mismatch; `fcntl` unguarded; swallowed exceptions; blind upload retry) · `story_pipeline.upload()` blind retry after uncertain outcome · `check_setup.py` references missing files · no `.gitignore` in legacy repo · `requirements.txt` unpinned and incomplete · legacy architecture doc inaccuracy (verification file "empty").

## 4. Missing modules/dependencies
`pipeline.py` (superseded by the rebuild), `faster-whisper` and `opencv` (not in legacy requirements), vault/keyring use, httpx use in app code (now used by the LLM client), face-detection model strategy for OpenCV 5 (**Haar cascades are absent in OpenCV 5; the project pins `opencv-python-headless>=4.9,<5`**).

## 5–7. Gaps (database / API / editing engine)
*Database:* 56 of 70 target tables absent; 13 now implemented (`DATA_DICTIONARY`). *API:* 17 editing endpoints added (37 total); everything under OAuth/publishing/analytics/AI/automation absent. *Editing engine:* built for the supported subset; unsupported list in CORE_EDITING_ENGINE §2; layouts split/blur, B-roll planning, speaker-aware framing, timeline editing API absent.

## 8. OAuth & security gaps
No vault, no OAuth, no token encryption — and `Job.input_paths`/`JobOut` expose **absolute local paths** (new editing workflows avoid this by using asset ids, the legacy field remains). Interim: the LLM key is read from the process environment (`CFS_LLM_API_KEY`) and injected only into worker environments that need it; tests prove it is absent from request files, events and API output. Platform findings that change design: TikTok PKCE challenge is **hex** SHA-256; TikTok unaudited apps are private-only and guidelines require per-post consent; Google *Testing* mode expires tokens in 7 days; YouTube removed the unverified-app private restriction on 2026-11-02 (details in the matrix).

## 9. Legacy integration risks
See [LEGACY_INTEGRATION](LEGACY_INTEGRATION.md). Largest: blind retries causing duplicate posts; Windows incompatibility; unmeasured quality of the rebuilt clipper vs the old heuristics (no side-by-side baseline exists).

## 10. Documentation inconsistencies found
v0.2 states publisher-managed OAuth as preferred (conflicts with Option B); macOS deferred (conflicts with "all three"); job states mix execution status with pipeline stages; `unknown` vs `ambiguous`; v0.1 `DATABASE.md` lists `ai_provider_configs`, `file_assets`, `analytics_snapshots` that do not exist in code; the C-flow `docs/` copies had drifted from the product repo; "human review enabled by default" vs "full automation".

## 11. Repository ownership
`Creator_Flow_Studio`: docs, `schemas/`, `data-contracts/`, later the Tauri/React apps. `C-flow`: backend + vendored, adapted legacy modules. `short_distribution`: frozen reference, archived after Phase 5. The `app/contracts` package is a **vendored copy** of `data-contracts/src/creatorflow_contracts` — a sync check belongs in CI (not yet written).

## 12. Exact migration order (database)
`0001` (exists) → **`0002` editing slice (exists, 13 tables)** → then by dependency: engine links/automation policies → remaining media tables → AI registry → analysis tables → remaining style/clip tables → social/OAuth → publishing → analytics → users/legacy import. Ordering is machine-checked (no table references one created later).

## 13. Decisions needing you
Q-01 … Q-10 in [DECISIONS_AND_OPEN_QUESTIONS](DECISIONS_AND_OPEN_QUESTIONS.md); the blocking ones are **Q-02 (real footage)**, **Q-03 (which LLMs)**, **Q-05 (packaging)** and **Q-06 (TikTok ceiling)**.

## 14. Roadmap
[IMPLEMENTATION_ROADMAP](IMPLEMENTATION_ROADMAP.md).

## Test evidence (C-flow working copy)
**131 tests pass**: 99 inherited + 21 engine (real FFmpeg, fake OpenAI-compatible server) + 11 end-to-end (API → worker → ingest → download). Contracts: 69 tests, 20 schemas. Mutation checks performed on safety rules in both suites. Lint clean; syntax verified against the Python 3.11 grammar (a 3.12-only f-string was found and fixed).
