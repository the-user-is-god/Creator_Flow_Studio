"""Core Editing Engine contracts: reference analysis, style profiles, timeline/EDL, decisions, render and QC.

The timeline is the single source of truth. AI components may PROPOSE an ``EditTimeline`` and ``EditDecision`` list;
deterministic validation (this module + service-level asset checks) accepts or rejects it BEFORE any rendering.
There is intentionally NO free-form FFmpeg filter, shell command or arbitrary-dict escape hatch anywhere below:
every effect, transition and layout is a member of a closed, typed set that the renderer implements.
"""
from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, field_validator, model_validator

from .common import (
    BoolEstimate, Contract, Id, LabelEstimate, NumEstimate, Rational, RationalTime, RelPath, Sha256, UTC, Unit, Versioned,
)

Hex = Annotated[str, Field(pattern=r"^#[0-9A-Fa-f]{6}$")]

# ----------------------------------------------------------------------------- reference analysis
class ReferenceAnalysis(Versioned):
    """What could be OBSERVED in a flattened reference video. Each property is measured, estimated or unknown."""
    kind: Literal["reference_analysis"] = "reference_analysis"
    analysis_id: Id
    asset_id: Id
    analyzed_at: UTC
    tools: list[str]                                   # e.g. ["ffprobe 6.1.1", "pyscenedetect 0.6", "faster-whisper:base"]
    external_services_used: list[str] = Field(default_factory=list)
    duration_seconds: float = Field(gt=0)
    aspect_ratio: LabelEstimate
    average_shot_seconds: NumEstimate
    cuts_per_minute: NumEstimate
    hook_duration_seconds: NumEstimate
    zoom_events_per_minute: NumEstimate
    zoom_intensity: NumEstimate                        # 0..1 relative scale change
    face_vertical_position: NumEstimate                # 0 top .. 1 bottom (median)
    caption_present: BoolEstimate
    caption_position: LabelEstimate
    caption_words_per_minute: NumEstimate
    keyword_highlighting: BoolEstimate
    text_overlay_ratio: NumEstimate                    # fraction of runtime with non-caption text
    b_roll_ratio: NumEstimate
    music_present: BoolEstimate
    music_to_speech_db: NumEstimate
    ducking_detected: BoolEstimate
    integrated_loudness_lufs: NumEstimate
    mean_luma: NumEstimate
    contrast: NumEstimate
    dominant_colors: list[Hex] = Field(default_factory=list, max_length=8)
    outro_seconds: NumEstimate
    scene_analysis_ref: Id | None = None
    not_observable: list[str] = Field(default_factory=lambda: [
        "original editing layers", "exact transition parameters", "source footage identity", "licensed music identity"])


# ----------------------------------------------------------------------------- style profile
class Provenance(Contract):
    source: Literal["reference_analysis", "user", "default", "ai_suggestion"]
    confidence: Unit = 1.0
    analysis_id: Id | None = None


class CanvasPrefs(Contract):
    aspect_ratio: Literal["9:16", "1:1", "4:5", "16:9"] = "9:16"
    width: int = Field(default=1080, ge=240, le=7680)
    height: int = Field(default=1920, ge=240, le=7680)
    frame_rate: Rational = Rational(num=30, den=1)


class PacingRules(Contract):
    shot_seconds_min: float = Field(default=1.0, gt=0)
    shot_seconds_max: float = Field(default=3.5, gt=0)
    hook_window_seconds: float = Field(default=2.0, ge=0, le=15)
    max_silence_seconds: float = Field(default=0.6, ge=0, le=5)
    remove_filler_words: bool = False

    @model_validator(mode="after")
    def _ordered(self):
        if self.shot_seconds_min > self.shot_seconds_max:
            raise ValueError("shot_seconds_min must be <= shot_seconds_max")
        return self


class FramingRules(Contract):
    auto_reframe: bool = True
    layout: Literal["full", "split", "blur", "letterbox"] = "full"
    subject_position_y: Unit = 0.4
    face_tracking: bool = True
    speaker_aware: bool = False
    min_hold_seconds: float = Field(default=1.5, ge=0)


