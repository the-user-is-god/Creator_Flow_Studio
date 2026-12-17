import json, pathlib, sys
import pytest
from pydantic import ValidationError
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
import examples as ex
from creatorflow_contracts import SCHEMAS
from creatorflow_contracts.editing import EditTimeline, MediaClip, Transition, StyleProfileVersion, StyleProfile, ColorRules
from creatorflow_contracts.clipping import ClipCandidate
from creatorflow_contracts.social import DeveloperAppConfig, SocialAccountCapability, Recommendation, AnalyticsSnapshot
from creatorflow_contracts.media import MediaAssetMeta
import jsonschema


def tl(**mut):
    d = ex.timeline().model_dump(mode="json")
    for path, v in mut.items():
        node = d
        parts = path.split("__")
        for p in parts[:-1]:
            node = node[int(p)] if p.isdigit() else node[p]
        node[int(parts[-1]) if parts[-1].isdigit() else parts[-1]] = v
    return d


@pytest.mark.parametrize("name", sorted(SCHEMAS))
def test_example_roundtrips_and_matches_json_schema(name):
    inst = ex.ALL[name]()
    payload = json.loads(inst.model_dump_json(exclude_none=True))
    assert SCHEMAS[name].model_validate(payload) == inst                       # python round trip
    schema = json.loads((ROOT.parent / "schemas" / f"{name}.schema.json").read_text())
    jsonschema.validate(payload, schema)                                        # emitted schema accepts it
    assert payload["schema_version"] == "1.0.0" and payload["kind"] == name or name == "edit_decision"


@pytest.mark.parametrize("name", sorted(SCHEMAS))
def test_unknown_fields_rejected(name):
    payload = json.loads(ex.ALL[name]().model_dump_json(exclude_none=True))
    payload["surprise"] = 1
    with pytest.raises(ValidationError):
        SCHEMAS[name].model_validate(payload)


def test_free_form_ffmpeg_escape_hatches_do_not_exist():
    for bad in ("filtergraph", "ffmpeg_args", "command", "shell"):
        d = tl(); d["tracks"][0]["clips"][0][bad] = "drawtext=...;movie=/etc/passwd"
        with pytest.raises(ValidationError):
            EditTimeline.model_validate(d)
    d = tl(); d["tracks"][0]["clips"][0]["effects"] = [{"type": "drawtext", "text": "x"}]
    with pytest.raises(ValidationError):
        EditTimeline.model_validate(d)


def test_timeline_rejects_overlap_without_transition():
    d = tl(); c = dict(d["tracks"][0]["clips"][0]); c.update(clip_id="clip-v-0002", timeline_start=400, decision_ids=[])
    d["tracks"][0]["clips"].append(c); d["duration_frames"] = 850
    with pytest.raises(ValidationError, match="overlap"):
        EditTimeline.model_validate(d)


def test_timeline_allows_overlap_covered_by_transition():
    d = tl(); c = dict(d["tracks"][0]["clips"][0]); c.update(clip_id="clip-v-0002", timeline_start=440, decision_ids=[], effects=[], keyframes=[],
                                                              source_in={"value": 69_228_000, "scale": 90000}, source_out={"value": 70_578_000, "scale": 90000},
                                                              transition_in={"type": "crossfade", "duration_frames": 10})
    d["tracks"][0]["clips"].append(c); d["duration_frames"] = 890
    EditTimeline.model_validate(d)


@pytest.mark.parametrize("mutation,match", [
    ({"tracks__0__clips__0__source_out": {"value": 69_228_000 + 9_000_000_000, "scale": 90000}}, "exceeds asset duration"),
    ({"tracks__0__clips__0__source_out": {"value": 67_878_000 + 90000, "scale": 90000}}, "does not match duration"),
    ({"tracks__0__clips__0__asset_id": "asset-missing-01"}, "missing from assets"),
    ({"duration_frames": 451}, "!= last clip end"),
    ({"tracks__0__clips__0__keyframes__1__frame": 450}, "keyframe beyond"),
    ({"canvas__width": 1081}, "even"),
    ({"tracks__0__clips__0__speed": {"num": 8, "den": 1}}, "speed"),
])
def test_timeline_semantic_rejections(mutation, match):
    with pytest.raises(ValidationError, match=match):
        EditTimeline.model_validate(tl(**mutation))


def test_track_type_rules():
    d = tl(); d["tracks"][3]["clips"] = d["tracks"][1]["clips"]          # media clip on a caption track
    with pytest.raises(ValidationError, match="not allowed"):
        EditTimeline.model_validate(d)
    d = tl(); d["assets"][1]["media_kind"] = "image"                      # image used as audio-track source
    with pytest.raises(ValidationError):
        EditTimeline.model_validate(d)


def test_project_rejects_dangling_decision_references():
    d = ex.edit_project().model_dump(mode="json"); d["decisions"] = d["decisions"][:1]
    with pytest.raises(ValidationError, match="unknown decision"):
        ex.EditProject.model_validate(d)


@pytest.mark.parametrize("bad", ["/etc/passwd", "../x.mp4", "C:\\x.mp4", "a\\b.mp4", "a/../../b.mp4"])
def test_paths_must_be_relative_posix(bad):
    d = ex.media_asset().model_dump(mode="json"); d["file_path"] = bad
    with pytest.raises(ValidationError):
        MediaAssetMeta.model_validate(d)


