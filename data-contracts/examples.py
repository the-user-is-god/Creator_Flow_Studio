"""Canonical example payload for every contract. Used by docs, by tests and to emit /data-contracts/examples/*.json."""
from __future__ import annotations

from datetime import UTC, datetime

from creatorflow_contracts.clipping import ClipCandidate, ClipScore, PlatformFit
from creatorflow_contracts.common import Estimate, LabelEstimate, NumEstimate, BoolEstimate, Rational, RationalTime
from creatorflow_contracts.editing import (
    AssetRef, AudioParams, Canvas, CaptionClip, CaptionWord, ColorEffect, DuckingRule, EditDecision, EditProject, EditTimeline,
    GraphicClip, Keyframe, MediaClip, Provenance, QCCheck, QualityReport, ReferenceAnalysis, RenderArtifact, RenderProfile,
    RendererInfo, StyleProfile, StyleProfileRef, StyleProfileVersion, TimelineTrack, Transform, Transition,
)
from creatorflow_contracts.media import MediaAssetMeta, MediaProbe, Scene, SceneAnalysis, Shot, StreamInfo, Transcript, TranscriptSegment, Word
from creatorflow_contracts.social import (
    AnalyticsSnapshot, DeveloperAppConfig, ExperimentSpec, MetricValue, PublishMetadata, PublishingRequest, Recommendation,
    RecommendationEvidence, SocialAccountCapability,
)

NOW = datetime(2026, 12, 15, 9, 30, tzinfo=UTC)
H = "a" * 64
FPS = Rational(num=30, den=1)


def rt(seconds_x90000: int) -> RationalTime:
    return RationalTime(value=seconds_x90000, scale=90000)


def media_probe() -> MediaProbe:
    return MediaProbe(probed_at=NOW, probe_tool="ffprobe 6.1.1", container="mov,mp4,m4a,3gp,3g2,mj2", duration_seconds=3600.0,
                      size_bytes=2_400_000_000, has_audio=True, has_video=True, streams=[
                          StreamInfo(index=0, type="video", codec="h264", width=1920, height=1080, frame_rate=FPS, pix_fmt="yuv420p"),
                          StreamInfo(index=1, type="audio", codec="aac", sample_rate_hz=48000, channels=2)])


def media_asset() -> MediaAssetMeta:
    return MediaAssetMeta(asset_id="asset-src-0001", media_kind="video", role="source", file_path="media/sources/episode-12.mp4",
                          sha256=H, size_bytes=2_400_000_000, original_filename="episode 12.mp4", imported_at=NOW,
                          probe_id="probe-0001", rights_declared=True)


def transcript() -> Transcript:
    w = [Word(text="Most", start_ms=754200, end_ms=754500, confidence=0.98), Word(text="people", start_ms=754500, end_ms=754900),
         Word(text="get", start_ms=754900, end_ms=755100), Word(text="this", start_ms=755100, end_ms=755400),
         Word(text="wrong.", start_ms=755400, end_ms=755900)]
    return Transcript(transcript_id="tr-0001", asset_id="asset-src-0001", language="en", engine="faster-whisper:base",
                      engine_location="local", created_at=NOW,
                      segments=[TranscriptSegment(index=14, start_ms=754200, end_ms=755900, text="Most people get this wrong.",
                                                  words=w, is_sentence_end=True)])


def scene_analysis() -> SceneAnalysis:
    return SceneAnalysis(asset_id="asset-src-0001", frame_rate=FPS, detector="content-detector",
                         shots=[Shot(index=0, start_frame=0, end_frame=240, boundary_type="cut", boundary_confidence=0.9, face_count=1)],
                         scenes=[Scene(index=0, start_frame=0, end_frame=240, shot_indices=[0])])


def _est(v, unit=None, status="estimated", conf=0.6):
    return NumEstimate(value=v, unit=unit, status=status, confidence=conf, observations=[])


