"""Intelligent clipping contracts."""
from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from .common import Contract, Id, RationalTime, UTC, Unit, Versioned

ScoreDimension = Literal["hook_strength", "context_completeness", "payoff", "information_value", "emotional_interest",
                         "visual_activity", "audio_clarity", "transcript_clarity", "duration_suitability", "channel_history"]


class ClipScore(Contract):
    """One transparent component of a candidate's ranking."""
    dimension: ScoreDimension
    value: Unit                                  # normalised 0..1
    weight: Unit                                 # weight used for this ranking run
    method: Literal["heuristic", "model", "measured", "historical"]
    confidence: Unit = 0.5
    rationale: str = Field(default="", max_length=500)
    evidence: list[str] = Field(default_factory=list, max_length=10)


class PlatformFit(Contract):
    platform: Literal["youtube", "instagram", "tiktok", "facebook", "generic"]
    fits: bool
    reason: str = Field(default="", max_length=200)


class ClipCandidate(Versioned):
    kind: Literal["clip_candidate"] = "clip_candidate"
    candidate_id: Id
    analysis_id: Id
    source_asset_id: Id
    source_start: RationalTime
    source_end: RationalTime
    transcript_segment_range: tuple[int, int]
    starts_on_sentence_boundary: bool
    ends_on_sentence_boundary: bool
    title: str = Field(max_length=100)
    hook_text: str = Field(default="", max_length=300)
    scores: list[ClipScore] = Field(min_length=1)
    total_score: Unit
    rank: int = Field(ge=1)
    status: Literal["proposed", "selected", "rejected", "rendered"] = "proposed"
    user_adjusted_bounds: bool = False
    platform_fit: list[PlatformFit] = Field(default_factory=list)
    created_at: UTC
    notes: str = Field(default="", max_length=1000)

    @model_validator(mode="after")
    def _score_math(self):
        if self.source_end.value * self.source_start.scale <= self.source_start.value * self.source_end.scale:
            raise ValueError("source_end must be after source_start")
        dims = [s.dimension for s in self.scores]
        if len(set(dims)) != len(dims):
            raise ValueError("each score dimension may appear once")
        wsum = sum(s.weight for s in self.scores)
        if wsum <= 0:
            raise ValueError("score weights must sum to > 0")
        expected = sum(s.value * s.weight for s in self.scores) / wsum
        if abs(expected - self.total_score) > 0.005:
            raise ValueError(f"total_score must equal the weighted mean of components (expected {expected:.3f})")
        return self
