"""Media, transcription and scene contracts."""
from __future__ import annotations

from typing import Literal

from pydantic import Field

from .common import Contract, Id, Rational, RelPath, Sha256, UTC, Unit, Versioned

MediaKind = Literal["video", "audio", "image", "subtitle", "other"]
AssetRole = Literal["source", "reference", "generated", "clip", "export", "thumbnail", "proxy", "b_roll", "music", "sfx"]


class StreamInfo(Contract):
    index: int = Field(ge=0)
    type: Literal["video", "audio", "subtitle", "data"]
    codec: str
    width: int | None = Field(default=None, gt=0)
    height: int | None = Field(default=None, gt=0)
    frame_rate: Rational | None = None
    pix_fmt: str | None = None
    rotation_deg: Literal[0, 90, 180, 270] = 0
    color_space: str | None = None
    sample_rate_hz: int | None = Field(default=None, gt=0)
    channels: int | None = Field(default=None, gt=0)
    bit_rate: int | None = Field(default=None, ge=0)
    duration_seconds: float | None = Field(default=None, ge=0)  # informational; timeline math uses frames/RationalTime


class MediaProbe(Versioned):
    kind: Literal["media_probe"] = "media_probe"
    probed_at: UTC
    probe_tool: str                       # e.g. "ffprobe 6.1.1"
    container: str
    duration_seconds: float = Field(ge=0)
    size_bytes: int = Field(ge=0)
    streams: list[StreamInfo] = Field(min_length=1)
    variable_frame_rate: bool = False
    has_audio: bool
    has_video: bool


class MediaAssetMeta(Versioned):
    kind: Literal["media_asset"] = "media_asset"
    asset_id: Id
    media_kind: MediaKind
    role: AssetRole
    file_path: RelPath
    sha256: Sha256
    size_bytes: int = Field(ge=0)
    original_filename: str = Field(max_length=500)
    imported_at: UTC
    immutable: bool = True                # source/reference assets are never modified or auto-deleted
    probe_id: Id | None = None
    parent_asset_id: Id | None = None     # derived assets (proxy, clip, thumbnail) point at their origin
    rights_declared: bool = False         # user attested they may use this media
    tags: list[str] = Field(default_factory=list, max_length=50)


class Word(Contract):
    text: str = Field(min_length=1, max_length=100)
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    confidence: Unit | None = None
    speaker_id: str | None = None


class TranscriptSegment(Contract):
    index: int = Field(ge=0)
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    text: str
    speaker_id: str | None = None
    words: list[Word] = Field(default_factory=list)
    is_sentence_end: bool = False


class Speaker(Contract):
    speaker_id: str
    label: str | None = None
    identification: Literal["diarization", "user_assigned", "unknown"] = "unknown"


class Transcript(Versioned):
    kind: Literal["transcript"] = "transcript"
    transcript_id: Id
    asset_id: Id
    language: str | None = None
    engine: str                            # e.g. "faster-whisper:base"
    engine_location: Literal["local", "external"]
    created_at: UTC
    speakers: list[Speaker] = Field(default_factory=list)
    segments: list[TranscriptSegment]


class Shot(Contract):
    index: int = Field(ge=0)
    start_frame: int = Field(ge=0)
    end_frame: int = Field(gt=0)
    boundary_type: Literal["cut", "fade", "dissolve", "wipe", "unknown"] = "unknown"
    boundary_confidence: Unit = 0.0
    mean_luma: Unit | None = None
    motion_score: Unit | None = None
    face_count: int | None = Field(default=None, ge=0)


class Scene(Contract):
    index: int = Field(ge=0)
    start_frame: int = Field(ge=0)
    end_frame: int = Field(gt=0)
    shot_indices: list[int] = Field(default_factory=list)
    label: str | None = None
    label_confidence: Unit = 0.0


class SceneAnalysis(Versioned):
    kind: Literal["scene_analysis"] = "scene_analysis"
    asset_id: Id
    frame_rate: Rational
    detector: str
    shots: list[Shot]
    scenes: list[Scene] = Field(default_factory=list)
