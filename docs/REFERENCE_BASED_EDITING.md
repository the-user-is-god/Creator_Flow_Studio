# Reference-Based Editing
*Version 0.3. Code: `editing/reference.py`, workflow `reference_analysis`, style API `/styles*`, workflow `video_editing`. Contracts: `ReferenceAnalysis`, `StyleProfile`, `StyleProfileVersion`.*

## 1. What a flattened video can and cannot tell us
A finished video has no editing layers. The analysis reports each property as **measured**, **estimated** or **unknown** with confidence, and always lists `not_observable` (original layers, exact transitions, source identity, licensed music identity).
| Property | Method | Status |
|---|---|---|
| aspect ratio, shot lengths, cuts/min | probe; FFmpeg scene score | measured (confidence grows with shot count; **blind to equal-brightness cuts and slow dissolves** — stated inside the data) |
| loudness (LUFS), mean luma, contrast, palette | ebur128; signalstats; frame sampling | measured |
| hook duration | first shot length | estimated |
| face vertical position | Haar tracker | estimated |
| speech rate | transcript (if present) | estimated |
| caption presence/position/highlight, overlay & B-roll ratio, punch-in zooms | **vision LLM on 8 sampled frames** | estimated, confidence capped at 0.6 |
| music presence, ducking, zoom intensity, outro | — | **unknown** (no reliable detector yet) |
Without a vision model the visual properties stay `unknown`; nothing is guessed.

## 2. Style Profile derivation [V]
Evidence → fields (shot length → `pacing.shot_seconds_*`, caption evidence → `captions.*`, LUFS → `audio.loudness_target_lufs` clamped −20…−12, high contrast → colour treatment, zooms → `motion`, aspect → canvas). Every field has provenance (`reference_analysis` + analysis id + confidence, or `default` with confidence 0 for anything unknown). The result is saved as **draft version 1, `user_approved=false`**.

## 3. Versioning [V]
Versions are immutable rows. Editing = `POST /styles/{id}/versions` (validated against the contract; invalid profiles rejected 422). Rollback **appends** a new version equal to the old one (`created_by=rollback`, `rolled_back_to`). Duplicate/archive and per-channel defaults: [P].

## 4. Applying a style (`video_editing`) [V]
Inputs: source asset (+transcript), style version, target length, optional LLM/music. Steps: pick moments (LLM chooses **sentence index ranges**, never times; overlapping/out-of-range picks dropped; heuristic fallback labelled) → tighten pauses/fillers → subdivide long takes → reframe → punch-ins → transitions → captions/audio → `EditProject` (status `awaiting_review`) → preview/final render → QC. The project records the style version used. The original is never modified.

## 5. Limits
Style matching is *approximate and rule-based*: it reproduces pacing, caption placement/highlighting, loudness and zoom cadence, not a creator's taste, motion-graphics, sound-effect choices or colour grade. Colour treatments `warm/cool` are recorded but **not renderable** with the closed effect set (a decision says so). Quality vs. the reference has not been evaluated on real references.
