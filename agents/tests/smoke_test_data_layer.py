#!/usr/bin/env python3
"""End-to-end smoke test for digitwin_data against an in-memory SQLite database.

Not a full pytest suite (no external test-runner dependency) — this exercises every
repository once, including multi-user isolation, and exits non-zero on failure so it
can be run as a quick CI-less sanity check:

    cd agents && python3 tests/smoke_test_data_layer.py
"""

from __future__ import annotations

import sys
from datetime import date, datetime, timedelta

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
    new_id,
)
from digitwin_data.sqlalchemy_backend import (
    SqlAlchemyBodyAgeScoreRepository,
    SqlAlchemyBodyScanRepository,
    SqlAlchemyDigestionResultRepository,
    SqlAlchemyHealthReportRepository,
    SqlAlchemyKeyParameterRepository,
    SqlAlchemyMealLogRepository,
    SqlAlchemyUserRepository,
    SqlAlchemyWorkoutLogRepository,
    init_db,
    make_engine,
    make_session_factory,
)


def main() -> int:
    engine = make_engine("sqlite:///:memory:")
    init_db(engine)
    sessions = make_session_factory(engine)

    users = SqlAlchemyUserRepository(sessions)
    key_params = SqlAlchemyKeyParameterRepository(sessions)
    health_reports = SqlAlchemyHealthReportRepository(sessions)
    body_scans = SqlAlchemyBodyScanRepository(sessions)
    workouts = SqlAlchemyWorkoutLogRepository(sessions)
    meals = SqlAlchemyMealLogRepository(sessions)
    digestion_results = SqlAlchemyDigestionResultRepository(sessions)
    body_age_scores = SqlAlchemyBodyAgeScoreRepository(sessions)

    now = datetime.utcnow()

    # --- multi-user: two independent users ---
    alice = users.create(
        User(id=new_id(), display_name="Alice", email="alice@example.com", date_of_birth=date(1990, 1, 1))
    )
    bob = users.create(
        User(id=new_id(), display_name="Bob", email="bob@example.com", biological_sex=BiologicalSex.MALE)
    )
    assert users.get(alice.id).display_name == "Alice"
    assert users.get_by_email("bob@example.com").id == bob.id
    assert {u.id for u in users.list_all()} == {alice.id, bob.id}
    print("[ OK ] users: create/get/get_by_email/list_all")

    # --- key parameters (time series) ---
    key_params.add_reading(
        KeyParameterReading(new_id(), alice.id, now - timedelta(days=30), "weight_kg", 68.0, "kg")
    )
    key_params.add_reading(KeyParameterReading(new_id(), alice.id, now, "weight_kg", 67.2, "kg"))
    latest = key_params.latest_for_user(alice.id, "weight_kg")
    assert latest is not None and latest.value == 67.2
    assert len(key_params.list_for_user(alice.id)) == 2
    assert key_params.list_for_user(bob.id) == []
    print("[ OK ] key parameter readings: add/list/latest, scoped per user")

    # --- health report (placeholder shape, still exercised structurally) ---
    health_reports.add_report(
        HealthReport(
            id=new_id(),
            user_id=alice.id,
            collected_at=date.today(),
            source="example lab",
            values=[HealthReportValue(name="LDL cholesterol", value=95, unit="mg/dL", reference_range_high=100)],
        )
    )
    alice_reports = health_reports.list_for_user(alice.id)
    assert len(alice_reports) == 1 and alice_reports[0].values[0].name == "LDL cholesterol"
    assert health_reports.list_for_user(bob.id) == []
    print("[ OK ] health reports: add/list with nested values, scoped per user")

    # --- body scan session ---
    scan = body_scans.add_session(
        BodyScanSession(
            id=new_id(),
            user_id=alice.id,
            capture_mode="OperatorWalk",
            frame_count=842,
            started_at=now - timedelta(minutes=5),
            ended_at=now,
            transforms_json_path="CaptureSessions/session_x/transforms.json",
        )
    )
    assert body_scans.get(scan.id).frame_count == 842
    print("[ OK ] body scan sessions: add/get")

    # --- workout log ---
    workouts.add_log(
        WorkoutLog(new_id(), alice.id, now - timedelta(hours=2), "strength", duration_minutes=45)
    )
    assert len(workouts.list_for_user(alice.id)) == 1
    print("[ OK ] workout logs: add/list")

    # --- meal log with manually-entered food items (no recognition model implemented) ---
    meal = meals.add_meal(
        MealLog(
            id=new_id(),
            user_id=alice.id,
            logged_at=now,
            media_type=MealMediaType.IMAGE,
            media_path="media/meals/alice/lunch_20260818.jpg",
            recognition_status=RecognitionStatus.NOT_REQUESTED,
            food_items=[
                MealFoodItem(name="grilled chicken breast", estimated_grams=150),
                MealFoodItem(name="steamed rice", estimated_grams=200),
            ],
        )
    )
    fetched_meal = meals.get(meal.id)
    assert fetched_meal is not None and len(fetched_meal.food_items) == 2
    assert len(meals.list_for_user(alice.id)) == 1
    assert meals.list_for_user(bob.id) == []
    print("[ OK ] meal logs: add/get/list with nested food items, scoped per user")

    # --- digestion simulation result, tied 1:1 to the meal ---
    digestion_results.add_result(
        DigestionSimulationResult(
            id=new_id(),
            meal_log_id=meal.id,
            user_id=alice.id,
            computed_at=now,
            stages=[
                DigestionStage("stomach", 0, 120, organs_affected=["stomach"]),
                DigestionStage("small_intestine", 120, 240, organs_affected=["small_intestine", "liver", "pancreas"]),
            ],
        )
    )
    result = digestion_results.get_for_meal(meal.id)
    assert result is not None and len(result.stages) == 2
    assert result.stages[1].organs_affected == ["small_intestine", "liver", "pancreas"]
    print("[ OK ] digestion simulation results: add/get_for_meal with nested stages + organs_affected")

    # --- body age score ---
    body_age_scores.add_score(
        BodyAgeScore(
            id=new_id(),
            user_id=alice.id,
            computed_at=now,
            chronological_age_years=35.0,
            estimated_body_age_years=31.5,
            components=[BodyAgeScoreComponent(factor="cardio_fitness", contribution=-2.0)],
        )
    )
    latest_score = body_age_scores.latest_for_user(alice.id)
    assert latest_score is not None and latest_score.estimated_body_age_years == 31.5
    assert body_age_scores.latest_for_user(bob.id) is None
    print("[ OK ] body age scores: add/list/latest, scoped per user")

    print("\nPASS — all digitwin_data repositories round-trip correctly against SQLite.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        print(f"\nFAIL — {exc}")
        sys.exit(1)
