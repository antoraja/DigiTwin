"""Tech-agnostic data layer for DigiTwin: domain models + repository interfaces.

Nothing in this package (except sqlalchemy_backend/) depends on a specific database.
Agent/application code should import from `digitwin_data.models` and
`digitwin_data.repositories` only, and receive a concrete repository implementation
(e.g. from `digitwin_data.sqlalchemy_backend`) via dependency injection rather than
importing a backend directly. This is what makes swapping SQLite -> Postgres -> a
non-SQL store later a matter of writing one new module, not rewriting agent logic.
"""
