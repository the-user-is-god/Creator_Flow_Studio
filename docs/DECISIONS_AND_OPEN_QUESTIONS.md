# Decisions and Open Questions
*Version 0.3.*

## Decisions taken
| ID | Decision | Rationale / supersedes |
|---|---|---|
| D-01 | No CreatorFlow-operated services; data local; disclosed external flows only | prompt Part 2 |
| D-02 | Vendor needed legacy modules into the backend repo under `automation/legacy/` when adapted (read-only until then) | open: confirm (Q-01) |
| D-03 | Name: **CreatorFlow Studio**; repos `Creator_Flow_Studio` (docs/schemas), `C-flow` (backend), `short_distribution` (legacy, frozen) | resolves v0.1/0.2 naming drift |
| D-04 | **BYO developer app (Option B)** is the v1 integration mode. v0.2's "publisher-managed preferred" is superseded; a publisher-managed mode may be added later only if the platforms permit and it needs no CreatorFlow server | prompt Part 7 |
| D-05 | Core Editing Engine lives in `app/editing/`; `app/engine/` remains the job engine | avoid two meanings of "engine" |
| D-06 | Nine workflows (not eleven); `style_profile_creation`, `quality_control`, `recommendation_generation` are not workflows | BACKEND_ARCHITECTURE §3 |
| D-07 | Windows, macOS and Linux are all required (v0.2's "macOS later" superseded) | prompt Part 2 |
| D-08 | Timeline = integer frames + rational source times; document stored as JSON per immutable version (not normalised tables) | EDIT_TIMELINE_AND_EDL |
| D-09 | AI proposes, contracts validate, deterministic code renders; no free-form FFmpeg anywhere | non-negotiable rule 8 |
| D-10 | Hard constraints (sentence integrity, model veto) are filters; channel history weight capped at 0.15 | INTELLIGENT_CLIPPING |
| D-11 | Planning and rendering are separate jobs with a human approval gate by default; automation policies may relax it | product safety |
| D-12 | First-run order: render something locally **before** social setup | PRD |
| D-13 | Job status machine stays C-flow's; v0.2 stages are `ProgressEvent.stage` values | SRS §2 |
| D-14 | Ambiguous publish outcome = reconcile, never auto-retry (`ambiguous` ≡ v0.2 `unknown`) | prompt Part 11 |
| D-15 | Interim LLM config via `CFS_LLM_*` env until the vault + `ai_provider_configs` exist | code, Phase 1 |

## Open questions (need an owner's answer)
| ID | Question | Why it matters |
|---|---|---|
| Q-01 | Vendor legacy code into C-flow, or keep a sibling repo? | packaging, history |
| Q-02 | Real baseline footage: provide 2–3 real talking-head videos (+ a reference video) | face tracking, ASR, ranking quality are **unmeasured** |
| Q-03 | Which LLM(s) are targeted (local model size? hosted provider?) | prompt tuning, vision support, cost |
| Q-04 | Transcription engine policy: bundle faster-whisper + model download, or require user install? | install size, offline use |
| Q-05 | Desktop packaging strategy for Python + FFmpeg + models on 3 OSes (sidecar/PyInstaller/embedded) | biggest delivery risk (R-02) |
| Q-06 | TikTok: accept "draft to inbox / per-post consent" as the automation ceiling? | platform guideline conflict |
| Q-07 | Developer accounts available for Google/Meta/TikTok to demonstrate real OAuth? | Phase 6 acceptance |
| Q-08 | Is multi-user/team in v1 or later? (`users.role`, grants are specified, not built) | scope |
| Q-09 | Default approval policy for new installs (recommend: Level 2 "Assisted") | safety vs "full automation" goal |
| Q-10 | Max request size: long word-timed transcripts can exceed the 2 MiB default | adjust `CFS_MAX_REQUEST_BYTES` or add chunked upload |

## Risks
R-01 platform API/policy churn (a quarter of the facts in the capability matrix changed in 2026) · R-02 packaging · R-03 AI ranking/reference quality unproven · R-04 TikTok automation ceiling · R-05 FFmpeg build differences across OSes (`subtitles`/`ass`, `xfade`, `sidechaincompress` required; diagnostics check only `subtitles` today).
