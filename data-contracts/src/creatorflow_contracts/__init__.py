"""CreatorFlow data contracts (schema family 1.x). Single source of truth for the JSON Schemas in /schemas."""
from .clipping import ClipCandidate, ClipScore, PlatformFit
from .common import SCHEMA_VERSION, Rational, RationalTime, TimeRange
from .editing import (
    EditDecision, EditProject, EditTimeline, Keyframe, MediaClip, QualityReport, ReferenceAnalysis, RenderArtifact, RenderProfile,
    StyleProfile, StyleProfileVersion, TimelineClip, TimelineTrack, Transition,
)
from .media import MediaAssetMeta, MediaProbe, SceneAnalysis, Transcript, TranscriptSegment
from .social import (
    AnalyticsSnapshot, DeveloperAppConfig, PublishingRequest, Recommendation, RecommendationEvidence, SocialAccountCapability,
)

# name -> model: exactly the set exported as JSON Schema
SCHEMAS = {
    "media_asset": MediaAssetMeta, "media_probe": MediaProbe, "transcript": Transcript, "scene_analysis": SceneAnalysis,
    "reference_analysis": ReferenceAnalysis, "style_profile": StyleProfile, "style_profile_version": StyleProfileVersion,
    "edit_project": EditProject, "edit_timeline": EditTimeline, "edit_decision": EditDecision,
    "clip_candidate": ClipCandidate, "render_profile": RenderProfile, "render_artifact": RenderArtifact,
    "quality_report": QualityReport, "analytics_snapshot": AnalyticsSnapshot, "recommendation": Recommendation,
    "recommendation_evidence": RecommendationEvidence, "developer_app_config": DeveloperAppConfig,
    "social_account_capability": SocialAccountCapability, "publishing_request": PublishingRequest,
}
__all__ = ["SCHEMAS", "SCHEMA_VERSION", "Rational", "RationalTime", "TimeRange", "TimelineClip", "TimelineTrack", "Transition",
           "Keyframe", "MediaClip", "ClipScore", "PlatformFit", "ClipCandidate", "TranscriptSegment"]
