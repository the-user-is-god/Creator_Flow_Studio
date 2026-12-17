# Intelligent Clipping
*Version 0.3. Code: `editing/clipping.py`, `editing/planner.py::plan_clip`, workflow `intelligent_clipping` (modes `analyze`, `plan`). Contract: `ClipCandidate`/`ClipScore`.*

## 1. Pipeline [V]
1. **Transcript** (stored → else local ASR if installed → else a clear failure `no_transcription_engine`; import via `POST /media/{id}/transcript`, contract or legacy clipper cache).
2. **Measured signals:** scene cuts, silence spans (FFmpeg).
3. **Windows:** every start at a sentence start, every end at a sentence end, within [min,max] seconds. *Integrity by construction.*
4. **Features per window** (each tagged `measured` or `heuristic`) → shortlist → **LLM judgement** (optional).
5. **Rank** with user-adjustable weights, non-maximum suppression (≤40 % overlap), padded bounds that never enter the neighbouring sentence.
6. **Plan** selected candidates into reviewable `EditProject`s (style applied), then `project_render`.

## 2. Score breakdown (stored per dimension in `clip_scores`)
`hook_strength, context_completeness, payoff, information_value, emotional_interest` (model when available, else heuristic) · `duration_suitability, transcript_clarity (ASR confidence), visual_activity (cuts/min), audio_clarity (silence ratio)` (measured) · `channel_history` (historical; **weight capped at 0.15**, default 0.03, and only when a prior exists).
`total_score` = weighted mean of the components present; a test recomputes it from the stored rows. Each score carries method, confidence and rationale.

## 3. Rules that protect meaning
* **Hard constraints are filters.** The model can veto (`integrity_ok=false`); vetoed windows are excluded and listed with reasons — never re-ranked up.
* The model scores windows **by id** and never returns timestamps; unknown ids are ignored; keywords not present verbatim are dropped; `hook_text` not found verbatim is replaced by the real first sentence. *(all tested)*
* No model, or invalid model output after bounded repair → heuristic scores, lower confidence, results still valid.
* History can nudge ranking; it cannot override integrity, context or factual checks.

## 4. Rendering [V] / not yet [P]
[V] vertical 9:16 crop following the subject (hard cuts when the subject moves), captions with keyword/current-word highlight, speech loudness normalisation, optional music with ducking, punch-in zoom per style, multiple candidates → multiple projects, lineage candidate → project → artifact → QC, candidate status `proposed → selected → rendered`.
[P] split-screen and blurred-background layouts, speaker-aware framing (needs diarization), B-roll insertion, per-clip transitions, user bound adjustment endpoint (`PATCH …/bounds`; the column `user_adjusted_bounds` exists), score re-weighting endpoint (weights are accepted at analysis time only).

## 5. Known weaknesses (measure before trusting)
Heuristic hook/payoff features are English-centric word lists; cut-based "visual activity" misses motion within a shot; the Haar tracker needs frontal faces; LLM ranking quality is **unmeasured** (only protocol behaviour is tested). Recommended Phase 4 exit test: 3 real long videos, human-rated top-5, track acceptance rate.
