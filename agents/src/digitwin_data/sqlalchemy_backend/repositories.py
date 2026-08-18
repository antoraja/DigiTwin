"""Concrete repository implementations backed by SQLAlchemy. Each class implements one
ABC from digitwin_data.repositories and only that ABC's public contract — callers
should type-hint against the interface, not these classes, so swapping backends later
is a one-line change at the composition root.
"""

from __future__ import annotations

from sqlalchemy.orm import sessionmaker

from digitwin_data.models import (
    BiologicalSex,
    BodyAgeScore,
    BodyAgeScoreComponent,
    BodyScanSession,
    DigestionSimulationResult,
    DigestionStage,
    HealthReport,
    HealthReportValue,
    KeyParameterReading,
    MealFoodItem,
    MealLog,
    MealMediaType,
    RecognitionStatus,
    User,
    WorkoutLog,
)
from digitwin_data.repositories import (
    BodyAgeScoreRepository,
    BodyScanRepository,
    DigestionResultRepository,
    HealthReportRepository,
    KeyParameterRepository,
    MealLogRepository,
    UserRepository,
    WorkoutLogRepository,
)

from . import schema as orm


def _user_to_domain(row: orm.UserRow) -> User:
    return User(
        id=row.id,
        display_name=row.display_name,
        email=row.email,
        date_of_birth=row.date_of_birth,
        biological_sex=BiologicalSex(row.biological_sex),
        created_at=row.created_at,
    )


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    def create(self, user: User) -> User:
        with self._session_factory.begin() as session:
            row = orm.UserRow(
                id=user.id,
                display_name=user.display_name,
                email=user.email,
                date_of_birth=user.date_of_birth,
                biological_sex=user.biological_sex.value,
                created_at=user.created_at,
            )
            session.add(row)
            session.flush()
            return _user_to_domain(row)

    def get(self, user_id: str) -> User | None:
        with self._session_factory() as session:
            row = session.get(orm.UserRow, user_id)
            return _user_to_domain(row) if row else None

    def get_by_email(self, email: str) -> User | None:
        with self._session_factory() as session:
            row = session.query(orm.UserRow).filter_by(email=email).one_or_none()
            return _user_to_domain(row) if row else None

    def list_all(self) -> list[User]:
        with self._session_factory() as session:
            return [_user_to_domain(row) for row in session.query(orm.UserRow).all()]


def _key_parameter_to_domain(row: orm.KeyParameterReadingRow) -> KeyParameterReading:
    return KeyParameterReading(
        id=row.id,
        user_id=row.user_id,
        recorded_at=row.recorded_at,
        parameter_name=row.parameter_name,
        value=row.value,
        unit=row.unit,
    )


class SqlAlchemyKeyParameterRepository(KeyParameterRepository):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    def add_reading(self, reading: KeyParameterReading) -> KeyParameterReading:
        with self._session_factory.begin() as session:
            row = orm.KeyParameterReadingRow(
                id=reading.id,
                user_id=reading.user_id,
                recorded_at=reading.recorded_at,
                parameter_name=reading.parameter_name,
                value=reading.value,
                unit=reading.unit,
            )
            session.add(row)
            session.flush()
            return _key_parameter_to_domain(row)

    def list_for_user(self, user_id: str, parameter_name: str | None = None) -> list[KeyParameterReading]:
        with self._session_factory() as session:
            query = session.query(orm.KeyParameterReadingRow).filter_by(user_id=user_id)
            if parameter_name is not None:
                query = query.filter_by(parameter_name=parameter_name)
            query = query.order_by(orm.KeyParameterReadingRow.recorded_at)
            return [_key_parameter_to_domain(row) for row in query.all()]

    def latest_for_user(self, user_id: str, parameter_name: str) -> KeyParameterReading | None:
        with self._session_factory() as session:
            row = (
                session.query(orm.KeyParameterReadingRow)
                .filter_by(user_id=user_id, parameter_name=parameter_name)
                .order_by(orm.KeyParameterReadingRow.recorded_at.desc())
                .first()
            )
            return _key_parameter_to_domain(row) if row else None


def _health_report_to_domain(row: orm.HealthReportRow) -> HealthReport:
    return HealthReport(
        id=row.id,
        user_id=row.user_id,
        collected_at=row.collected_at,
        source=row.source,
        values=[
            HealthReportValue(
                name=v.name,
                value=v.value,
                unit=v.unit,
                reference_range_low=v.reference_range_low,
                reference_range_high=v.reference_range_high,
            )
            for v in row.values
        ],
    )


