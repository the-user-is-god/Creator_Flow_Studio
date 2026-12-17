"""Developer-app, capability, publishing, analytics and recommendation contracts. NO contract here holds a secret."""
from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, StringConstraints, model_validator

from .common import Contract, Id, Sha256, UTC, Unit, Versioned

Platform = Literal["youtube", "instagram", "facebook", "tiktok"]
VaultRef = Annotated[str, StringConstraints(pattern=r"^cfs:[a-z0-9_.-]{3,64}/[a-z0-9_.:-]{3,128}$")]


class DeveloperAppConfig(Versioned):
    """Layer 1. Non-secret metadata about the customer's own registered developer app (BYO mode)."""
    kind: Literal["developer_app_config"] = "developer_app_config"
    config_id: Id
    platform: Platform
    integration_mode: Literal["byo"] = "byo"
    client_id: str = Field(min_length=3, max_length=256)       # public identifier, not a secret
    app_id: str | None = Field(default=None, max_length=64)    # e.g. Meta App ID
    client_secret_vault_ref: VaultRef | None = None            # secret lives ONLY in the OS vault
    redirect_uri: str = Field(max_length=500)
    redirect_kind: Literal["loopback", "custom_scheme", "https_registered"]
    pkce: Literal["required", "supported", "unsupported"]
    # TikTok derives its challenge as HEX(SHA256(verifier)); Google/Meta-style providers use BASE64URL(SHA256(verifier)).
    pkce_challenge_encoding: Literal["base64url_sha256", "hex_sha256", "none"] = "base64url_sha256"
    configured_scopes: list[str] = Field(default_factory=list)
    verification_status: Literal["unverified", "testing_mode", "in_review", "verified", "unknown"] = "unknown"
    api_products: list[str] = Field(default_factory=list)      # e.g. ["youtube_data_v3", "youtube_analytics"]
    version: int = Field(default=1, ge=1)
    updated_at: UTC

    @model_validator(mode="after")
    def _redirect(self):
        if self.redirect_kind == "loopback" and not self.redirect_uri.startswith(("http://127.0.0.1", "http://localhost", "http://[::1]")):
            raise ValueError("loopback redirect must target 127.0.0.1, localhost or [::1]")
        if self.redirect_kind == "https_registered" and not self.redirect_uri.startswith("https://"):
            raise ValueError("https_registered redirect must use https")
        if (self.pkce == "unsupported") != (self.pkce_challenge_encoding == "none"):
            raise ValueError("pkce_challenge_encoding must be 'none' iff pkce is 'unsupported'")
        return self


CapabilityStatus = Literal["ready", "needs_authorization", "scope_missing", "app_review_required", "account_ineligible",
                           "unsupported_media", "quota_exceeded", "token_expired", "reconnect_required", "unsupported", "unknown"]


class SocialAccountCapability(Versioned):
    """Layer 3. One row per (account, operation); always carries WHY an operation is unavailable."""
    kind: Literal["social_account_capability"] = "social_account_capability"
    account_id: Id
    platform: Platform
    operation: Literal["read_profile", "list_videos", "read_analytics", "publish_video"]
    status: CapabilityStatus
    reason: str = Field(max_length=500)
    required_scopes: list[str] = Field(default_factory=list)
    granted_scopes: list[str] = Field(default_factory=list)
    missing_scopes: list[str] = Field(default_factory=list)
    privacy_options: list[str] = Field(default_factory=list)
    max_duration_seconds: int | None = Field(default=None, gt=0)
    allowed_aspect_ratios: list[str] = Field(default_factory=list)
    quota_remaining: int | None = Field(default=None, ge=0)
    checked_at: UTC
    evidence: Literal["api_probe", "scope_check", "static_rule", "user_reported"]

    @model_validator(mode="after")
    def _consistent(self):
        if set(self.missing_scopes) != set(self.required_scopes) - set(self.granted_scopes):
            raise ValueError("missing_scopes must equal required_scopes minus granted_scopes")
        if self.status == "ready" and self.missing_scopes:
            raise ValueError("an operation with missing scopes cannot be ready")
        return self


class PublishMetadata(Contract):
    title: str = Field(max_length=100)
    description: str = Field(default="", max_length=5000)
    hashtags: list[str] = Field(default_factory=list, max_length=30)
    privacy: Literal["private", "unlisted", "public", "friends", "self_only"] = "private"
    thumbnail_asset_id: Id | None = None
    made_for_kids: bool | None = None
    contains_synthetic_media: bool = True        # YouTube status.containsSyntheticMedia; also drives platform AI-content labels
    paid_product_placement: bool | None = None   # YouTube no longer defaults this (Nov 2026): must be set explicitly
    branded_content: bool | None = None          # TikTok commercial-content disclosure


