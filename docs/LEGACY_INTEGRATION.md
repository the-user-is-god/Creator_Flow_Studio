# Legacy Integration (`short_distribution@b983604`)
*Version 0.3. Classification: KEEP / EXTEND / PATCH / REFACTOR / REPLACE / NEW. All findings verified by reading code and running what could run (`py_compile`, `check_setup`, `distribute --check/--dry-run`, `make_characters`).*

## 1. Decision for the editing scripts (per product direction: "rebuild the editing engine")
`clipper.py` is **REPLACED by the Core Editing Engine**, with its useful ideas **ported, not wrapped**: sentence-bounded windowing and heuristic scoring → `editing/clipping.py`; Haar face tracking and subject-following crops → `analysis.HaarFaceTracker` + `planner.split_by_subject`; ASS word-highlight captions → `editing/captions.py`; loudness normalisation → render stage. Reasons (each verified): it cannot run (`import pipeline` — file absent; `story_pipeline` lacks `fetch_clip`/`save_history`); aliasing `pipeline→story_pipeline` would then crash in `upload()` with `KeyError: 'fact_summary'` (clipper passes `{title,description,tags}`); `fcntl` import breaks Windows; the top-level handler swallows exceptions (exit 0 on failure); float-second timing, a single scalar score, no persisted breakdown, state in `clips_state.json`; and uploads are retried blindly after uncertain outcomes (duplicate-post risk).
What the rebuild does **not** yet reproduce: `fetch_clip` stock B-roll, split layout, speaker-position hard cuts beyond the face-shift rule, direct upload, `--campaign` text conventions. Those remain in the legacy file for reference.

## 2. Per-file plan
| File | Class | Plan |
|---|---|---|
| `story_pipeline.py` (844 lines) | **EXTEND** (Phase 5) | Keep script generation, fact-check, TTS, character animation, audio mix. Add: env overrides for output/work dirs, JSON progress, non-zero exit on failure, structured result. Its `Renderer.frame(t)`→raw-RGB-pipe renderer becomes a **procedural source**: render to an intermediate `generated` asset; captions/audio then flow through the shared timeline. Its `upload()` is **not** reused (blind retry after uncertain result) — replaced by the publishing adapter. |
| `animator.py`, `audio_gen.py`, `backgrounds.py`, `props.py`, `make_characters.py`, `characters.json` | **KEEP** | invoked via the story adapter; need characterization baselines (`ffprobe` duration/resolution/audio, not byte equality). `make_characters.py` dirties the repo when run — add `.gitignore`. |
| `distribute.py` | **EXTEND → port** (Phase 6) | Preserve the `UploadError(retryable=False)` = "may have happened" semantics and `--retry-ambiguous`; port Meta/TikTok upload logic behind the new platform adapters using the vault, not `.env`/`distribute_tokens.json`. Add reconciliation (new). Pinterest stays legacy-only. |
| `clipper.py` | **REPLACE** | see §1 |
| `check_setup.py` | PATCH | references missing `auth_once.py`, `README`, `env.example`; superseded by `/system/diagnostics` |
| `requirements.txt` | PATCH | unpinned; lacks `opencv`, `faster-whisper` used by clipper/engine |
| `tiktok…txt` | KEEP | domain-verification token; must stay at the hosting root |
| `ARCHITECTURE.md` | doc fix | calls the verification file "empty"; it contains one line without newline |

## 3. State and secret import (Phase 6, additive, idempotent)
`history.json`, `distribution_history.json`, `clips_state.json` → `legacy_import_records` + `published_contents`/`publishing_jobs` (marked `origin=imported`). `distribute_tokens.json`, `token.json`, `.env` tokens → OS vault; originals are **never deleted**; the DB records only that an import happened. Media in `output/`, `sources/` → `media_assets` (hash, dedupe) without moving files unless the user chooses.

## 4. Dependency isolation
Legacy scripts keep their own requirements; the backend imports none of them in-process. Adapters launch them with the worker's allow-listed environment and per-job directories (`CFS_JOB_DIR`, `CFS_PROGRESS_FILE` overrides to be added as PATCHes with unchanged defaults).