class SqlAlchemyHealthReportRepository(HealthReportRepository):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    def add_report(self, report: HealthReport) -> HealthReport:
        with self._session_factory.begin() as session:
            row = orm.HealthReportRow(
                id=report.id,
                user_id=report.user_id,
                collected_at=report.collected_at,
                source=report.source,
                values=[
                    orm.HealthReportValueRow(
                        name=v.name,
                        value=v.value,
                        unit=v.unit,
                        reference_range_low=v.reference_range_low,
                        reference_range_high=v.reference_range_high,
                    )
                    for v in report.values
                ],
            )
            session.add(row)
            session.flush()
            return _health_report_to_domain(row)

    def get(self, report_id: str) -> HealthReport | None:
        with self._session_factory() as session:
            row = session.get(orm.HealthReportRow, report_id)
            return _health_report_to_domain(row) if row else None

    def list_for_user(self, user_id: str) -> list[HealthReport]:
        with self._session_factory() as session:
            query = session.query(orm.HealthReportRow).filter_by(user_id=user_id)
            return [_health_report_to_domain(row) for row in query.all()]


def _body_scan_to_domain(row: orm.BodyScanSessionRow) -> BodyScanSession:
    return BodyScanSession(
        id=row.id,
        user_id=row.user_id,
        capture_mode=row.capture_mode,
        frame_count=row.frame_count,
        started_at=row.started_at,
        ended_at=row.ended_at,
        transforms_json_path=row.transforms_json_path,
        mesh_path=row.mesh_path,
    )


class SqlAlchemyBodyScanRepository(BodyScanRepository):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    def add_session(self, session_: BodyScanSession) -> BodyScanSession:
        with self._session_factory.begin() as session:
            row = orm.BodyScanSessionRow(
                id=session_.id,
                user_id=session_.user_id,
                capture_mode=session_.capture_mode,
                frame_count=session_.frame_count,
                started_at=session_.started_at,
                ended_at=session_.ended_at,
                transforms_json_path=session_.transforms_json_path,
                mesh_path=session_.mesh_path,
            )
            session.add(row)
            session.flush()
            return _body_scan_to_domain(row)

    def get(self, session_id: str) -> BodyScanSession | None:
        with self._session_factory() as session:
            row = session.get(orm.BodyScanSessionRow, session_id)
            return _body_scan_to_domain(row) if row else None

    def list_for_user(self, user_id: str) -> list[BodyScanSession]:
        with self._session_factory() as session:
            query = session.query(orm.BodyScanSessionRow).filter_by(user_id=user_id)
            return [_body_scan_to_domain(row) for row in query.all()]


def _workout_log_to_domain(row: orm.WorkoutLogRow) -> WorkoutLog:
    return WorkoutLog(
        id=row.id,
        user_id=row.user_id,
        started_at=row.started_at,
        activity_type=row.activity_type,
        duration_minutes=row.duration_minutes,
        notes=row.notes,
    )


class SqlAlchemyWorkoutLogRepository(WorkoutLogRepository):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    def add_log(self, log: WorkoutLog) -> WorkoutLog:
        with self._session_factory.begin() as session:
            row = orm.WorkoutLogRow(
                id=log.id,
                user_id=log.user_id,
                started_at=log.started_at,
                activity_type=log.activity_type,
                duration_minutes=log.duration_minutes,
                notes=log.notes,
            )
            session.add(row)
            session.flush()
            return _workout_log_to_domain(row)

    def list_for_user(self, user_id: str) -> list[WorkoutLog]:
        with self._session_factory() as session:
            query = session.query(orm.WorkoutLogRow).filter_by(user_id=user_id)
            return [_workout_log_to_domain(row) for row in query.all()]


def _meal_log_to_domain(row: orm.MealLogRow) -> MealLog:
    return MealLog(
        id=row.id,
        user_id=row.user_id,
        logged_at=row.logged_at,
        media_type=MealMediaType(row.media_type),
        media_path=row.media_path,
        recognition_status=RecognitionStatus(row.recognition_status),
        food_items=[
            MealFoodItem(name=i.name, estimated_grams=i.estimated_grams, confidence=i.confidence)
            for i in row.food_items
        ],
        notes=row.notes,
    )