class CaptionStyle(Contract):
    enabled: bool = True
    font_family: str = Field(default="Inter", max_length=80)     # must resolve to an installed/bundled font
    font_size_pct: float = Field(default=5.0, gt=0, le=20)       # % of canvas height
    weight: Literal["regular", "bold", "black"] = "bold"
    color: Hex = "#FFFFFF"
    stroke_color: Hex = "#000000"
    stroke_px: int = Field(default=4, ge=0, le=20)
    position: Literal["top_safe", "center", "lower_safe", "lower_third"] = "lower_safe"
    max_words_per_line: int = Field(default=4, ge=1, le=12)
    max_lines: int = Field(default=2, ge=1, le=4)
    highlight: Literal["none", "current_word", "keywords"] = "current_word"
    highlight_color: Hex = "#FFD400"
    animation: Literal["none", "pop", "fade", "typewriter"] = "pop"


class TransitionRules(Contract):
    preferred: list[Literal["cut", "crossfade", "fade_black", "slide_left", "slide_right", "zoom"]] = ["cut"]
    frequency: Literal["none", "low", "medium", "high"] = "low"
    duration_frames: int = Field(default=6, ge=1, le=60)


class AudioRules(Contract):
    speech_priority: bool = True
    loudness_target_lufs: float = Field(default=-16.0, ge=-30, le=-8)
    music_level_db_below_speech: float = Field(default=18.0, ge=0, le=40)
    ducking_depth_db: float = Field(default=12.0, ge=0, le=40)
    ducking_attack_ms: int = Field(default=80, ge=1, le=2000)
    ducking_release_ms: int = Field(default=400, ge=1, le=5000)
    sfx_on_transitions: bool = False


class GraphicsRules(Contract):
    lower_thirds: bool = False
    callouts: bool = False
    progress_bar: bool = False
    watermark_asset_id: Id | None = None


class ColorRules(Contract):
    treatment: Literal["none", "neutral_contrast", "warm", "cool", "high_contrast", "monochrome", "lut"] = "none"
    lut_asset_id: Id | None = None
    intensity: Unit = 1.0

    @model_validator(mode="after")
    def _lut(self):
        if (self.treatment == "lut") != (self.lut_asset_id is not None):
            raise ValueError("lut_asset_id is required iff treatment == 'lut'")
        return self


class MotionRules(Contract):
    punch_in_zoom: bool = False
    zoom_max_scale: float = Field(default=1.15, ge=1.0, le=2.0)
    zoom_events_per_minute: float = Field(default=0.0, ge=0, le=30)


class IntroOutroRules(Contract):
    intro_seconds_max: float = Field(default=1.0, ge=0, le=10)
    outro_seconds: float = Field(default=0.0, ge=0, le=15)
    outro_text: str | None = Field(default=None, max_length=120)


class StyleConstraints(Contract):
    avoid: list[Literal["watermarks", "clipped_captions", "jump_cut_in_sentence", "flashing_effects", "loud_music"]] = []
    max_effects_per_clip: int = Field(default=3, ge=0, le=10)


class StyleProfile(Versioned):
    kind: Literal["style_profile"] = "style_profile"
    profile_id: Id
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=1000)
    source_reference_ids: list[Id] = Field(default_factory=list)       # reference assets / analyses it was derived from
    channel_account_ids: list[Id] = Field(default_factory=list)        # social accounts this profile is the default for
    canvas: CanvasPrefs = CanvasPrefs()
    pacing: PacingRules = PacingRules()
    framing: FramingRules = FramingRules()
    captions: CaptionStyle = CaptionStyle()
    transitions: TransitionRules = TransitionRules()
    audio: AudioRules = AudioRules()
    graphics: GraphicsRules = GraphicsRules()
    color: ColorRules = ColorRules()
    motion: MotionRules = MotionRules()
    intro_outro: IntroOutroRules = IntroOutroRules()
    constraints: StyleConstraints = StyleConstraints()
    # JSON-pointer-keyed provenance, e.g. {"/pacing/shot_seconds_max": {...}}. A keyed map by design (open key set).
    field_provenance: dict[str, Provenance] = Field(default_factory=dict)


