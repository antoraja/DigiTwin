# BodyTwin — full product vision

This document records the long-term vision so it lives in the repo, not just in chat
history. **Only Phase 1 (body scanning) is implemented today** — see
[`phase1-status.md`](phase1-status.md) for current state.

## What the app eventually does

A Meta Quest 3 app that:

1. Scans a user's body (Phase 1 — this repo, in progress).
2. Reconstructs a mesh from the scan and rigs a parametric 3D avatar (Phase 2).
3. Visualizes internal organs, driven by the user's real health-report data — blood work,
   vitals (Phase 3).
4. Updates the avatar over time based on workout logs and periodic re-scans (Phase 4).
5. Simulates food digestion timing — **educational, not medical** — and computes a
   composite "body age" score (Phase 5).

## Multi-agent backend (not implemented — skeleton only)

Long-term, a small set of agents share structured JSON via a common message envelope
(see `agents/schemas/agent_message_envelope.schema.json`):

- **Orchestrator agent** — routes data between the other agents, holds per-user session
  state. Nothing else talks to the outside world directly.
- **Health Interpreter agent** — reads a user's *existing* health report data and maps it
  to organ-visualization parameters. **Explicitly not a diagnostic tool.** It never
  produces risk scores, flags, or clinical language — it only translates values the
  report already contains into visual/explainable parameters. A doctor, not this agent,
  interprets what a lab value means for the user's health.
- **Nutrition Analyst agent** — analyzes food/diet input, drives the digestion
  simulation's timing.
- **Science/Physiology agent** — holds ground-truth reference data: digestion transit
  times, body-age formulas, anatomy references. The single source of truth the other
  agents cite rather than re-deriving.
- **Tech/Render agent** — takes structured JSON from the other agents and drives the
  Unity 3D visualization (organ appearance, avatar state, digestion animation).

## Known open questions (deliberately unresolved for now)

- Real health-report input format (PDF? CSV? a specific lab provider's export?) — not
  chosen yet. `agents/schemas/health_report.schema.json` is a placeholder shape only.
- Body-age formula and digestion transit-time reference values — need a cited source
  before the Physiology agent can hold real data instead of stub constants.
- How agents actually communicate at runtime (in-process calls vs. local services vs.
  a message queue) — not decided. The schemas are transport-agnostic on purpose.
