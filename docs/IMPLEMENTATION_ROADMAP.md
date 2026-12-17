# Implementation Roadmap
*Version 0.3. Status as of 2026-12-15. Resequenced from the prompt's suggestion for the reasons in §2.*

## 1. Status by phase
| Phase | Scope | Status | Evidence / gap |
|---|---|---|---|
| 0 Audit & stabilise | audit, baselines, worker contracts, migration baseline | **Mostly done** | audit; job engine + 99 tests; **gap:** no real-footage/legacy renderer baselines yet; legacy blockers documented not fixed |
| 1 Media foundation | import, probe, hashing, dedupe, transcripts, scenes/audio analysis, thumbnails/proxies, vault, AI registry | **Partial** | done: import/dedupe/probe, transcript import, cuts/silence/loudness/palette. **Missing:** thumbnails, proxies, search, delete, local ASR verified, vault + AI provider registry (interim env config) |
| 2 Core editing engine | timeline contracts, renderer, QC, previews | **Done for the supported feature set** | 69 contract + 21 engine tests; [X] list in CORE_EDITING_ENGINE §2; editing UI/`PATCH` of timelines [P] |
| 3 Reference-based editing | analysis, profiles, versions, apply | **Vertical slice done** | reference analysis, derived draft profile, version/rollback API, `video_editing`; **missing:** real-reference evaluation, duplicate/archive, preview-before-save, per-channel defaults, caption-style fidelity checks |
| 4 Intelligent clipping | candidates, ranking, reframing, render, QC | **Vertical slice done** | analyze→plan→approve→render→QC e2e; **missing:** split/blur layouts, B-roll, speaker-aware framing, bound editing, real-footage evaluation |
| 5 Production integration | story pipeline as source/adapter | Not started | legacy `story_pipeline` unchanged |
| 6 BYO OAuth & publishing | vault, OAuth ×4, capabilities, publishing, schedules | Not started | capability research done ([PLATFORM_CAPABILITY_MATRIX](PLATFORM_CAPABILITY_MATRIX.md)); DB models exist unused |
| 7 Analytics & intelligence | collectors, baselines, recommendations | Not started | spec + contracts only |
| 8 Controlled automation | policies, scheduler, chaining | Not started | spec only; `has_external_side_effects` guard exists |

## 2. Why this order differs from the prompt
1. **Credential vault + AI provider registry move into Phase 1.** The engine already needs an LLM key; the interim env configuration is a known shortcut (D-15).
2. **A "local value" release (Phases 0–4) ships before any OAuth** (PRD journey 1): the riskiest platform dependencies (audits, policy churn) must not block the editing product.
3. **Phase 5 can run in parallel with 3–4** — it only needs the Phase 2 renderer.
4. **Phase 7 depends on Phase 6** (post ids and tokens) — unchanged.
5. **Before Phase 6:** decide the TikTok automation ceiling (Q-06).

## 3. Next 4 increments (recommended, each shippable)
1. **Real-footage baseline (Phase 0/1/3/4 gate).** Run the engine on 3 real talking-head videos + 1 reference: install faster-whisper, measure face-tracking hit rate, hand-rate top-5 clips, compare derived profile to the reference. Fix what this exposes *before* adding features. *(needs Q-02)*
2. **Media completeness:** thumbnails/proxies/preview from proxy, media delete with `project_asset_usage` safety, `analysis_runs` cache, `transcripts` tables, bound-adjust + re-weight endpoints, split/blur layouts.
3. **Vault + AI provider registry** (replaces `CFS_LLM_*`), data-disclosure UI contract, `ai_usage_records`.
4. **Legacy hardening patches** (`fcntl` guard, env overrides, exit codes) + `story_studio` adapter on the shared timeline.

## 4. Team assumption
2–3 engineers. Rough relative sizes: increment 1 = small, 2 = medium, 3 = small–medium, 4 = medium; Phase 6 is the largest single block (four providers × OAuth/capability/publish/reconcile).