class StyleProfileVersion(Versioned):
    kind: Literal["style_profile_version"] = "style_profile_version"
    profile_id: Id
    version: int = Field(ge=1)
    parent_version: int | None = Field(default=None, ge=1)
    created_at: UTC
    created_by: Literal["analysis", "user", "rollback", "import"]
    change_summary: str = Field(max_length=500)
    user_approved: bool = False
    rolled_back_to: int | None = Field(default=None, ge=1)
    profile: StyleProfile

    @model_validator(mode="after")
    def _chain(self):
        if self.version == 1 and self.parent_version is not None:
            raise ValueError("version 1 has no parent")
        if self.version > 1 and self.parent_version is None:
            raise ValueError("versions after 1 must name their parent")
        if self.created_by == "rollback" and self.rolled_back_to is None:
            raise ValueError("rollback versions must set rolled_back_to")
        return self


class StyleProfileRef(Contract):
    profile_id: Id
    version: int = Field(ge=1)


# ----------------------------------------------------------------------------- timeline / EDL
FrameInt = Annotated[int, Field(ge=0)]


class AssetRef(Contract):
    """Self-describing reference so a timeline is reproducible and checkable without the database."""
    asset_id: Id
    media_kind: Literal["video", "audio", "image"]
    sha256: Sha256
    duration: RationalTime | None = None       # None for images / unknown
    width: int | None = Field(default=None, gt=0)
    height: int | None = Field(default=None, gt=0)
    has_audio: bool = False


class Canvas(Contract):
    width: int = Field(ge=16, le=7680)
    height: int = Field(ge=16, le=7680)
    background: Hex = "#000000"

    @field_validator("width", "height")
    @classmethod
    def _even(cls, v):
        if v % 2:
            raise ValueError("canvas dimensions must be even (yuv420p)")
        return v


class CropRect(Contract):
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    w: int = Field(gt=0)
    h: int = Field(gt=0)


class Transform(Contract):
    fit: Literal["fit", "fill", "stretch", "none"] = "fill"
    crop: CropRect | None = None               # in SOURCE pixels, applied before fit
    scale: float = Field(default=1.0, ge=0.1, le=8.0)
    position_x: float = Field(default=0.0, ge=-1.0, le=1.0)   # normalised offset of canvas centre
    position_y: float = Field(default=0.0, ge=-1.0, le=1.0)
    rotation_deg: float = Field(default=0.0, ge=-180, le=180)
    opacity: Unit = 1.0


KeyframeProperty = Literal["scale", "position_x", "position_y", "rotation_deg", "opacity", "gain_db"]


class Keyframe(Contract):
    property: KeyframeProperty
    frame: FrameInt                             # relative to clip start
    value: float
    easing: Literal["linear", "ease_in", "ease_out", "ease_in_out", "hold"] = "linear"


class Transition(Contract):
    type: Literal["cut", "crossfade", "fade_black", "fade_white", "slide_left", "slide_right", "wipe_left", "wipe_right", "zoom"]
    duration_frames: int = Field(default=1, ge=1, le=120)


class BlurEffect(Contract):
    type: Literal["blur"] = "blur"
    radius: float = Field(ge=0, le=50)


class ColorEffect(Contract):
    type: Literal["color"] = "color"
    brightness: float = Field(default=0.0, ge=-1, le=1)
    contrast: float = Field(default=1.0, ge=0, le=3)
    saturation: float = Field(default=1.0, ge=0, le=3)
    gamma: float = Field(default=1.0, ge=0.1, le=4)


class VignetteEffect(Contract):
    type: Literal["vignette"] = "vignette"
    strength: Unit


class SharpenEffect(Contract):
    type: Literal["sharpen"] = "sharpen"
    amount: float = Field(ge=0, le=2)


class LutEffect(Contract):
    type: Literal["lut"] = "lut"
    lut_asset_id: Id
    intensity: Unit = 1.0


Effect = Annotated[BlurEffect | ColorEffect | VignetteEffect | SharpenEffect | LutEffect, Field(discriminator="type")]


class DuckingRule(Contract):
    under_roles: list[Literal["speech"]] = ["speech"]
    depth_db: float = Field(default=12.0, ge=0, le=40)
    attack_ms: int = Field(default=80, ge=1, le=2000)
    release_ms: int = Field(default=400, ge=1, le=5000)