def test_style_version_chain_and_lut_rules():
    d = ex.style_profile_version().model_dump(mode="json"); d["parent_version"] = None
    with pytest.raises(ValidationError, match="name their parent"):
        StyleProfileVersion.model_validate(d)
    d = ex.style_profile_version().model_dump(mode="json"); d.update(created_by="rollback")
    with pytest.raises(ValidationError, match="rolled_back_to"):
        StyleProfileVersion.model_validate(d)
    with pytest.raises(ValidationError):
        ColorRules(treatment="lut")
    with pytest.raises(ValidationError):
        StyleProfile.model_validate({**ex.style_profile().model_dump(mode="json"), "pacing": {"shot_seconds_min": 5, "shot_seconds_max": 1}})


def test_clip_score_math_is_enforced():
    d = ex.clip_candidate().model_dump(mode="json"); d["total_score"] = 0.99
    with pytest.raises(ValidationError, match="weighted mean"):
        ClipCandidate.model_validate(d)
    d = ex.clip_candidate().model_dump(mode="json"); d["scores"].append(d["scores"][0])
    with pytest.raises(ValidationError, match="once"):
        ClipCandidate.model_validate(d)


def test_recommendations_cannot_overclaim():
    d = ex.recommendation().model_dump(mode="json"); d.update(confidence="high")
    with pytest.raises(ValidationError):
        Recommendation.model_validate(d)
    d = ex.recommendation().model_dump(mode="json"); d.update(sample_size=4, confidence="medium")
    with pytest.raises(ValidationError, match="fewer than 10"):
        Recommendation.model_validate(d)
    d = ex.recommendation().model_dump(mode="json"); d["limitations"] = []
    with pytest.raises(ValidationError):
        Recommendation.model_validate(d)


def test_capability_must_explain_missing_scopes():
    d = ex.capability().model_dump(mode="json"); d["missing_scopes"] = []
    with pytest.raises(ValidationError, match="missing_scopes"):
        SocialAccountCapability.model_validate(d)
    d = ex.capability().model_dump(mode="json"); d["status"] = "ready"
    with pytest.raises(ValidationError, match="cannot be ready"):
        SocialAccountCapability.model_validate(d)


def test_developer_app_has_no_secret_fields_and_validates_redirects():
    fields = set(DeveloperAppConfig.model_fields)
    assert not {f for f in fields if "secret" in f and not f.endswith("vault_ref")}
    d = ex.developer_app().model_dump(mode="json"); d["redirect_uri"] = "http://evil.example/cb"
    with pytest.raises(ValidationError, match="loopback"):
        DeveloperAppConfig.model_validate(d)
    d = ex.developer_app().model_dump(mode="json"); d["client_secret_vault_ref"] = "GOCSPX-plaintext-secret"
    with pytest.raises(ValidationError):
        DeveloperAppConfig.model_validate(d)


def test_no_contract_has_a_secret_bearing_field():
    import re
    pat = re.compile(r"(password|token|api_key|apikey|refresh|secret)", re.I)
    for name, m in SCHEMAS.items():
        for f in m.model_fields:
            assert not pat.search(f) or f.endswith("vault_ref"), (name, f)


def test_partial_analytics_must_explain():
    d = ex.snapshot().model_dump(mode="json"); d["collection_status"] = "partial"
    with pytest.raises(ValidationError, match="missing_reason"):
        AnalyticsSnapshot.model_validate(d)


def test_naive_datetimes_rejected():
    d = ex.media_asset().model_dump(mode="json"); d["imported_at"] = "2026-12-15T09:30:00"
    with pytest.raises(ValidationError):
        MediaAssetMeta.model_validate(d)


def test_transition_longer_than_its_clip_is_rejected():
    d = tl(); c = dict(d["tracks"][0]["clips"][0])
    c.update(clip_id="clip-v-0002", timeline_start=450, duration_frames=30, decision_ids=[], effects=[], keyframes=[],
             source_in={"value": 69_228_000, "scale": 90000}, source_out={"value": 69_228_000 + 90000, "scale": 90000},
             transition_in={"type": "crossfade", "duration_frames": 60})
    d["tracks"][0]["clips"].append(c); d["duration_frames"] = 480
    with pytest.raises(ValidationError, match="longer than clip"):
        EditTimeline.model_validate(d)


def test_transition_duration_has_a_hard_cap():
    with pytest.raises(ValidationError):
        Transition(type="crossfade", duration_frames=500)


def test_pkce_encoding_must_match_pkce_support_and_tiktok_hex_is_representable():
    d = ex.developer_app().model_dump(mode="json"); d["pkce_challenge_encoding"] = "none"
    with pytest.raises(ValidationError, match="pkce_challenge_encoding"):
        DeveloperAppConfig.model_validate(d)
    d = ex.developer_app().model_dump(mode="json"); d.update(platform="tiktok", pkce_challenge_encoding="hex_sha256")
    assert DeveloperAppConfig.model_validate(d).pkce_challenge_encoding == "hex_sha256"


def test_youtube_publish_metadata_carries_explicit_disclosures():
    from creatorflow_contracts.social import PublishMetadata
    m = PublishMetadata(title="t", paid_product_placement=False)
    assert m.contains_synthetic_media is True and m.paid_product_placement is False
    with pytest.raises(ValidationError):
        PublishMetadata(title="t", ai_generated_disclosure=True)   # old field name is gone
