# Media Asset Architecture
*Version 0.3. Import/dedupe/probe/transcript import/analysis primitives **[V]**; thumbnails, proxies, fingerprints beyond SHA-256, analysis cache tables **[P]**.*
## 1. Asset model
`media_assets`: kind (video/audio/image/subtitle/other), role (source, reference, generated, clip, export, thumbnail, proxy, b_roll, music, sfx), relative path, SHA-256, size, immutable flag, rights attestation, parent link for derivatives, JSON metadata (probe summary, transcript path), file state. One registry for every file the app knows about; `ContentItem` remains the publishable library entry.
## 2. Ingest [V]
Validate path (data dir or allowed roots) → stream-hash → **copy** into `media/<role dir>/<sha12>-<safe name>` → ffprobe (reject unreadable media, leave nothing behind) → record. Rotation metadata honoured for display size. Variable-frame-rate detection is recorded; the renderer normalises frame rate per clip (`fps` filter). [P] optional CFR proxy for very irregular sources.
## 3. Analysis products
Transcript (contract JSON, stored under `media/analysis/<asset>/transcript.json`, referenced from asset metadata until the `transcripts` tables land), cuts/silences/loudness/luma/palette (computed per job; caching by `(asset, type, params hash)` via `analysis_runs` [P]), subject track (per job). Each analysis records engine and **locality**.
## 4. Rules
Sources never modified; derived files are new assets; all paths relative; integrity re-checked at restore; assets in use by projects are soft-deleted only.