class SqlAlchemyMealLogRepository(MealLogRepository):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    def add_meal(self, meal: MealLog) -> MealLog:
        with self._session_factory.begin() as session:
            row = orm.MealLogRow(
                id=meal.id,
                user_id=meal.user_id,
                logged_at=meal.logged_at,
                media_type=meal.media_type.value,
                media_path=meal.media_path,
                recognition_status=meal.recognition_status.value,
                notes=meal.notes,
                food_items=[
                    orm.MealFoodItemRow(
                        name=i.name, estimated_grams=i.estimated_grams, confidence=i.confidence
                    )
                    for i in meal.food_items
                ],
            )
            session.add(row)
            session.flush()
            return _meal_log_to_domain(row)

    def get(self, meal_id: str) -> MealLog | None:
        with self._session_factory() as session:
            row = session.get(orm.MealLogRow, meal_id)
            return _meal_log_to_domain(row) if row else None

    def list_for_user(self, user_id: str) -> list[MealLog]:
        with self._session_factory() as session:
            query = session.query(orm.MealLogRow).filter_by(user_id=user_id)
            return [_meal_log_to_domain(row) for row in query.all()]


def _digestion_result_to_domain(row: orm.DigestionSimulationResultRow) -> DigestionSimulationResult:
    return DigestionSimulationResult(
        id=row.id,
        meal_log_id=row.meal_log_id,
        user_id=row.user_id,
        computed_at=row.computed_at,
        stages=[
            DigestionStage(
                stage=s.stage,
                starts_minutes_after_intake=s.starts_minutes_after_intake,
                duration_minutes=s.duration_minutes,
                organs_affected=list(s.organs_affected or []),
            )
            for s in row.stages
        ],
        disclaimer=row.disclaimer,
    )


class SqlAlchemyDigestionResultRepository(DigestionResultRepository):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    def add_result(self, result: DigestionSimulationResult) -> DigestionSimulationResult:
        with self._session_factory.begin() as session:
            row = orm.DigestionSimulationResultRow(
                id=result.id,
                meal_log_id=result.meal_log_id,
                user_id=result.user_id,
                computed_at=result.computed_at,
                disclaimer=result.disclaimer,
                stages=[
                    orm.DigestionStageRow(
                        stage=s.stage,
                        starts_minutes_after_intake=s.starts_minutes_after_intake,
                        duration_minutes=s.duration_minutes,
                        organs_affected=list(s.organs_affected),
                    )
                    for s in result.stages
                ],
            )
            session.add(row)
            session.flush()
            return _digestion_result_to_domain(row)

    def get_for_meal(self, meal_log_id: str) -> DigestionSimulationResult | None:
        with self._session_factory() as session:
            row = session.query(orm.DigestionSimulationResultRow).filter_by(meal_log_id=meal_log_id).one_or_none()
            return _digestion_result_to_domain(row) if row else None


def _body_age_score_to_domain(row: orm.BodyAgeScoreRow) -> BodyAgeScore:
    return BodyAgeScore(
        id=row.id,
        user_id=row.user_id,
        computed_at=row.computed_at,
        chronological_age_years=row.chronological_age_years,
        estimated_body_age_years=row.estimated_body_age_years,
        components=[
            BodyAgeScoreComponent(factor=c.factor, contribution=c.contribution) for c in row.components
        ],
        disclaimer=row.disclaimer,
    )


class SqlAlchemyBodyAgeScoreRepository(BodyAgeScoreRepository):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    def add_score(self, score: BodyAgeScore) -> BodyAgeScore:
        with self._session_factory.begin() as session:
            row = orm.BodyAgeScoreRow(
                id=score.id,
                user_id=score.user_id,
                computed_at=score.computed_at,
                chronological_age_years=score.chronological_age_years,
                estimated_body_age_years=score.estimated_body_age_years,
                disclaimer=score.disclaimer,
                components=[
                    orm.BodyAgeScoreComponentRow(factor=c.factor, contribution=c.contribution)
                    for c in score.components
                ],
            )
            session.add(row)
            session.flush()
            return _body_age_score_to_domain(row)

    def list_for_user(self, user_id: str) -> list[BodyAgeScore]:
        with self._session_factory() as session:
            query = session.query(orm.BodyAgeScoreRow).filter_by(user_id=user_id)
            return [_body_age_score_to_domain(row) for row in query.all()]

    def latest_for_user(self, user_id: str) -> BodyAgeScore | None:
        with self._session_factory() as session:
            row = (
                session.query(orm.BodyAgeScoreRow)
                .filter_by(user_id=user_id)
                .order_by(orm.BodyAgeScoreRow.computed_at.desc())
                .first()
            )
            return _body_age_score_to_domain(row) if row else None
