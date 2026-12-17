# Testing Strategy
*Version 0.3.*

## 1. Layers and current evidence
| Layer | Tooling | Status |
|---|---|---|
| Contracts / schemas | pytest + jsonschema; negative cases; mutation checks | **[V] 69 tests**; every contract round-trips and validates against its emitted schema; each semantic rule has a rejecting test |
| Database & migrations | up/down, model-drift, FK/unique, restart persistence | **[V]** (11 tests) incl. the editing slice |
| API & auth | TestClient, real middleware | **[V]** |
| Worker, cancel, timeout, crash, recovery, shutdown | **real subprocesses** | **[V] 36 tests**; mutation-checked safety rules |
| Rendering integration | **real FFmpeg**, generated media, frames inspected | **[V] 21 tests** incl. QC negative cases |
| End-to-end | API → supervisor → worker → ingest → download, fake OpenAI-compatible server over HTTP | **[V] 11 tests** |
| OAuth / platform adapters / analytics / recommendations | mocked providers, recorded fixtures | [P] Phases 6–7 |
Total in the C-flow working copy: **131 passing**; contracts package: **69 passing**. Gaps: Windows/macOS CI, real-footage baselines, `faster-whisper` path, real LLM evaluation.

## 2. Rules
No test needs real credentials, models or network. FFmpeg is required (diagnostics check). Media fixtures are generated at test time (no binaries committed). Byte-identical MP4 comparison is never used: assert duration (±3 frames), resolution, fps, streams, codec, loudness, QC results, and inspect sampled frames. Safety properties get a **mutation check** (break the rule on purpose, see a test fail). Ordered-journey tests (`test_editing_workflows.py`) share state and must run in file order.

## 3. Characterization baselines for legacy renderers [P — needs real runs]
Before touching `story_pipeline`: run a fixed `--script` JSON, record `ffprobe` duration/resolution/fps/audio, caption timing (ASS events), 5 sampled-frame perceptual hashes with tolerance. Re-run after each patch.

## 4. Quality gates for AI features (not just protocol tests)
Clip ranking: hand-rate top-5 on ≥3 real videos → acceptance rate target set by the owner (suggest ≥60 % of top-3 usable). Reference matching: owner scores "feels like the reference" 1–5 on ≥3 pairs. Recommendations: backtest on historical posts; a recommendation may not exceed `low_medium` below n=10 (enforced by contract).

## 5. Acceptance criteria per system (owner of SRS §4 reference)
**Video production:** topic/script → rendered video passing QC with no manual terminal use; legacy CLI output unchanged vs baseline.
**Reference editing:** analysis labels every property measured/estimated/unknown; profile versions immutable with rollback; applying a profile never alters the source; provenance on each field. *Slice [V]; real-reference fidelity [P].*
**Clipping:** every candidate starts/ends on sentence boundaries [V]; score breakdown reproducible from stored rows [V]; vetoed windows never offered [V]; rendered clip carries lineage to candidate/plan/artifact [V]; QC passes [V].
**Channel intelligence:** sample-size/confidence rules enforced [V in contract]; outcome re-evaluation of accepted recommendations [P].
