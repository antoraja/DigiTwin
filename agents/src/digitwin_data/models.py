"""Domain models for DigiTwin's data layer.

Plain dataclasses on purpose — zero database coupling, so they're safe to import from
agent logic, API handlers, or tests without dragging in SQLAlchemy or any specific
backend. See sqlalchemy_backend/schema.py for how these map to actual tables, and
repositories.py for how code is meant to read/write them.

Every entity below carries a user_id (or hangs off something that does) — this is a
multi-user data model from the start, not a personal-single-user one.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum


def new_id() -> str:
    return str(uuid.uuid4())


class BiologicalSex(str, Enum):
    """Used only where it's actually relevant to a formula (e.g. some body-age
    calculations reference it) — never displayed as a required/gendered field."""

    FEMALE = "female"
    MALE = "male"
    UNSPECIFIED = "unspecified"


class MealMediaType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    NONE = "none"


class RecognitionStatus(str, Enum):
    """State of automatic food recognition from uploaded media. No recognition model
    is implemented yet (see agents/src/digitwin_data/README.md) — NOT_REQUESTED and
    manually-entered food_items are the only paths that actually work today."""

    NOT_REQUESTED = "not_requested"
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class User:
    id: str
    display_name: str
    email: str | None = None
    date_of_birth: date | None = None
    biological_sex: BiologicalSex = BiologicalSex.UNSPECIFIED
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class KeyParameterReading:
    """A single point-in-time reading of a baseline body parameter — weight, height,
    resting heart rate, etc. Time-series by design: a user has many of these over time,
    not one fixed value. parameter_name has no fixed vocabulary yet (see README)."""

    id: str
    user_id: str
    recorded_at: datetime
    parameter_name: str
    value: float
    unit: str


@dataclass
class HealthReportValue:
    name: str
    value: float
    unit: str
    reference_range_low: float | None = None
    reference_range_high: float | None = None


@dataclass
class HealthReport:
    """One imported lab/vitals report. Shape mirrors
    agents/schemas/health_report.schema.json, which is still a placeholder pending a
    real report format — see docs/phase1-status.md."""

    id: str
    user_id: str
    collected_at: date
    source: str | None = None
    values: list[HealthReportValue] = field(default_factory=list)


@dataclass
class BodyScanSession:
    """One Phase 1 capture session, plus whatever reconstruction (Phase 2, not built)
    later attaches to it. Mirrors agents/schemas/body_scan_result.schema.json."""

    id: str
    user_id: str
    capture_mode: str
    frame_count: int
    started_at: datetime
    ended_at: datetime | None = None
    transforms_json_path: str | None = None
    mesh_path: str | None = None


@dataclass
class WorkoutLog:
    id: str
    user_id: str
    started_at: datetime
    activity_type: str
    duration_minutes: float | None = None
    notes: str | None = None


@dataclass
class MealFoodItem:
    """One food item within a meal. confidence is set only when populated by an
    automatic recognition step (not implemented) — None means manually entered."""

    name: str
    estimated_grams: float | None = None
    confidence: float | None = None


@dataclass
class MealLog:
    """A logged eating event, optionally with an uploaded photo/video. media_path is a
    filesystem path or URI to the actual file — the file itself is never stored in the
    database, see README for why. Automatic food recognition from media is NOT
    implemented; recognition_status stays NOT_REQUESTED unless/until that exists, and
    food_items must be entered manually until then."""

    id: str
    user_id: str
    logged_at: datetime
    media_type: MealMediaType = MealMediaType.NONE
    media_path: str | None = None
    recognition_status: RecognitionStatus = RecognitionStatus.NOT_REQUESTED
    food_items: list[MealFoodItem] = field(default_factory=list)
    notes: str | None = None


@dataclass
class DigestionStage:
    """One stage of a digestion timeline for a meal, and which organs are involved.
    stage/organ vocabulary and timing values are NOT implemented with cited reference
    data yet — see digitwin_agents/physiology_agent.py."""

    stage: str  # "mouth" | "stomach" | "small_intestine" | "large_intestine"
    starts_minutes_after_intake: float
    duration_minutes: float
    organs_affected: list[str] = field(default_factory=list)


@dataclass
class DigestionSimulationResult:
    id: str
    meal_log_id: str
    user_id: str
    computed_at: datetime
    stages: list[DigestionStage] = field(default_factory=list)
    disclaimer: str = "Educational simulation only, not medical advice. Individual digestion varies."


@dataclass
class BodyAgeScoreComponent:
    factor: str
    contribution: float


@dataclass
class BodyAgeScore:
    id: str
    user_id: str
    computed_at: datetime
    chronological_age_years: float
    estimated_body_age_years: float
    components: list[BodyAgeScoreComponent] = field(default_factory=list)
    disclaimer: str = "Wellness estimate only, not a medical or diagnostic measurement."
