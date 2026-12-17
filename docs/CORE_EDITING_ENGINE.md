# Core Editing Engine
*Version 0.3. Code: `C-flow/backend/app/editing/` + `app/workflows/editing.py`. Timeline spec: [EDIT_TIMELINE_AND_EDL](EDIT_TIMELINE_AND_EDL.md). Tags: **[V]** built and tested · **[P]** planned · **[X]** deliberately unsupported.*

One engine serves all four systems. Workflows only orchestrate; every media operation lives here.

```
media (probe, analysis)  →  PLANNING (AI proposes)  →  EditProject{timeline, decisions}
                                                         │  validated by the typed contract at construction
                                                         ▼
                                  human review / approval gate (project status)
                                                         ▼
                           RENDER (deterministic FFmpeg)  →  QUALITY REPORT  →  artifact + provenance
```
**AI never reaches the renderer.** Models return JSON that is schema-validated (`llm.ask`), then deterministic code builds clips; the `EditTimeline` contract rejects anything inconsistent *before* rendering. There is no field in any contract that carries FFmpeg filter text.

## 1. Modules [V]
| Module | Responsibility |
|---|---|
| `ffmpeg.py` | the only place that builds FFmpeg/ffprobe argv (argument arrays, no shell); `probe()` → `MediaProbe` |
| `analysis.py` | measured analysis: cut detection, EBU R128 loudness, silence, picture stats, palette; `SubjectTracker` (Haar face tracker); transcript loaders (contract, legacy clipper cache, optional faster-whisper) |
| `llm.py` | OpenAI-compatible client, strict JSON validation with bounded repair, external-provider acknowledgement gate, usage records |
| `clipping.py` | sentence-boundary windows → measured/heuristic features → validated LLM judgement → transparent ranking |
| `reference.py` | reference analysis (measured / estimated / unknown) → draft `StyleProfile` with per-field provenance |
| `planner.py` | `Builder` (frame-exact clips, subject-following reframe, captions, audio, decisions), `plan_clip`, `plan_edit` |
| `captions.py` | ASS generation for captions (word highlight, wrap, animation) and text graphics |
| `render.py` | `FFmpegRenderer`: validated timeline → MP4 |
| `qc.py` | `QualityReport` with 13 checks |

## 2. Renderer capability [V unless marked]
Video: sequential main track with hard cuts, gap fill, and `xfade` transitions (crossfade, fade-black/white, slide, wipe, zoom); overlay tracks (picture overlays, image overlays) with time-windowed overlay; crop in source pixels; fit modes fill/fit/stretch/none; keyframed scale (linear / ease-in / ease-out / ease-in-out / hold) and constant zoom; colour (`eq`), blur, vignette, sharpen, LUT (intensity 1.0 only); speed 0.25–4×. Audio: per-clip trim, gain, fades, speed, automatic crossfade over overlapping clips, role buses (speech/music/sfx/other), **music ducking by sidechain compression** from the speech bus, `alimiter`, single-pass `loudnorm` to the profile target, padding to exact length, silent track if none. Output: H.264/H.265 + AAC, `faststart`, preview profile (540×960).
Text: captions and lower-third/title/callout graphics via one generated ASS file.
Safety: long filter graphs go through `-filter_complex_script` (Windows 32 k command limit); cancellation terminates FFmpeg; progress from `-progress`.
**[X] Not supported (raise `RenderError`, never silently ignored):** clip rotation; scale < 1.0 on fill clips; LUT intensity < 1; position offsets on un-zoomed overlay clips. **[P]** `split` and `blur` layouts and B-roll *planning* (the renderer can composite overlays; the planner does not yet generate them); typewriter caption mode degrades to per-word reveal.
Known approximation: ducking depth maps to a compressor ratio (`depth_dB/2`), so the achieved attenuation is not exactly the requested depth; QC measures only overall loudness.

## 3. Time model
Timeline positions are integer frames at the timeline frame rate; source ranges are `RationalTime` (value/scale, default 90 000). Float seconds appear only at the FFmpeg command boundary (µs precision). The contract requires `source_span ≈ duration_frames × speed` within 1 frame; the planner allocates sub-shots so they tile a range exactly (tested).

## 4. Planning behaviours [V]
* **Reframe:** subject samples → median-smoothed positions → new shot only when the subject moves >10 % of width for ≥2 samples **and** the shot has held ≥ `min_hold_seconds`; crop window follows the subject; no subject → centre crop and a decision that says so.
* **Tighten:** pauses longer than `max_silence_seconds` and (optionally) filler words become cuts at word boundaries (140 ms pad).
* **Pace:** takes longer than 1.5× `shot_seconds_max` are subdivided at word gaps (≥120 ms when `jump_cut_in_sentence` is avoided); alternate shots punch in to `zoom_max_scale` when the profile enables it.
* **Transitions** are clamped so they never exceed the neighbouring shots (a defect found and fixed during testing).
* **Captions:** word timings mapped through every kept range; emphasis from model keywords (verified present in the text) and numbers; filler removal honoured.
* **Decisions:** every selection/reframe/caption choice is an `EditDecision` with rationale, confidence and evidence pointers.

## 5. Quality control — 13 checks [V]
`file_exists, readable, duration (±max(0.1 s, 3 frames)), resolution, aspect_ratio, frame_rate, audio_present, audio_not_silent, not_black, caption_bounds, codec_compat (codec, pix_fmt, AAC, faststart atom order), size_limit, loudness (±2 LU pass, ±5 warn)`. All are measured with FFprobe/FFmpeg **except `caption_bounds`, which is a geometric estimate** (wrapping + safe-area model) and is labelled as such. Tests prove QC fails on: missing file, black video, silent audio, wrong resolution/frame-rate/aspect, missing audio. A failed QC keeps the artifact, marks the project `awaiting_review`, and must block publishing/automation (policy in AUTOMATION_POLICIES, [P]).

## 6. Verification status
| Claim | Evidence |
|---|---|
| Real multi-track render (crossfade, zoom, captions, lower-third, ducked music) passes QC | `tests/editing/test_engine_pipeline.py` (real FFmpeg), frames inspected visually |
| Planner output is rejected if inconsistent | contract tests (69) + planner defects caught by them |
| Full path API → worker → ingest → downloadable 1080×1920 H.264 file | `tests/test_editing_workflows.py` (11) |
| Face tracking | **Only the no-face fallback and an injected tracker are verified.** The Haar detector ran but found no face in synthetic media; no real talking-head footage was available. Needs a baseline on real footage. |
| Speech recognition | `FasterWhisperTranscriber` exists but is **unexecuted** (package not installed in the build sandbox); transcripts were supplied via import. |
| LLM behaviour | Verified against a fake OpenAI-compatible server over real HTTP (JSON repair, retries, veto, hallucination guards). **No real model has been evaluated**; ranking quality is unmeasured. |
