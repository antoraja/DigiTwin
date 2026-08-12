"""Science/Physiology agent — stub.

Long-term: the single source of truth other agents cite rather than re-deriving —
digestion transit times, body-age formulas, anatomy references. No reference values
have been chosen/cited yet, so this holds no real data. Not implemented in Phase 1.
"""

from __future__ import annotations

from .base_agent import Agent, AgentMessage


class PhysiologyAgent(Agent):
    name = "physiology"

    def handle_message(self, message: AgentMessage) -> AgentMessage:
        raise NotImplementedError(
            "Not implemented in Phase 1 — no cited reference data source has been chosen yet."
        )
