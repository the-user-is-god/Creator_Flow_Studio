# Local Style Learning, Editing and Channel Optimization Specification
**Version:** 0.2

## 1. Purpose

Create a local intelligence layer that learns two distinct things:
1. **Creative/editing preferences:** how the creator wants videos to look and feel.
2. **Channel performance patterns:** which content and packaging choices have historically performed better on that creator's channel.

Do not merge these into one opaque AI prompt. Keep the style model and performance model separate, then let the planner use both.

## 2. Style profile model

A style profile is a versioned, editable configuration. Suggested fields:

```json
{
  "profile_id": "local-id",
  "name": "Fast educational shorts",
  "version": 1,
  "canvas": {"aspect_ratio": "9:16", "resolution": "1080x1920"},
  "pacing": {"target_shot_seconds": [1.0, 3.5], "hook_window_seconds": 2.0},
  "framing": {"speaker_position": "upper_center", "auto_reframe": true},
  "captions": {"enabled": true, "position": "lower_safe_area", "highlight_keywords": true},
  "transitions": {"preferred": ["hard_cut"], "frequency": "low"},
  "audio": {"speech_priority": true, "music_ducking": true},
  "graphics": {"lower_thirds": true, "callouts": true},
  "color": {"treatment": "neutral_contrast"},
  "intro_outro": {"intro_seconds_max": 1.0},
  "constraints": {"avoid": ["watermarks", "clipped_captions"]}
}
```

This is illustrative; implement a validated schema and extend it based on actual renderer capabilities.

## 3. Reference analysis pipeline

1. Probe duration, dimensions, frame rate, codec and audio tracks.
2. Sample frames and detect shot boundaries.
3. Analyze transcript and speech timing.
4. Estimate cut rhythm, shot length, framing changes, zooms, transitions, caption placement, overlay patterns and audio balance.
5. Produce a draft profile with confidence per property.
6. Present an editor for user corrections.
7. Save the approved profile and source reference metadata.

Some style properties cannot be reliably inferred from a flattened MP4. The UI must mark unknown/low-confidence properties rather than inventing source layers.

## 4. Edit decision list

The planner should output a structured timeline, not just prose:
- source file and source in/out points;
- output start and duration;
- crop/reframe and motion keyframes;
- caption text and word timing;
- overlays and callouts;
- transition type and duration;
- audio gain, ducking and fades;
- B-roll/asset references;
- profile version;
- rationale and confidence for AI-selected moments.

The renderer executes this plan deterministically. A user edit can be saved as a profile adjustment only after explicit confirmation.

## 5. Performance data model

For every published item, store:
- platform/account/content ID;
- publication timestamp and timezone;
- title, description, tags/hashtags and thumbnail reference;
- content topic and format;
- duration and aspect ratio;
- hook type and transcript-derived features;
- style profile ID/version;
- edit features (cut rate, caption density, shot changes, etc.);
- analytics snapshots at defined windows (e.g. 1 day, 7 days, 28 days where supported);
- metric definitions and API source.

Never combine platform metrics with different definitions without labeling them.

## 6. Recommendation engine

The first version should be explainable and mostly statistical:
- establish a channel baseline by platform and content type;
- compare similar content cohorts;
- account for sample size and observation window;
- detect recurring patterns, not one-off winners;
- rank candidate topics, hooks, titles, keywords and hashtags;
- estimate uncertainty;
- produce a testable recommendation.

Example recommendation:
“Among 18 comparable short videos in the last 90 days, clips with a question-led opening had a higher median 7-day view count than statement-led openings. Confidence: low-to-medium; sample is small. Test this opening style on the next three comparable uploads.”

Do not say “this hashtag is viral” based only on a creator's old posts.

## 7. Feedback loop

1. Capture recommendation and evidence.
2. User accepts, rejects, edits or ignores it.
3. If accepted, record which content used it.
4. Retrieve later analytics snapshots.
5. Compare against the chosen baseline/cohort.
6. Update recommendation confidence.
7. Keep a changelog and allow rollback.

Start with suggestions and user approval. Only introduce automatic changes after sufficient evidence and a user-configured policy.

## 8. Clip ranking

Candidate score can combine:
- hook strength;
- self-contained context;
- narrative payoff;
- transcript clarity;
- visual activity;
- emotional/educational value;
- duration fit;
- channel-specific historical performance.

Expose score components and allow the user to change weights. Do not let historic performance override factual accuracy, source context, or user intent.

## 9. Quality gates
- Every rendered clip links to its source and edit plan.
- Every edit plan identifies the style profile version.
- Low-confidence reference properties are reviewable.
- Recommendations expose evidence, sample size, and uncertainty.
- User can disable learning or delete its local history.
- No external service receives source media unless selected and disclosed.