class AudioParams(Contract):
    role: Literal["speech", "music", "sfx", "other"] = "speech"
    gain_db: float = Field(default=0.0, ge=-60, le=24)
    fade_in_frames: int = Field(default=0, ge=0)
    fade_out_frames: int = Field(default=0, ge=0)
    normalize_lufs: float | None = Field(default=None, ge=-30, le=-8)
    ducking: DuckingRule | None = None
    mute: bool = False


class MediaClip(Contract):
    clip_type: Literal["media"] = "media"
    clip_id: Id
    asset_id: Id
    source_in: RationalTime
    source_out: RationalTime
    timeline_start: FrameInt
    duration_frames: int = Field(gt=0)
    speed: Rational = Rational(num=1, den=1)            # 1/1 = normal; limited to 1/4 .. 4
    transform: Transform = Transform()
    audio: AudioParams | None = None
    effects: list[Effect] = Field(default_factory=list, max_length=10)
    keyframes: list[Keyframe] = Field(default_factory=list, max_length=200)
    transition_in: Transition | None = None
    decision_ids: list[Id] = Field(default_factory=list)

    @property
    def timeline_end(self) -> int:
        return self.timeline_start + self.duration_frames

    @field_validator("speed")
    @classmethod
    def _speed(cls, v: Rational):
        if not (0.25 <= v.as_float <= 4.0):
            raise ValueError("speed must be between 0.25x and 4x")
        return v


class CaptionWord(Contract):
    text: str = Field(min_length=1, max_length=100)
    start_frame: FrameInt                               # relative to caption clip start
    end_frame: int = Field(gt=0)
    emphasized: bool = False


class CaptionClip(Contract):
    clip_type: Literal["caption"] = "caption"
    clip_id: Id
    timeline_start: FrameInt
    duration_frames: int = Field(gt=0)
    words: list[CaptionWord] = Field(min_length=1)
    style_override: CaptionStyle | None = None          # None => the project's style profile captions
    decision_ids: list[Id] = Field(default_factory=list)

    @property
    def timeline_end(self) -> int:
        return self.timeline_start + self.duration_frames

    @model_validator(mode="after")
    def _words_inside(self):
        prev = 0
        for w in self.words:
            if w.end_frame <= w.start_frame or w.end_frame > self.duration_frames or w.start_frame < prev:
                raise ValueError("caption words must be ordered, non-overlapping and inside the clip")
            prev = w.start_frame
        return self


class GraphicClip(Contract):
    clip_type: Literal["graphic"] = "graphic"
    clip_id: Id
    graphic: Literal["lower_third", "callout", "title", "image_overlay"]
    text: str | None = Field(default=None, max_length=200)
    asset_id: Id | None = None
    timeline_start: FrameInt
    duration_frames: int = Field(gt=0)
    transform: Transform = Transform()
    animation: Literal["none", "fade", "slide_up", "pop"] = "fade"
    decision_ids: list[Id] = Field(default_factory=list)

    @property
    def timeline_end(self) -> int:
        return self.timeline_start + self.duration_frames

    @model_validator(mode="after")
    def _content(self):
        if self.graphic == "image_overlay" and not self.asset_id:
            raise ValueError("image_overlay requires asset_id")
        if self.graphic != "image_overlay" and not self.text:
            raise ValueError("text graphics require text")
        return self


TimelineClip = Annotated[MediaClip | CaptionClip | GraphicClip, Field(discriminator="clip_type")]
_ALLOWED = {"video": {"media", "graphic"}, "audio": {"media"}, "caption": {"caption"}, "overlay": {"graphic", "media"}}


class TimelineTrack(Contract):
    track_id: Id
    type: Literal["video", "audio", "caption", "overlay"]
    index: int = Field(ge=0)                            # stacking order within its type (0 = bottom)
    name: str = Field(default="", max_length=80)
    muted: bool = False
    clips: list[TimelineClip] = Field(default_factory=list)

    @model_validator(mode="after")
    def _kinds_and_overlap(self):
        for c in self.clips:
            if c.clip_type not in _ALLOWED[self.type]:
                raise ValueError(f"{c.clip_type} clip not allowed on a {self.type} track")
        ordered = sorted(self.clips, key=lambda c: c.timeline_start)
        for prev, nxt in zip(ordered, ordered[1:], strict=False):
            overlap = prev.timeline_end - nxt.timeline_start
            if overlap <= 0:
                continue
            tin = getattr(nxt, "transition_in", None)
            if self.type not in ("video", "audio") or tin is None or tin.type == "cut" or overlap > tin.duration_frames:
                raise ValueError(f"clips {prev.clip_id} and {nxt.clip_id} overlap without a covering transition")
        return self


