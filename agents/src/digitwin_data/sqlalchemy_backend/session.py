"""Engine/session setup. The connection URL is the entire "which database" decision —
nothing else in this backend changes based on it.

Examples:
    sqlite:///digitwin.db                          local file (default, zero setup)
    sqlite:///:memory:                              in-process, for tests
    postgresql+psycopg2://user:pass@host/dbname     requires `pip install psycopg2-binary`
    mysql+pymysql://user:pass@host/dbname           requires `pip install pymysql`
"""

from __future__ import annotations

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import sessionmaker

from .schema import Base

DEFAULT_CONNECTION_URL = "sqlite:///digitwin.db"


def make_engine(connection_url: str = DEFAULT_CONNECTION_URL) -> Engine:
    connect_args = {"check_same_thread": False} if connection_url.startswith("sqlite") else {}
    return create_engine(connection_url, future=True, connect_args=connect_args)


def init_db(engine: Engine) -> None:
    """Creates all tables that don't already exist. Safe to call repeatedly."""
    Base.metadata.create_all(engine)


def make_session_factory(engine: Engine) -> sessionmaker:
    return sessionmaker(bind=engine, future=True, expire_on_commit=False)
