"""Repository interfaces: the one contract agent/application code should depend on.

Each ABC below is deliberately scoped to one aggregate so a future implementation can
swap the backend for a single concern (e.g. move MealLog media metadata to a different
store) without touching the others. `digitwin_data.sqlalchemy_backend` is the only
concrete implementation today; any backend (a different SQL engine, a document store,
a hosted API) just needs to implement these same classes to be a drop-in replacement —
nothing outside this file's contract should ever change.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .models import (
    BodyAgeScore,
    BodyScanSession,
    DigestionSimulationResult,
    HealthReport,
    KeyParameterReading,
    MealLog,
    User,
    WorkoutLog,
)


class UserRepository(ABC):
    @abstractmethod
    def create(self, user: User) -> User: ...

    @abstractmethod
    def get(self, user_id: str) -> User | None: ...

    @abstractmethod
    def get_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    def list_all(self) -> list[User]: ...


class KeyParameterRepository(ABC):
    @abstractmethod
    def add_reading(self, reading: KeyParameterReading) -> KeyParameterReading: ...

    @abstractmethod
    def list_for_user(self, user_id: str, parameter_name: str | None = None) -> list[KeyParameterReading]: ...

    @abstractmethod
    def latest_for_user(self, user_id: str, parameter_name: str) -> KeyParameterReading | None: ...


class HealthReportRepository(ABC):
    @abstractmethod
    def add_report(self, report: HealthReport) -> HealthReport: ...

    @abstractmethod
    def get(self, report_id: str) -> HealthReport | None: ...

    @abstractmethod
    def list_for_user(self, user_id: str) -> list[HealthReport]: ...


class BodyScanRepository(ABC):
    @abstractmethod
    def add_session(self, session: BodyScanSession) -> BodyScanSession: ...

    @abstractmethod
    def get(self, session_id: str) -> BodyScanSession | None: ...

    @abstractmethod
    def list_for_user(self, user_id: str) -> list[BodyScanSession]: ...


class WorkoutLogRepository(ABC):
    @abstractmethod
    def add_log(self, log: WorkoutLog) -> WorkoutLog: ...

    @abstractmethod
    def list_for_user(self, user_id: str) -> list[WorkoutLog]: ...


class MealLogRepository(ABC):
    @abstractmethod
    def add_meal(self, meal: MealLog) -> MealLog: ...

    @abstractmethod
    def get(self, meal_id: str) -> MealLog | None: ...

    @abstractmethod
    def list_for_user(self, user_id: str) -> list[MealLog]: ...


class DigestionResultRepository(ABC):
    @abstractmethod
    def add_result(self, result: DigestionSimulationResult) -> DigestionSimulationResult: ...

    @abstractmethod
    def get_for_meal(self, meal_log_id: str) -> DigestionSimulationResult | None: ...


class BodyAgeScoreRepository(ABC):
    @abstractmethod
    def add_score(self, score: BodyAgeScore) -> BodyAgeScore: ...

    @abstractmethod
    def list_for_user(self, user_id: str) -> list[BodyAgeScore]: ...

    @abstractmethod
    def latest_for_user(self, user_id: str) -> BodyAgeScore | None: ...