class EditTimeline(Versioned):
    kind: Literal["edit_timeline"] = "edit_timeline"
    timeline_id: Id
    frame_rate: Rational
    canvas: Canvas
    duration_frames: int = Field(gt=0)
    assets: list[AssetRef] = Field(default_factory=list)
    tracks: list[TimelineTrack] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate(self):
        assets = {a.asset_id: a for a in self.assets}
        if len(assets) != len(self.assets):
            raise ValueError("duplicate asset_id in assets")
        ids: set[str] = set()
        end = 0
        fps = self.frame_rate.as_float
        if len({(t.type, t.index) for t in self.tracks}) != len(self.tracks) or len({t.track_id for t in self.tracks}) != len(self.tracks):
            raise ValueError("duplicate track id or (type, index)")
        for t in self.tracks:
            for c in t.clips:
                if c.clip_id in ids:
                    raise ValueError(f"duplicate clip_id {c.clip_id}")
                ids.add(c.clip_id)
                end = max(end, c.timeline_end)
                if isinstance(c, MediaClip):
                    a = assets.get(c.asset_id)
                    if a is None:
                        raise ValueError(f"clip {c.clip_id} references asset {c.asset_id} missing from assets")
                    want = {"video": ("video", "image"), "overlay": ("video", "image"), "audio": ("audio", "video")}[t.type]
                    if a.media_kind not in want:
                        raise ValueError(f"{a.media_kind} asset cannot be used on a {t.type} track")
                    if t.type == "audio" and not (a.media_kind == "audio" or a.has_audio):
                        raise ValueError(f"asset {a.asset_id} has no audio stream")
                    s_in, s_out = c.source_in.value / c.source_in.scale, c.source_out.value / c.source_out.scale
                    if s_out <= s_in:
                        raise ValueError(f"clip {c.clip_id}: source_out must be after source_in")
                    if a.duration and s_out > a.duration.value / a.duration.scale + 1e-6:
                        raise ValueError(f"clip {c.clip_id}: source range exceeds asset duration")
                    if a.media_kind != "image":
                        expect = c.duration_frames / fps * c.speed.as_float
                        if abs((s_out - s_in) - expect) > 1.0 / fps + 1e-6:
                            raise ValueError(f"clip {c.clip_id}: source span does not match duration x speed (tolerance 1 frame)")
                    if c.transition_in and c.transition_in.duration_frames > c.duration_frames:
                        raise ValueError(f"clip {c.clip_id}: transition longer than clip")
                    for k in c.keyframes:
                        if k.frame >= c.duration_frames:
                            raise ValueError(f"clip {c.clip_id}: keyframe beyond clip end")
                    for e in c.effects:
                        if e.type == "lut" and e.lut_asset_id not in assets:
                            raise ValueError(f"clip {c.clip_id}: lut asset not in assets")
                elif isinstance(c, GraphicClip) and c.asset_id and c.asset_id not in assets:
                    raise ValueError(f"graphic {c.clip_id}: asset {c.asset_id} missing from assets")
        if end != self.duration_frames:
            raise ValueError(f"duration_frames {self.duration_frames} != last clip end {end}")
        return self


# ----------------------------------------------------------------------------- decisions, project
class EditDecision(Versioned):
    kind: Literal["edit_decision"] = "edit_decision"
    decision_id: Id
    type: Literal["select_moment", "trim", "cut", "reframe", "caption", "transition", "overlay", "audio", "broll", "color", "layout"]
    source: Literal["ai", "rule", "user", "style_profile"]
    clip_ids: list[Id] = Field(default_factory=list)
    rationale: str = Field(max_length=1000)
    confidence: Unit = 1.0
    evidence: list[str] = Field(default_factory=list, max_length=20)   # e.g. "transcript_segment:14", "shot:3", "style:/pacing/shot_seconds_max"
    ai_usage_record_id: Id | None = None


