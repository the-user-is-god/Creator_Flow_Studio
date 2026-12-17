# Video Production Engine
*Version 0.3. Status: **[P]** (Phase 5). The shared render/QC path is built; the production workflow itself is not.*
## 1. Target pipeline
topic/script/footage/assets → script generation + validation (+ optional fact check) → scene/shot plan → voice (TTS or imported) → word timings → asset selection/generation → (optional) character animation → audio mix → **timeline** → review → render → QC → artifact.
## 2. Reuse of the legacy pipeline (`story_pipeline.py`) — what it actually contains
LLM provider cascade (OpenRouter/NVIDIA/custom), script generation + validation + Wikipedia-grounded fact check, edge-TTS, `build_timeline` (scene dicts in float seconds), a Python frame renderer piped to FFmpeg as raw RGB, ASS captions, YouTube upload (blind retry — not reused).
Integration (EXTEND, Phase 5): keep script/TTS/animation code; run the animation renderer as a **procedural source** that writes a `generated` video asset and an audio mix asset per scene (or whole video); express the production as an ordinary `EditTimeline` (generated video + audio + caption track from word timings); render with the shared renderer so QC, previews and style rules apply. The legacy caption look is reproduced by a `StyleProfile` rather than the old ASS builder.
## 3. Production formats
Animated-character story (legacy) · talking-head from footage (via `video_editing`) · voice-over + stock/B-roll slideshow · screen-recording explainer. Formats are *profiles + planners*, not separate renderers.
## 4. Gaps to close first
Characterization baseline of a real story render (TTS network needed); env overrides for dirs; JSON progress; non-zero exit on failure; `fetch_clip` B-roll source decision (licensing).
