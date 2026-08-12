# DigiTwin agents (skeleton only)

This is scaffolding for the multi-agent backend described in
[`../docs/architecture-vision.md`](../docs/architecture-vision.md) — folder structure,
interface stubs, and JSON schemas for the data passed between agents. **No agent logic is
implemented.** Every `handle_message` below raises `NotImplementedError`. Do not wire
anything up to this yet; it exists so the shape is agreed on before we fill it in
phase by phase.

## Layout

```
schemas/    JSON Schema (2020-12) contracts for data passed between agents
src/digitwin_agents/
    base_agent.py               Agent ABC + AgentMessage envelope
    orchestrator_agent.py       Stub — routes messages, holds session state
    health_interpreter_agent.py Stub — NOT a diagnostic tool, see class docstring
    nutrition_analyst_agent.py  Stub — diet input -> digestion simulation driver
    physiology_agent.py         Stub — ground-truth reference data holder
    render_agent.py             Stub — structured JSON -> Unity visualization
```

## Why Python

The downstream processing pipeline (Nerfstudio, any future ML for organ mapping or
nutrition parsing) is Python-based, so agents are Python classes rather than
TypeScript. This is a scaffolding choice, not a load-bearing one — nothing here depends
on a specific web framework or transport yet.

## Message envelope

All agents talk to each other. `AgentMessage` (`base_agent.py`) is the whole
python-side contract; `schemas/agent_message_envelope.schema.json` is the JSON-over-the-wire
version of the same shape, for whenever agents stop being in-process Python objects
calling each other directly.

## Known gaps (see docs/phase1-status.md for full detail)

- `health_report.schema.json` is a **placeholder shape** — no real health-report export
  format has been provided yet. Don't build the Health Interpreter agent's real logic
  against it without confirming the actual format first.
- `physiology_agent.py` will need cited reference values (digestion transit times,
  body-age formula) before it's more than a stub — none have been chosen yet.