class PublishingRequest(Versioned):
    kind: Literal["publishing_request"] = "publishing_request"
    request_id: Id
    render_artifact_id: Id
    social_account_id: Id
    platform: Platform
    metadata: PublishMetadata
    scheduled_at: UTC | None = None
    idempotency_key: str = Field(min_length=16, max_length=128)
    metadata_sha256: Sha256
    approval_required: bool = True
    approved_by_user_id: Id | None = None
    approved_at: UTC | None = None
    automation_policy_id: Id | None = None

    @model_validator(mode="after")
    def _approval(self):
        if self.approval_required and self.approved_at is None and self.scheduled_at is not None:
            raise ValueError("a scheduled request that requires approval must already be approved")
        return self


# ----------------------------------------------------------------------------- analytics
class MetricValue(Contract):
    platform_metric_name: str                    # ORIGINAL platform name, e.g. "views", "estimatedMinutesWatched"
    value: float
    unit: str | None = None
    definition_id: Id                            # points at AnalyticsMetricDefinition (platform + definition + API version)
    normalized_name: str | None = None           # only where a meaningful cross-platform mapping exists
    availability: Literal["available", "unavailable", "restricted"] = "available"


class AnalyticsSnapshot(Versioned):
    kind: Literal["analytics_snapshot"] = "analytics_snapshot"
    snapshot_id: Id
    social_account_id: Id
    platform: Platform
    remote_post_id: str
    published_content_id: Id | None = None
    observed_at: UTC
    window: Literal["1d", "7d", "28d", "lifetime", "custom"]
    content_age_hours: float = Field(ge=0)
    metrics: list[MetricValue] = Field(min_length=1)
    api_source: str
    api_version: str | None = None
    collection_status: Literal["complete", "partial", "failed"]
    missing_reason: str | None = None

    @model_validator(mode="after")
    def _partial(self):
        if self.collection_status != "complete" and not self.missing_reason:
            raise ValueError("partial/failed collections must state missing_reason")
        return self


# ----------------------------------------------------------------------------- recommendations
class ExperimentSpec(Contract):
    hypothesis: str = Field(max_length=500)
    change: str = Field(max_length=500)
    primary_metric: str
    metric_window: Literal["1d", "7d", "28d"]
    min_posts_per_arm: int = Field(ge=2, le=100)
    comparison: Literal["same_account_alternating", "same_account_before_after"]


class RecommendationEvidence(Versioned):
    kind: Literal["recommendation_evidence"] = "recommendation_evidence"
    evidence_id: Id
    evidence_type: Literal["cohort_comparison", "baseline_deviation", "example_content", "experiment_result"]
    platform: Platform
    metric_name: str
    window: Literal["1d", "7d", "28d", "lifetime"]
    group_a: str = Field(max_length=200)
    group_b: str | None = Field(default=None, max_length=200)
    n_a: int = Field(ge=0)
    n_b: int | None = Field(default=None, ge=0)
    statistic: Literal["median", "mean", "rate"] = "median"
    value_a: float
    value_b: float | None = None
    interval_low: float | None = None
    interval_high: float | None = None
    date_range_start: UTC
    date_range_end: UTC
    content_ids: list[Id] = Field(default_factory=list, max_length=50)
    excluded_outliers: int = Field(default=0, ge=0)


class Recommendation(Versioned):
    kind: Literal["recommendation"] = "recommendation"
    recommendation_id: Id
    social_account_id: Id
    platform: Platform
    category: Literal["topic", "hook", "title", "description", "hashtags", "duration", "editing_style", "publish_time", "format"]
    statement: str = Field(max_length=600)
    reasoning: str = Field(max_length=2000)
    evidence_ids: list[Id] = Field(min_length=1)
    sample_size: int = Field(ge=0)
    comparison_group: str = Field(max_length=300)
    confidence: Literal["low", "low_medium", "medium", "high"]
    limitations: list[str] = Field(min_length=1)
    trade_offs: list[str] = Field(default_factory=list)
    evidence_type: Literal["correlational", "experimental"] = "correlational"
    suggested_experiment: ExperimentSpec | None = None
    status: Literal["proposed", "accepted", "rejected", "edited", "ignored", "testing", "evaluated"] = "proposed"
    created_at: UTC

    @model_validator(mode="after")
    def _honest(self):
        if self.sample_size < 10 and self.confidence in ("medium", "high"):
            raise ValueError("fewer than 10 comparable items cannot support medium/high confidence")
        if self.evidence_type == "correlational" and self.confidence == "high":
            raise ValueError("correlational evidence cannot be rated high confidence")
        return self
