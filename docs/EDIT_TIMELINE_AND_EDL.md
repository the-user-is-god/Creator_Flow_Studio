# Edit Timeline and EDL
*Version 0.3. Contract source: `data-contracts/src/creatorflow_contracts/editing.py` → [`schemas/edit_timeline.schema.json`](../schemas/edit_timeline.schema.json), [`edit_project`](../schemas/edit_project.schema.json). Example: `data-contracts/examples/edit_timeline.example.json`.*

## 1. Shape
`EditProject` { identity, workflow, immutable `version`, status, `style_profile` ref, `timeline`, `decisions[]` } with `EditTimeline` { `frame_rate` (rational), `canvas` (even w/h), `duration_frames`, `assets[]` (self-describing refs with sha256/duration/size), `tracks[]` }.
Tracks: `video` (main sequence), `audio`, `caption`, `overlay`. Clips (discriminated by `clip_type`): `media` (source in/out as RationalTime, `timeline_start`/`duration_frames` integers, `speed` rational, `transform`, `audio`, `effects`, `keyframes`, `transition_in`), `caption` (word-timed), `graphic` (lower_third, callout, title, image_overlay). Generated sources (e.g. the legacy animated characters) enter as ordinary assets with role `generated`.

## 2. Validation (all enforced at construction — [V], 69 contract tests)
Unknown fields rejected · even canvas · unique ids · every referenced asset present in `assets` with matching kind for the track · source out > in and ≤ asset duration · **source span = duration × speed within 1 frame** · overlap on a track only under a transition that covers it · transition ≤ clip length (and ≤120 frames) · keyframes inside the clip · caption words ordered/inside the clip · `duration_frames` equals the last clip end · decisions referenced by clips/projects exist · paths relative POSIX only · timezone-aware datetimes.
Closed sets: 5 effect types, 9 transition types, 6 keyframe properties, 4 graphic types. **There is deliberately no escape hatch** (`filtergraph`, `ffmpeg_args`, `command` are rejected as unknown fields; tested).
Service-level (needs DB, [P] for edits): asset ownership/existence, file presence, style-profile ref. `project_render.prepare` already re-validates the stored timeline JSON before use.

## 3. Versioning and provenance
`edit_project_versions` rows are insert-only (timeline JSON + SHA-256 of its canonical form). A render artifact stores the **timeline hash it rendered**, project version, job, renderer + FFmpeg version, and source assets, so any output can be traced to the exact plan [V — asserted in the e2e test]. Schema evolution: `schema_version` semver; additive minor changes keep readers working; a breaking change adds a new `1.x→2.0` migrator and keeps the v1 reader for stored versions (see DATA_CONTRACTS).

## 4. Authoring rules for planners
Plans must tile sources exactly; transitions cannot exceed adjacent shots; reframing is expressed as `Transform.crop` in **source pixels** (display orientation); zoom ≥ 1.0 for fill clips; position offsets move the crop window within the available overscan (so they have no effect at scale 1.0).
