"""SQLAlchemy-backed implementation of digitwin_data.repositories.

This is one concrete backend, not the data model itself — see the package-level
docstring in digitwin_data/__init__.py. SQLAlchemy was picked because its connection
URL alone is enough to target SQLite, PostgreSQL, or MySQL/MariaDB without changing any
code here, which covers "adaptable to any (relational) tech" for free. A non-relational
backend (e.g. a document store) would be a new sibling package implementing
digitwin_data.repositories directly, not a change to this one.
"""

from .repositories import (
    SqlAlchemyBodyAgeScoreRepository,
    SqlAlchemyBodyScanRepository,
    SqlAlchemyDigestionResultRepository,
    SqlAlchemyHealthReportRepository,
    SqlAlchemyKeyParameterRepository,
    SqlAlchemyMealLogRepository,
    SqlAlchemyUserRepository,
    SqlAlchemyWorkoutLogRepository,
)
from .session import init_db, make_engine, make_session_factory

__all__ = [
    "make_engine",
    "init_db",
    "make_session_factory",
    "SqlAlchemyUserRepository",
    "SqlAlchemyKeyParameterRepository",
    "SqlAlchemyHealthReportRepository",
    "SqlAlchemyBodyScanRepository",
    "SqlAlchemyWorkoutLogRepository",
    "SqlAlchemyMealLogRepository",
    "SqlAlchemyDigestionResultRepository",
    "SqlAlchemyBodyAgeScoreRepository",
]