class RenderProfile(Versioned):
    kind: Literal["render_profile"] = "render_profile"
    render_profile_id: Id
    name: str
    container: Literal["mp4"] = "mp4"
    video_codec: Literal["h264", "h265"] = "h264"
    preset: Literal["ultrafast", "veryfast", "fast", "medium", "slow"] = "veryfast"
    crf: int = Field(default=20, ge=14, le=35)
    pix_fmt: Literal["yuv420p"] = "yuv420p"
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    frame_rate: Rational
    audio_codec: Literal["aac"] = "aac"
    audio_bitrate_kbps: int = Field(default=160, ge=64, le=320)
    loudness_target_lufs: float | None = Field(default=-16.0, ge=-30, le=-8)
    max_size_mb: int | None = Field(default=None, gt=0)
    faststart: bool = True
    target_platform: Literal["youtube", "instagram", "tiktok", "facebook", "generic"] = "generic"
    is_preview: bool = False


class EditProject(Versioned):
    kind: Literal["edit_project"] = "edit_project"
    project_id: Id
    name: str = Field(min_length=1, max_length=200)
    workflow: Literal["video_production", "video_editing", "intelligent_clipping"]
    version: int = Field(ge=1)
    parent_version: int | None = Field(default=None, ge=1)
    status: Literal["draft", "planned", "awaiting_review", "approved", "rendering", "rendered", "failed"]
    owner_user_id: Id
    created_at: UTC
    source_asset_ids: list[Id] = Field(min_length=0)
    style_profile: StyleProfileRef | None = None
    render_profile_id: Id | None = None
    clip_candidate_id: Id | None = None
    timeline: EditTimeline
    decisions: list[EditDecision] = Field(default_factory=list)
    planned_by_job_id: Id | None = None

    @model_validator(mode="after")
    def _decision_refs(self):
        ids = {d.decision_id for d in self.decisions}
        clip_ids = {c.clip_id for t in self.timeline.tracks for c in t.clips}
        for t in self.timeline.tracks:
            for c in t.clips:
                for d in c.decision_ids:
                    if d not in ids:
                        raise ValueError(f"clip {c.clip_id} cites unknown decision {d}")
        for d in self.decisions:
            for cid in d.clip_ids:
                if cid not in clip_ids:
                    raise ValueError(f"decision {d.decision_id} cites unknown clip {cid}")
        return self


# ----------------------------------------------------------------------------- render output and QC
class RendererInfo(Contract):
    name: Literal["ffmpeg"]
    version: str
    ffmpeg_build: str | None = None


class RenderArtifact(Versioned):
    kind: Literal["render_artifact"] = "render_artifact"
    artifact_id: Id
    project_id: Id
    project_version: int = Field(ge=1)
    render_profile_id: Id
    job_id: Id
    file_path: RelPath
    sha256: Sha256
    size_bytes: int = Field(gt=0)
    duration_frames: int = Field(gt=0)
    frame_rate: Rational
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    created_at: UTC
    timeline_sha256: Sha256                              # hash of the canonical timeline JSON that was rendered
    renderer: RendererInfo
    source_asset_ids: list[Id] = Field(min_length=0)
    style_profile: StyleProfileRef | None = None
    clip_candidate_id: Id | None = None
    quality_report_id: Id | None = None
    is_preview: bool = False


QCCheckId = Literal["file_exists", "readable", "duration", "resolution", "aspect_ratio", "frame_rate", "audio_present",
                    "audio_not_silent", "not_black", "caption_bounds", "codec_compat", "size_limit", "loudness"]


class QCCheck(Contract):
    check_id: QCCheckId
    status: Literal["pass", "warn", "fail", "skipped"]
    measured: str | float | None = None
    expected: str | float | None = None
    tolerance: float | None = None
    message: str = Field(default="", max_length=500)


class QualityReport(Versioned):
    kind: Literal["quality_report"] = "quality_report"
    report_id: Id
    artifact_id: Id
    created_at: UTC
    tools: list[str]
    checks: list[QCCheck] = Field(min_length=1)
    passed: bool

    @model_validator(mode="after")
    def _consistent(self):
        if self.passed != all(c.status != "fail" for c in self.checks):
            raise ValueError("passed must equal 'no check failed'")
        return self