def reference_analysis() -> ReferenceAnalysis:
    unk = NumEstimate(status="unknown")
    return ReferenceAnalysis(
        analysis_id="refan-0001", asset_id="asset-ref-0001", analyzed_at=NOW, tools=["ffprobe 6.1.1", "pyscenedetect 0.6"],
        duration_seconds=42.0, aspect_ratio=LabelEstimate(value="9:16", status="measured", confidence=1.0),
        average_shot_seconds=_est(2.1, "s", "measured", 0.9), cuts_per_minute=_est(28.0, "1/min", "measured", 0.85),
        hook_duration_seconds=_est(2.5, "s"), zoom_events_per_minute=_est(6.0, "1/min", conf=0.5), zoom_intensity=_est(0.12, conf=0.4),
        face_vertical_position=_est(0.38, conf=0.7), caption_present=BoolEstimate(value=True, status="measured", confidence=0.95),
        caption_position=LabelEstimate(value="lower_safe", status="estimated", confidence=0.7), caption_words_per_minute=_est(150, "wpm"),
        keyword_highlighting=BoolEstimate(value=True, status="estimated", confidence=0.6), text_overlay_ratio=_est(0.1, conf=0.4),
        b_roll_ratio=_est(0.2, conf=0.4), music_present=BoolEstimate(value=True, status="estimated", confidence=0.8),
        music_to_speech_db=_est(-18, "dB", conf=0.5), ducking_detected=BoolEstimate(value=True, status="estimated", confidence=0.5),
        integrated_loudness_lufs=_est(-14.2, "LUFS", "measured", 0.95), mean_luma=_est(0.46, status="measured", conf=0.9),
        contrast=_est(0.31, status="measured", conf=0.9), dominant_colors=["#1B1B1F", "#F4C20D"], outro_seconds=unk)


def style_profile() -> StyleProfile:
    return StyleProfile(profile_id="style-fast-edu", name="Fast educational shorts", description="Tight cuts, bold captions.",
                        source_reference_ids=["refan-0001"],
                        field_provenance={"/pacing/shot_seconds_max": Provenance(source="reference_analysis", confidence=0.9, analysis_id="refan-0001"),
                                          "/captions/highlight_color": Provenance(source="user")})


def style_profile_version() -> StyleProfileVersion:
    return StyleProfileVersion(profile_id="style-fast-edu", version=2, parent_version=1, created_at=NOW, created_by="user",
                               change_summary="Increased caption size; softened zoom.", user_approved=True, profile=style_profile())


def timeline() -> EditTimeline:
    n = 450  # 15.0 s at 30 fps
    assets = [AssetRef(asset_id="asset-src-0001", media_kind="video", sha256=H, duration=rt(3600 * 90000), width=1920, height=1080, has_audio=True),
              AssetRef(asset_id="asset-music-0001", media_kind="audio", sha256="b" * 64, duration=rt(120 * 90000))]
    video = MediaClip(clip_id="clip-v-0001", asset_id="asset-src-0001", source_in=rt(67_878_000), source_out=rt(69_228_000),
                      timeline_start=0, duration_frames=n,
                      transform=Transform(fit="fill", crop={"x": 656, "y": 0, "w": 608, "h": 1080}, scale=1.0),
                      effects=[ColorEffect(contrast=1.08, saturation=1.05)],
                      keyframes=[Keyframe(property="scale", frame=0, value=1.0, easing="ease_in_out"),
                                 Keyframe(property="scale", frame=30, value=1.12, easing="ease_in_out")],
                      decision_ids=["dec-0001"])
    speech = MediaClip(clip_id="clip-a-0001", asset_id="asset-src-0001", source_in=rt(67_878_000), source_out=rt(69_228_000),
                       timeline_start=0, duration_frames=n, audio=AudioParams(role="speech", normalize_lufs=-16.0, fade_out_frames=6))
    music = MediaClip(clip_id="clip-a-0002", asset_id="asset-music-0001", source_in=rt(0), source_out=rt(1_350_000), timeline_start=0,
                      duration_frames=n, audio=AudioParams(role="music", gain_db=-18.0, ducking=DuckingRule(), fade_in_frames=15, fade_out_frames=30))
    words = [CaptionWord(text="Most", start_frame=0, end_frame=9), CaptionWord(text="people", start_frame=9, end_frame=21, emphasized=True),
             CaptionWord(text="get", start_frame=21, end_frame=27), CaptionWord(text="this", start_frame=27, end_frame=34),
             CaptionWord(text="wrong.", start_frame=34, end_frame=51, emphasized=True)]
    cap = CaptionClip(clip_id="clip-c-0001", timeline_start=0, duration_frames=60, words=words, decision_ids=["dec-0002"])
    lt = GraphicClip(clip_id="clip-g-0001", graphic="lower_third", text="Dr. Example, nutrition scientist", timeline_start=60, duration_frames=90)
    return EditTimeline(timeline_id="tl-0001", frame_rate=FPS, canvas=Canvas(width=1080, height=1920), duration_frames=n, assets=assets,
                        tracks=[TimelineTrack(track_id="trk-v0", type="video", index=0, clips=[video]),
                                TimelineTrack(track_id="trk-a0", type="audio", index=0, clips=[speech]),
                                TimelineTrack(track_id="trk-a1", type="audio", index=1, clips=[music]),
                                TimelineTrack(track_id="trk-c0", type="caption", index=0, clips=[cap]),
                                TimelineTrack(track_id="trk-o0", type="overlay", index=0, clips=[lt])])


