"""Health Interpreter agent — stub.

Reads a user's *existing* health-report data (blood work, vitals) and maps it to
organ-visualization parameters.

NOT a diagnostic tool. This agent must never:
  - produce a risk score, flag, or clinical interpretation of a lab value
  - suggest a diagnosis, condition, or course of action
  - use language that could be mistaken for medical advice

It only translates values the report already contains into visual/explainable
parameters (e.g. "this value is within the report's own reference range" -> a
normal-appearance parameter). A licensed clinician, not this agent, interprets what a
lab value means for the user's health. Enforce this framing in every prompt, output
schema, and UI surface that touches this agent's output — not implemented in Phase 1.
"""

from __future__ import annotations

from .base_agent import Agent, AgentMessage


class HealthInterpreterAgent(Agent):
    name = "health_interpreter"

    def handle_message(self, message: AgentMessage) -> AgentMessage:
        raise NotImplementedError(
            "Not implemented in Phase 1 — also blocked on a real health-report format, "
            "see docs/phase1-status.md."
        )
