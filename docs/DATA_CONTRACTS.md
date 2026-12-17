# Data Contracts
*Version 0.3. Source of truth: `data-contracts/src/creatorflow_contracts/*.py` (Pydantic v2). Generated artefacts: [`schemas/`](../schemas/) (20 JSON Schemas, draft 2020-12) and `data-contracts/examples/` (one validated payload each). `C-flow/backend/app/contracts/` is a vendored copy (sync check = CI TODO).*

## Contract index
| Contract (`kind`) | Module | Purpose | Key validation rules |
|---|---|---|---|
| `media_asset`, `media_probe` | media | registry entry, ffprobe result | relative POSIX path; sha256; ≥1 stream |
| `transcript`, `scene_analysis` | media | word-timed text; shots/scenes | ms integers; frames for shots |
| `reference_analysis` | editing | observed properties as measured/estimated/unknown | unknown ⇒ confidence 0, no value |
| `style_profile`, `style_profile_version` | editing | structured, versioned style | min≤max shot; LUT iff treatment=lut; version chain; rollback names target |
| `edit_timeline`, `edit_project`, `edit_decision` | editing | the EDL ([EDIT_TIMELINE_AND_EDL](EDIT_TIMELINE_AND_EDL.md)) | see that document §2 |
| `render_profile`, `render_artifact`, `quality_report` | editing | output settings, lineage, QC | `passed` ⇔ no failed check |
| `clip_candidate` | clipping | ranked segment + score breakdown | total = weighted mean of components; one score per dimension; end > start |
| `developer_app_config` | social | BYO app metadata (no secrets) | secret only as `cfs:` vault ref; loopback redirect must be loopback; PKCE encoding consistent |
| `social_account_capability` | social | per-operation status with reason | missing = required − granted; not `ready` if scopes missing |
| `publishing_request` | social | one destination, idempotent | scheduled+approval-required must be approved; explicit disclosures |
| `analytics_snapshot` | social | one observation (original metric names + definitions) | partial/failed must say why |
| `recommendation`, `recommendation_evidence` | social | explainable recommendation | <10 samples can't be medium/high; correlational can't be high; ≥1 limitation |

## Rules common to all contracts
`extra="forbid"`; `schema_version` semver (`1.0.0`) and `kind` discriminator; exact time (rational / frames, never float seconds for edits); timezone-aware UTC datetimes only; relative POSIX paths only; no field may hold a secret (a test scans every contract's fields).
**Compatibility:** additive optional fields = minor (readers of 1.x accept); renames/removals/semantic changes = major with a stored-document migrator; stored `*_json` rows keep their `schema_version` so old versions stay readable. Regenerate and test: `cd data-contracts && python generate.py && pytest` (69 tests, including rejection cases and mutation checks).
