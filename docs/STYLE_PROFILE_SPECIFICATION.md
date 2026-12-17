# Style Profile Specification

*Version 0.3. **The field table below is generated from the contract** (`StyleProfile`, schema 1.0.0) so it matches validation exactly. Behaviour of derivation/versioning: [REFERENCE_BASED_EDITING](REFERENCE_BASED_EDITING.md). JSON Schema: [`schemas/style_profile.schema.json`](../schemas/style_profile.schema.json).*

A profile is **structured data**, never a prompt. Identity: `profile_id`, `name`, `description`, `source_reference_ids`, `channel_account_ids`. `field_provenance` maps JSON-pointer → `{source: reference_analysis|user|default|ai_suggestion, confidence, analysis_id}`. Versions are immutable (`StyleProfileVersion`: version, parent_version, created_by, change_summary, user_approved, rolled_back_to).

| Field | Type | Default | Constraints |
|---|---|---|---|
| `canvas.aspect_ratio` | enum(9:16|1:1|4:5|16:9) | 9:16 | — |
| `canvas.width` | integer | 1080 | minimum=240, maximum=7680 |
| `canvas.height` | integer | 1920 | minimum=240, maximum=7680 |
| `canvas.frame_rate` | Rational | {'num': 30, 'den': 1} | — |
| `pacing.shot_seconds_min` | number | 1.0 | exclusiveMinimum=0 |
| `pacing.shot_seconds_max` | number | 3.5 | exclusiveMinimum=0 |
| `pacing.hook_window_seconds` | number | 2.0 | minimum=0, maximum=15 |
| `pacing.max_silence_seconds` | number | 0.6 | minimum=0, maximum=5 |
| `pacing.remove_filler_words` | boolean | False | — |
| `framing.auto_reframe` | boolean | True | — |
| `framing.layout` | enum(full|split|blur|letterbox) | full | — |
| `framing.subject_position_y` | number | 0.4 | minimum=0.0, maximum=1.0 |
| `framing.face_tracking` | boolean | True | — |
| `framing.speaker_aware` | boolean | False | — |
| `framing.min_hold_seconds` | number | 1.5 | minimum=0 |
| `captions.enabled` | boolean | True | — |
| `captions.font_family` | string | Inter | maxLength=80 |
| `captions.font_size_pct` | number | 5.0 | maximum=20, exclusiveMinimum=0 |
| `captions.weight` | enum(regular|bold|black) | bold | — |
| `captions.color` | string | #FFFFFF | pattern=^#[0-9A-Fa-f]{6}$ |
| `captions.stroke_color` | string | #000000 | pattern=^#[0-9A-Fa-f]{6}$ |
| `captions.stroke_px` | integer | 4 | minimum=0, maximum=20 |
| `captions.position` | enum(top_safe|center|lower_safe|lower_third) | lower_safe | — |
| `captions.max_words_per_line` | integer | 4 | minimum=1, maximum=12 |
| `captions.max_lines` | integer | 2 | minimum=1, maximum=4 |
| `captions.highlight` | enum(none|current_word|keywords) | current_word | — |
| `captions.highlight_color` | string | #FFD400 | pattern=^#[0-9A-Fa-f]{6}$ |
| `captions.animation` | enum(none|pop|fade|typewriter) | pop | — |
| `transitions.preferred` | list[cut|crossfade|fade_black|slide_left|slide_right|zoom] | ['cut'] | — |
| `transitions.frequency` | enum(none|low|medium|high) | low | — |
| `transitions.duration_frames` | integer | 6 | minimum=1, maximum=60 |
| `audio.speech_priority` | boolean | True | — |
| `audio.loudness_target_lufs` | number | -16.0 | minimum=-30, maximum=-8 |
| `audio.music_level_db_below_speech` | number | 18.0 | minimum=0, maximum=40 |
| `audio.ducking_depth_db` | number | 12.0 | minimum=0, maximum=40 |
| `audio.ducking_attack_ms` | integer | 80 | minimum=1, maximum=2000 |
| `audio.ducking_release_ms` | integer | 400 | minimum=1, maximum=5000 |
| `audio.sfx_on_transitions` | boolean | False | — |
| `graphics.lower_thirds` | boolean | False | — |
| `graphics.callouts` | boolean | False | — |
| `graphics.progress_bar` | boolean | False | — |
| `graphics.watermark_asset_id` | string/null | None | — |
| `color.treatment` | enum(none|neutral_contrast|warm|cool|high_contrast|monochrome|lut) | none | — |
| `color.lut_asset_id` | string/null | None | — |
| `color.intensity` | number | 1.0 | minimum=0.0, maximum=1.0 |
| `motion.punch_in_zoom` | boolean | False | — |
| `motion.zoom_max_scale` | number | 1.15 | minimum=1.0, maximum=2.0 |
| `motion.zoom_events_per_minute` | number | 0.0 | minimum=0, maximum=30 |
| `intro_outro.intro_seconds_max` | number | 1.0 | minimum=0, maximum=10 |
| `intro_outro.outro_seconds` | number | 0.0 | minimum=0, maximum=15 |
| `intro_outro.outro_text` | string/null | None | — |
| `constraints.avoid` | list[watermarks|clipped_captions|jump_cut_in_sentence|flashing_effects|loud_music] | [] | — |
| `constraints.max_effects_per_clip` | integer | 3 | minimum=0, maximum=10 |

## How each section is consumed by the engine today
| Section | Consumed by | Status |
|---|---|---|
| canvas | planner canvas size/frame rate | [V] |
| pacing | `subdivide` (shot_seconds_max), `tighten` (max_silence, filler removal); `shot_seconds_min`, `hook_window_seconds` recorded but not yet enforced | [V]/[P] |
| framing | `auto_reframe`, `face_tracking`, `min_hold_seconds` [V]; `layout` ≠ `full`, `speaker_aware`, `subject_position_y` [P] | partial |
| captions | ASS generator (all fields except `typewriter` which degrades to word reveal) | [V] |
| transitions | `preferred[0]` + `duration_frames` at moment boundaries; `frequency` not yet used | partial |
| audio | loudness target (render), music level, ducking | [V]; `speech_priority`, `sfx_on_transitions` [P] |
| graphics | outro title only; lower thirds/callouts/watermark need content sources | [P] |
| color | `none`, `neutral_contrast`, `high_contrast`, `monochrome`, `lut` rendered; `warm`/`cool` recorded, skipped with a decision | partial |
| motion | alternating punch-in (`punch_in_zoom`, `zoom_max_scale`); `zoom_events_per_minute` informs derivation only | partial |
| intro_outro | outro title/duration | partial |
| constraints | `jump_cut_in_sentence` [V]; others recorded | partial |