def decisions() -> list[EditDecision]:
    return [EditDecision(decision_id="dec-0001", type="reframe", source="rule", clip_ids=["clip-v-0001"],
                         rationale="Face centred at x=0.5 of source; 9:16 crop around tracked face.", confidence=0.8,
                         evidence=["shot:0", "style:/framing/face_tracking"]),
            EditDecision(decision_id="dec-0002", type="caption", source="style_profile", clip_ids=["clip-c-0001"],
                         rationale="Profile enables keyword highlighting; 'people' and 'wrong' flagged as emphasis.", confidence=0.7,
                         evidence=["transcript_segment:14", "style:/captions/highlight"])]


def edit_project() -> EditProject:
    return EditProject(project_id="proj-0001", name="Episode 12 – clip 3", workflow="intelligent_clipping", version=1, status="planned",
                       owner_user_id="user-0000001", created_at=NOW, source_asset_ids=["asset-src-0001"],
                       style_profile=StyleProfileRef(profile_id="style-fast-edu", version=2), render_profile_id="rp-shorts-1080",
                       clip_candidate_id="cand-0001", timeline=timeline(), decisions=decisions(), planned_by_job_id="job-0000001")


def render_profile() -> RenderProfile:
    return RenderProfile(render_profile_id="rp-shorts-1080", name="Shorts 1080x1920 30fps", width=1080, height=1920, frame_rate=FPS,
                         max_size_mb=256, target_platform="youtube")


def render_artifact() -> RenderArtifact:
    return RenderArtifact(artifact_id="art-0001", project_id="proj-0001", project_version=1, render_profile_id="rp-shorts-1080", job_id="job-0000001",
                          file_path="jobs/job-0000001/attempt-1/output/clip-3.mp4", sha256="c" * 64, size_bytes=18_000_000,
                          duration_frames=450, frame_rate=FPS, width=1080, height=1920, created_at=NOW, timeline_sha256="d" * 64,
                          renderer=RendererInfo(name="ffmpeg", version="6.1.1"), source_asset_ids=["asset-src-0001"],
                          style_profile=StyleProfileRef(profile_id="style-fast-edu", version=2), clip_candidate_id="cand-0001",
                          quality_report_id="qr-0001")


def quality_report() -> QualityReport:
    checks = [QCCheck(check_id="file_exists", status="pass"), QCCheck(check_id="readable", status="pass"),
              QCCheck(check_id="duration", status="pass", measured=15.0, expected=15.0, tolerance=0.1),
              QCCheck(check_id="resolution", status="pass", measured="1080x1920", expected="1080x1920"),
              QCCheck(check_id="audio_present", status="pass"),
              QCCheck(check_id="not_black", status="pass", measured=0.46),
              QCCheck(check_id="caption_bounds", status="warn", message="Caption box within 2% of safe-area edge on 1 frame.")]
    return QualityReport(report_id="qr-0001", artifact_id="art-0001", created_at=NOW, tools=["ffprobe 6.1.1", "ffmpeg 6.1.1"], checks=checks, passed=True)


def clip_candidate() -> ClipCandidate:
    s = [ClipScore(dimension="hook_strength", value=0.82, weight=0.25, method="model", confidence=0.6, rationale="Opens with a contrarian claim."),
         ClipScore(dimension="context_completeness", value=0.7, weight=0.25, method="model", confidence=0.5),
         ClipScore(dimension="payoff", value=0.6, weight=0.2, method="model", confidence=0.5),
         ClipScore(dimension="transcript_clarity", value=0.9, weight=0.1, method="measured"),
         ClipScore(dimension="duration_suitability", value=1.0, weight=0.1, method="measured"),
         ClipScore(dimension="channel_history", value=0.5, weight=0.1, method="historical", confidence=0.2,
                   rationale="Only 6 comparable past clips; weak signal.")]
    wsum = sum(x.weight for x in s)
    total = round(sum(x.value * x.weight for x in s) / wsum, 4)
    return ClipCandidate(candidate_id="cand-0001", analysis_id="clipan-0001", source_asset_id="asset-src-0001", source_start=rt(67_878_000),
                         source_end=rt(69_228_000), transcript_segment_range=(14, 19), starts_on_sentence_boundary=True,
                         ends_on_sentence_boundary=True, title="Most people get this wrong", scores=s, total_score=total, rank=1,
                         platform_fit=[PlatformFit(platform="youtube", fits=True), PlatformFit(platform="tiktok", fits=True)], created_at=NOW)


