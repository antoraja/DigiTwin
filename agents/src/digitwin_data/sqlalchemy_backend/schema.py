"""SQLAlchemy ORM table definitions. Internal to this backend — application/agent code
should never import from here directly; go through digitwin_data.repositories instead.
"""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from digitwin_data.models import new_id


class Base(DeclarativeBase):
    pass


class UserRow(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    display_name: Mapped[str] = mapped_column(String(200))
    email: Mapped[str | None] = mapped_column(String(320), nullable=True, unique=True)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    biological_sex: Mapped[str] = mapped_column(String(20), default="unspecified")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class KeyParameterReadingRow(Base):
    __tablename__ = "key_parameter_readings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    parameter_name: Mapped[str] = mapped_column(String(100), index=True)
    value: Mapped[float] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(50))


class HealthReportRow(Base):
    __tablename__ = "health_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    collected_at: Mapped[date] = mapped_column(Date)
    source: Mapped[str | None] = mapped_column(String(200), nullable=True)

    values: Mapped[list["HealthReportValueRow"]] = relationship(
        back_populates="report", cascade="all, delete-orphan"
    )


class HealthReportValueRow(Base):
    __tablename__ = "health_report_values"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    report_id: Mapped[str] = mapped_column(String(36), ForeignKey("health_reports.id"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    value: Mapped[float] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(50))
    reference_range_low: Mapped[float | None] = mapped_column(Float, nullable=True)
    reference_range_high: Mapped[float | None] = mapped_column(Float, nullable=True)

    report: Mapped[HealthReportRow] = relationship(back_populates="values")


class BodyScanSessionRow(Base):
    __tablename__ = "body_scan_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    capture_mode: Mapped[str] = mapped_column(String(30))
    frame_count: Mapped[int] = mapped_column(Integer)
    started_at: Mapped[datetime] = mapped_column(DateTime)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    transforms_json_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    mesh_path: Mapped[str | None] = mapped_column(String(500), nullable=True)


class WorkoutLogRow(Base):
    __tablename__ = "workout_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime)
    activity_type: Mapped[str] = mapped_column(String(100))
    duration_minutes: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class MealLogRow(Base):
    __tablename__ = "meal_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    logged_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    media_type: Mapped[str] = mapped_column(String(20), default="none")
    media_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    recognition_status: Mapped[str] = mapped_column(String(20), default="not_requested")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    food_items: Mapped[list["MealFoodItemRow"]] = relationship(
        back_populates="meal", cascade="all, delete-orphan"
    )


class MealFoodItemRow(Base):
    __tablename__ = "meal_food_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    meal_id: Mapped[str] = mapped_column(String(36), ForeignKey("meal_logs.id"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    estimated_grams: Mapped[float | None] = mapped_column(Float, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)

    meal: Mapped[MealLogRow] = relationship(back_populates="food_items")


class DigestionSimulationResultRow(Base):
    __tablename__ = "digestion_simulation_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    meal_log_id: Mapped[str] = mapped_column(String(36), ForeignKey("meal_logs.id"), index=True, unique=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    computed_at: Mapped[datetime] = mapped_column(DateTime)
    disclaimer: Mapped[str] = mapped_column(Text)

    stages: Mapped[list["DigestionStageRow"]] = relationship(
        back_populates="result", cascade="all, delete-orphan"
    )


class DigestionStageRow(Base):
    __tablename__ = "digestion_stages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    result_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("digestion_simulation_results.id"), index=True
    )
    stage: Mapped[str] = mapped_column(String(30))
    starts_minutes_after_intake: Mapped[float] = mapped_column(Float)
    duration_minutes: Mapped[float] = mapped_column(Float)
    organs_affected: Mapped[list[str]] = mapped_column(JSON, default=list)

    result: Mapped[DigestionSimulationResultRow] = relationship(back_populates="stages")


class BodyAgeScoreRow(Base):
    __tablename__ = "body_age_scores"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    computed_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    chronological_age_years: Mapped[float] = mapped_column(Float)
    estimated_body_age_years: Mapped[float] = mapped_column(Float)
    disclaimer: Mapped[str] = mapped_column(Text)

    components: Mapped[list["BodyAgeScoreComponentRow"]] = relationship(
        back_populates="score", cascade="all, delete-orphan"
    )


class BodyAgeScoreComponentRow(Base):
    __tablename__ = "body_age_score_components"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    score_id: Mapped[str] = mapped_column(String(36), ForeignKey("body_age_scores.id"), index=True)
    factor: Mapped[str] = mapped_column(String(100))
    contribution: Mapped[float] = mapped_column(Float)

    score: Mapped[BodyAgeScoreRow] = relationship(back_populates="components")
