"""Nutrition Analyst agent — stub.

Long-term: analyzes food/diet input and drives the digestion simulation's timing.
Educational only — never frames output as medical/dietary advice. Not implemented in
Phase 1.
"""

from __future__ import annotations

from .base_agent import Agent, AgentMessage


class NutritionAnalystAgent(Agent):
    name = "nutrition_analyst"

    def handle_message(self, message: AgentMessage) -> AgentMessage:
        raise NotImplementedError("Not implemented in Phase 1.")