def developer_app() -> DeveloperAppConfig:
    return DeveloperAppConfig(config_id="devapp-google-1", platform="youtube", client_id="1234-example.apps.googleusercontent.com",
                              client_secret_vault_ref="cfs:youtube/devapp-google-1.client_secret", redirect_uri="http://127.0.0.1:8788/oauth/google/callback",
                              redirect_kind="loopback", pkce="required", configured_scopes=["https://www.googleapis.com/auth/youtube.upload"],
                              verification_status="testing_mode", api_products=["youtube_data_v3"], updated_at=NOW)


def capability() -> SocialAccountCapability:
    return SocialAccountCapability(account_id="acct-0000001", platform="tiktok", operation="publish_video", status="app_review_required",
                                   reason="Content Posting API access has not been approved for this app; posts would be restricted to private.",
                                   required_scopes=["video.publish"], granted_scopes=[], missing_scopes=["video.publish"],
                                   privacy_options=["self_only"], checked_at=NOW, evidence="static_rule")


def publishing_request() -> PublishingRequest:
    return PublishingRequest(request_id="pubreq-0001", render_artifact_id="art-0001", social_account_id="acct-0000001", platform="youtube",
                             metadata=PublishMetadata(title="Most people get this wrong", description="…", hashtags=["#shorts"], privacy="private", paid_product_placement=False),
                             idempotency_key="pub:art-0001:acct-0000001:v1:0123456789", metadata_sha256="e" * 64, approval_required=True)


def snapshot() -> AnalyticsSnapshot:
    return AnalyticsSnapshot(snapshot_id="snap-0001", social_account_id="acct-0000001", platform="youtube", remote_post_id="dQw4w9WgXcQ",
                             published_content_id="content-0001", observed_at=NOW, window="7d", content_age_hours=168.2,
                             metrics=[MetricValue(platform_metric_name="views", value=1520, definition_id="metric-yt-views-v2", normalized_name="views"),
                                      MetricValue(platform_metric_name="averageViewPercentage", value=61.2, unit="percent", definition_id="metric-yt-avp-v2")],
                             api_source="youtube_analytics_v2.reports.query", api_version="v2", collection_status="complete")


def evidence() -> RecommendationEvidence:
    return RecommendationEvidence(evidence_id="ev-0001", evidence_type="cohort_comparison", platform="youtube", metric_name="views", window="7d",
                                  group_a="question-led openings", group_b="statement-led openings", n_a=9, n_b=9, value_a=2100, value_b=1450,
                                  interval_low=-120, interval_high=1300, date_range_start=datetime(2026, 9, 16, tzinfo=UTC), date_range_end=NOW,
                                  content_ids=["content-0001"], excluded_outliers=1)


def recommendation() -> Recommendation:
    return Recommendation(recommendation_id="rec-0001", social_account_id="acct-0000001", platform="youtube", category="hook",
                          statement="Among 18 comparable Shorts in the last 90 days, question-led openings had a higher median 7-day view count than statement-led openings.",
                          reasoning="Median 7-day views 2,100 vs 1,450; interval includes zero effect, so the difference is suggestive only.",
                          evidence_ids=["ev-0001"], sample_size=18, comparison_group="Shorts, 20–45 s, same account, last 90 days",
                          confidence="low_medium", limitations=["Small sample (9 vs 9).", "Topics were not balanced between groups.", "Correlation only."],
                          trade_offs=["Question hooks may lower average view percentage."],
                          suggested_experiment=ExperimentSpec(hypothesis="Question-led openings raise 7-day views.", change="Open the next comparable Shorts with a question.",
                                                              primary_metric="views", metric_window="7d", min_posts_per_arm=3, comparison="same_account_alternating"),
                          created_at=NOW)


ALL = {"media_asset": media_asset, "media_probe": media_probe, "transcript": transcript, "scene_analysis": scene_analysis,
       "reference_analysis": reference_analysis, "style_profile": style_profile, "style_profile_version": style_profile_version,
       "edit_project": edit_project, "edit_timeline": timeline, "edit_decision": lambda: decisions()[0], "clip_candidate": clip_candidate,
       "render_profile": render_profile, "render_artifact": render_artifact, "quality_report": quality_report,
       "analytics_snapshot": snapshot, "recommendation": recommendation, "recommendation_evidence": evidence,
       "developer_app_config": developer_app, "social_account_capability": capability, "publishing_request": publishing_request}
