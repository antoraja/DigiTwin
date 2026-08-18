# DigiTwin agents + data layer

This folder has two halves at very different stages of doneness:

- **`src/digitwin_data/`** — the multi-user data layer. **Functional and tested**
  (see `tests/smoke_test_data_layer.py`). Domain models + repository interfaces are
  tech-agnostic; a SQLAlchemy backend (works with SQLite/Postgres/MySQL via connection
  string alone) is the concrete implementation today. See its own
  [`README.md`](src/digitwin_data/README.md) for the pattern and how to swap backends.
- **`src/digitwin_agents/`** — scaffolding for the multi-agent backend described in
  [`../docs/architecture-vision.md`](../docs/architecture-vision.md). **No agent logic
  is implemented.** Every `handle_message` raises `NotImplementedError`.

## Layout

```
schemas/    JSON Schema (2020-12) contracts — now include user_id on every entity
            (multi-user from the start) and a MealLog shape covering photo/video
            food logging (agents/schemas/nutrition_input.schema.json).
src/digitwin_data/
    models.py, repositories.py         Tech-agnostic contract — implemented
    sqlalchemy_backend/                 Concrete implementation — implemented
src/digitwin_agents/
    base_agent.py               Agent ABC + AgentMessage envelope
    orchestrator_agent.py       Stub — routes messages, holds session state
    health_interpreter_agent.py Stub — NOT a diagnostic tool, see class docstring
    nutrition_analyst_agent.py  Stub — diet input -> digestion simulation driver
    physiology_agent.py         Stub — ground-truth reference data holder
    render_agent.py             Stub — structured JSON -> Unity visualization
tests/
    smoke_test_data_layer.py    Exercises every digitwin_data repository against
                                 an in-memory SQLite DB, including multi-user isolation
```

## Why Python

The downstream processing pipeline (Nerfstudio, any future ML for organ mapping or
nutrition parsing) is Python-based, so both the data layer and agents are Python.

## Message envelope

All agents talk to each other. `AgentMessage` (`base_agent.py`) is the whole
python-side contract; `schemas/agent_message_envelope.schema.json` is the JSON-over-the-wire
version of the same shape, for whenever agents stop being in-process Python objects
calling each other directly.

## Known gaps (see docs/phase1-status.md for full detail)

- `health_report.schema.json` is still a **placeholder shape** — no real health-report
  export format has been provided yet. Don't build the Health Interpreter agent's real
  logic against it without confirming the actual format first.
- `physiology_agent.py` will need cited reference values (digestion transit times,
  body-age formula) before it's more than a stub — none have been chosen yet.
- **No food recognition model.** `MealLog` can store an uploaded photo/video reference
  and has a `recognition_status` field for it, but nothing identifies food from media
  yet — food items are manually entered until that exists. See
  `src/digitwin_data/README.md`.
- **No auth, no migrations tooling** — see `src/digitwin_data/README.md`'s "what this
  does NOT do yet" section.

## Setup

```
cd agents
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
python3 tests/smoke_test_data_layer.py   # should print PASS
```
