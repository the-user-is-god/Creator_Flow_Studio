"""Validate dbspec against the REAL C-flow models, then emit DATA_DICTIONARY.md and a summary JSON."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
CFLOW = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
sys.path.insert(0, str(CFLOW / "backend"))
import dbspec
import app.models  # noqa
from app.core.database import Base

T = dbspec.T
for mig, names in dbspec.GROUPS.items():
    for n in names:
        assert n in T, f"GROUPS names unknown table {n}"
        T[n]["mig"] = mig
unassigned = [n for n, v in T.items() if v["status"] != "KEEP" and not v["mig"]]
assert not unassigned, f"tables without migration slot: {unassigned}"
dupes = [n for n in T if sum(n in g for g in dbspec.GROUPS.values()) > 1]
assert not dupes, dupes

errors = []
# 1. existing tables: spec 'keep' columns must equal the real columns exactly
real = {t.name: [c.name for c in t.columns] for t in Base.metadata.tables.values()}
for n, v in T.items():
    if v["status"] in ("KEEP", "EXTEND"):
        if n not in real: errors.append(f"{n}: marked {v['status']} but not in C-flow"); continue
        if sorted(real[n]) != sorted(v["keep"]): errors.append(f"{n}: keep columns differ from C-flow: spec-real={set(v['keep'])-set(real[n])} real-spec={set(real[n])-set(v['keep'])}")
    elif n in real and n not in dbspec.IMPLEMENTED_SLICE: errors.append(f"{n}: marked NEW but already exists in C-flow and is not declared in IMPLEMENTED_SLICE")
deferred = {}
for n in dbspec.IMPLEMENTED_SLICE:
    if n not in real: errors.append(f"{n}: declared implemented but absent from C-flow"); continue
    specc = {c.split(":")[0] for c in T[n]["cols"]} | {"id", "created_at", "updated_at"}
    if set(real[n]) - specc: errors.append(f"{n}: implemented columns not in spec: {set(real[n]) - specc}")
    deferred[n] = sorted(specc - set(real[n]))
missing = set(real) - set(T)
if missing: errors.append(f"C-flow tables absent from spec: {missing}")

def parse(c):
    name, _, typ = c.partition(":")
    return name, typ
def colnames(v):
    base = list(v["keep"]) + [parse(c)[0] for c in v["add"]] + [parse(c)[0] for c in v["cols"]]
    return set(base) | {"id", "created_at", "updated_at"}
# 2/3. FK targets, uniq/idx columns, migration ordering
created = lambda n: T[n]["mig"] if T[n]["status"] == "NEW" else "0001"   # an EXTENDed table already exists; only its new columns arrive later
src_mig = lambda n: T[n]["mig"] or "0001"
fkcount = 0
for n, v in T.items():
    for c in v["add"] + v["cols"]:
        for m in re.finditer(r"fk:([a-z_]+)", c):
            fkcount += 1
            tgt = m.group(1)
            if tgt not in T: errors.append(f"{n}.{parse(c)[0]} -> unknown table {tgt}")
            elif created(tgt) > src_mig(n): errors.append(f"{n}.{parse(c)[0]} (mig {src_mig(n)}) references {tgt} created LATER in mig {created(tgt)}")
    cn = colnames(v)
    for group in v["uniq"] + v["idx"]:
        for col in group:
            if col not in cn: errors.append(f"{n}: index/unique column {col} not declared")
# 4. every entity the product spec names is a table or has a recorded disposition
DISP = {  # entity -> (disposition, where)
 "MediaAsset": "media_assets", "MediaProbe": "media_probes", "MediaThumbnail": "media_thumbnails", "MediaProxy": "media_proxies",
 "MediaMetadata": "FOLDED into media_assets.metadata_json/tags_json", "MediaAnalysis": "analysis_runs (+typed result tables)", "MediaFingerprint": "media_fingerprints",
 "MediaSourceReference": "media_source_references", "Transcript": "transcripts", "TranscriptSegment": "transcript_segments", "Speaker": "speakers",
 "Scene": "scenes", "Shot": "shots", "AudioAnalysis": "audio_analyses", "VisualFeature": "visual_features", "AnalysisRun": "analysis_runs",
 "EditProject": "edit_projects", "EditProjectVersion": "edit_project_versions", "Timeline": "JSON document in edit_project_versions.timeline_json",
 "TimelineTrack": "JSON in timeline_json (indexed via project_asset_usage)", "TimelineClip": "JSON in timeline_json (indexed via project_asset_usage)",
 "TimelineTransition": "JSON in timeline_json", "TimelineEffect": "JSON in timeline_json", "TimelineKeyframe": "JSON in timeline_json",
 "Caption": "JSON (CaptionClip) in timeline_json", "EditDecision": "edit_decisions", "RenderProfile": "render_profiles", "RenderArtifact": "render_artifacts", "QualityReport": "quality_reports",
 "StyleProfile": "style_profiles", "StyleProfileVersion": "style_profile_versions", "StyleReference": "style_references", "StyleObservation": "style_observations", "StyleProfileChange": "style_profile_changes",
 "ClipAnalysis": "clip_analyses", "ClipCandidate": "clip_candidates", "ClipScore": "clip_scores", "ClipSelection": "clip_selections", "ClipRender": "clip_renders",
 "AIProviderConfig": "ai_provider_configs", "AIModelConfig": "ai_model_configs", "AIModelCapability": "ai_model_capabilities", "AITaskRouting": "ai_task_routing", "AIUsageRecord": "ai_usage_records",
 "DeveloperAppConfig": "developer_app_configs", "OAuthConnection": "oauth_connections", "SocialAccount": "social_accounts", "SocialAccountCapability": "social_account_capabilities",
 "PublishingJob": "publishing_jobs", "PublishingAttempt": "publishing_attempts", "PublishingResult": "publishing_results",
 "AnalyticsMetricDefinition": "analytics_metric_definitions", "AnalyticsSnapshot": "analytics_snapshots", "ContentPerformanceFeature": "content_performance_features",
 "ChannelBaseline": "channel_baselines", "ContentCohort": "content_cohorts", "Recommendation": "recommendations", "RecommendationEvidence": "recommendation_evidence",
 "RecommendationFeedback": "recommendation_feedback", "Experiment": "experiments", "ExperimentObservation": "experiment_observations",
 "User": "users", "UserSession": "user_sessions", "Workflow": "workflows", "Job": "jobs", "JobEvent": "job_events", "ContentItem": "content_items",
 "OAuthState": "oauth_states", "Credential": "credentials", "Settings": "app_settings"}
for ent, where in DISP.items():
    first = re.split(r"[ (]", where)[0]
    if where.islower() or re.fullmatch(r"[a-z_]+", first):
        if first not in T: errors.append(f"disposition for {ent} names unknown table {first}")
if errors:
    print("\n".join("ERROR " + e for e in errors)); sys.exit(1)

new = [n for n in T if T[n]["status"] == "NEW"]; ext = [n for n in T if T[n]["status"] == "EXTEND"]; keep = [n for n in T if T[n]["status"] == "KEEP"]
summary = dict(implemented=len(dbspec.IMPLEMENTED_SLICE), total=len(T), new=len(new), extend=len(ext), keep=len(keep), fks=fkcount, migrations=sorted(dbspec.GROUPS), entities_mapped=len(DISP))
(OUT / "db_summary.json").write_text(json.dumps(summary, indent=2))

# ------------------------------------------------------------------ render DATA_DICTIONARY.md
def render_cols(v):
    rows = []
    for c in v["keep"]: rows.append((c, "existing", "C-flow 0001", ""))
    for c in v["add"]: rows.append((parse(c)[0], parse(c)[1] or "", f"ADD @ {v['mig']}", ""))
    for c in v["cols"]: rows.append((parse(c)[0], parse(c)[1] or "", f"NEW @ {v['mig']}", ""))
    return rows
md = ["# Data Dictionary", "", "> **Generated** from `tools/dbspec.py` and validated against the real C-flow SQLAlchemy models by `tools/build_db_docs.py` "
      f"({summary['total']} tables, {summary['implemented']} already implemented in C-flow revision 0002: {summary['keep']} KEEP, {summary['extend']} EXTEND, {summary['new']} NEW; {summary['fks']} foreign keys; all foreign keys resolve and no migration references a table created later). "
      "Do not edit by hand; edit the spec and regenerate. Design rationale lives in [DATABASE.md](DATABASE.md).", "",
      "Conventions: `id` is a 32-char UUID-hex string PK on every table. Timestamps are timezone-aware UTC. `?` = nullable. Types: `fk:<table>`, `enum(a|b)`, `json`, `relpath` (POSIX path relative to the data directory), `sha256` (64 hex). "
      "Unless stated otherwise every table also has `created_at` and `updated_at`.", ""]
doms = []
for n, v in T.items():
    if v["domain"] not in doms: doms.append(v["domain"])
for d in doms:
    md += [f"## Domain: {d}", ""]
    for n, v in T.items():
        if v["domain"] != d: continue
        impl = n in dbspec.IMPLEMENTED_SLICE
        md += [f"### `{n}`  — {v['status']}" + (f" (target slot {v['mig']})" if v["mig"] else "") + ("  ✅ **IMPLEMENTED** in C-flow revision `0002`" + (f"; deferred columns: {', '.join('`'+c+'`' for c in deferred[n])}" if deferred.get(n) else "") if impl else ""), "", v["purpose"], ""]
        md += ["| Column | Type / default | Origin |", "|---|---|---|"]
        for c, typ, org, _ in render_cols(v): md.append(f"| `{c}` | {typ} | {org} |")
        if v["uniq"]: md += ["", "Unique: " + "; ".join("(" + ", ".join(u) + ")" for u in v["uniq"])]
        if v["idx"]: md += ["", "Indexes: " + "; ".join("(" + ", ".join(i) + ")" for i in v["idx"])]
        if v["notes"]: md += ["", "> " + v["notes"]]
        md.append("")
md += ["## Entity disposition (every entity named in the product specification)", "", "| Entity | Disposition |", "|---|---|"]
md += [f"| {e} | {w if not w.islower() else '`'+w+'`'} |" for e, w in DISP.items()]
(OUT / "DATA_DICTIONARY.md").write_text("\n".join(md) + "\n")
mig = {m: names for m, names in dbspec.GROUPS.items()}
(OUT / "migration_groups.json").write_text(json.dumps(mig, indent=2))
print(json.dumps(summary))
