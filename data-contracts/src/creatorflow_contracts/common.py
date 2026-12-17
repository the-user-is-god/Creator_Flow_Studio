"""Shared primitives for every CreatorFlow data contract (schema family 1.x).

Rules applied to ALL contracts:
* ``extra="forbid"``: unknown fields are rejected (schema-version drift must be explicit).
* Every top-level contract carries ``schema_version`` (semver) and ``kind``.
* Times are exact: ``RationalTime`` (seconds = value / scale) or integer timeline frames. Floats are never used for
  frame-accurate edit positions. Transcript word times are integer milliseconds (the precision ASR provides).
* File locations are POSIX paths RELATIVE to the customer data directory; never absolute, never containing "..".
* Secrets never appear in any contract. Credentials are referenced by opaque ``vault_ref`` strings only.
"""
from __future__ import annotations

import re
from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, field_validator

SCHEMA_VERSION = "1.0.0"
Id = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9_-]{5,63}$")]
Sha256 = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
Unit = Annotated[float, Field(ge=0.0, le=1.0)]


def _relative_posix(v: str) -> str:
    if (not v or v.startswith(("/", "\\")) or "\\" in v or "\x00" in v or re.match(r"^[A-Za-z]:", v)
            or ".." in v.split("/")):
        raise ValueError("must be a relative POSIX path inside the data directory")
    return v


RelPath = Annotated[str, AfterValidator(_relative_posix)]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, validate_assignment=True)


class Versioned(Contract):
    schema_version: Literal["1.0.0"] = SCHEMA_VERSION


class Rational(Contract):
    """A frame rate or timebase such as 30000/1001."""
    num: int = Field(gt=0)
    den: int = Field(gt=0)

    @property
    def as_float(self) -> float:
        return self.num / self.den


class RationalTime(Contract):
    """Exact time: ``value / scale`` seconds. ``scale`` defaults to 90000 (MPEG timebase)."""
    value: int = Field(ge=0)
    scale: int = Field(default=90000, gt=0)


class TimeRange(Contract):
    start: RationalTime
    end: RationalTime

    @field_validator("end")
    @classmethod
    def _positive(cls, end: RationalTime, info):
        s = info.data.get("start")
        if s is not None and end.value * s.scale <= s.value * end.scale:
            raise ValueError("end must be after start")
        return end


class Estimate(Contract):
    """How a reference-analysis value was obtained. ``unknown`` values carry no ``value``."""
    status: Literal["measured", "estimated", "unknown"]
    confidence: Unit = 0.0
    observations: list[str] = Field(default_factory=list, max_length=20)  # human-readable supporting evidence

    @field_validator("confidence")
    @classmethod
    def _unknown_has_zero(cls, v, info):
        if info.data.get("status") == "unknown" and v != 0.0:
            raise ValueError("unknown estimates must have confidence 0")
        return v


class NumEstimate(Estimate):
    value: float | None = None
    unit: str | None = None


class LabelEstimate(Estimate):
    value: str | None = None


class BoolEstimate(Estimate):
    value: bool | None = None


UTC = Annotated[datetime, AfterValidator(lambda d: d if d.tzinfo is not None else (_ for _ in ()).throw(ValueError("timezone-aware UTC datetime required")))]
