"""Orchestrator agent — stub.

Long-term: routes messages between the other agents and holds per-user session state,
so no other agent talks to the outside world directly. Not implemented in Phase 1.
"""

from __future__ import annotations

from .base_agent import Agent, AgentMessage


class OrchestratorAgent(Agent):
    name = "orchestrator"

    def __init__(self) -> None:
        self._registry: dict[str, Agent] = {}

    def register(self, agent: Agent) -> None:
        self._registry[agent.name] = agent

    def handle_message(self, message: AgentMessage) -> AgentMessage:
        raise NotImplementedError(
            "Orchestrator routing is not implemented — Phase 1 scope is capture only."
        )
