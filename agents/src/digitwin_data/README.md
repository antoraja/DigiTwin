# digitwin_data

A functional, multi-user data layer for DigiTwin. Unlike `digitwin_agents/` (still
interface stubs), this package is real and tested — see
`agents/tests/smoke_test_data_layer.py`.

## Why it's split this way

```
digitwin_data/
    models.py                    Domain dataclasses — no DB dependency at all
    repositories.py               Abstract interfaces (one ABC per aggregate)
    sqlalchemy_backend/           The one concrete implementation today
        schema.py                  ORM table definitions
        session.py                  Engine/session factory
        repositories.py             Concrete repo classes implementing the ABCs
```

`models.py` and `repositories.py` don't import SQLAlchemy or anything backend-specific.
Agent/application code should only ever depend on those two files — the contract — and
receive a concrete repository instance via dependency injection (see the smoke test for
the pattern). That's what "adaptable to any tech" means in practice here: swapping the
backend is writing one new sibling to `sqlalchemy_backend/` that implements the same
ABCs, not touching `digitwin_agents/` or anything downstream.

`sqlalchemy_backend/` itself covers more ground than the name implies: the entire
"which database" decision is a single connection URL (see `session.py`), so it already
supports SQLite, PostgreSQL, and MySQL/MariaDB without any code changes. A genuinely
different technology (a document store, a hosted API) would be a new package next to
`sqlalchemy_backend/`.

## Multi-user by design

Every entity carries a `user_id` (or hangs off something that does — e.g.
`MealFoodItem` belongs to a `MealLog`, which has one). Repositories that return
collections are always scoped to a user (`list_for_user`), and the smoke test
explicitly verifies that one user's data never leaks into another's query.

## Quick start

```python
from digitwin_data.models import User, new_id
from digitwin_data.sqlalchemy_backend import make_engine, init_db, make_session_factory, SqlAlchemyUserRepository

engine = make_engine("sqlite:///digitwin.db")  # or a postgresql+psycopg2://... / mysql+pymysql://... URL
init_db(engine)
sessions = make_session_factory(engine)

users = SqlAlchemyUserRepository(sessions)
alice = users.create(User(id=new_id(), display_name="Alice"))
```

Run the full round-trip test (in-memory SQLite, every repository, multi-user isolation
checks) with:

```
cd agents && python3 tests/smoke_test_data_layer.py
```

## What this does NOT do yet

- **No food recognition.** `MealLog.media_path` stores a photo/video reference, but
  nothing identifies what's in it. `recognition_status` exists as a field precisely so
  a future recognition step (which model/API is not decided) has somewhere to write its
  state without a schema change — today it's always `not_requested`, and `food_items`
  must be entered by hand.
- **No digestion-timing or body-age formulas.** The tables/models exist
  (`DigestionSimulationResult`, `BodyAgeScore`) so agent logic has somewhere to persist
  results once it exists, but nothing computes real values yet — that's blocked on the
  Physiology agent having cited reference data (see
  `digitwin_agents/physiology_agent.py`).
- **No auth.** `User` is an identity record, not an authentication system — logging in,
  sessions, tokens, etc. are all unbuilt.
- **No migrations tooling.** `init_db()` does `create_all`, which is fine for a fresh
  database but won't evolve an existing one's schema. Add Alembic (or equivalent) before
  this needs to survive a real schema change against real data.
