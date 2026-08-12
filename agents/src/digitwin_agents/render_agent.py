"""Tech/Render agent — stub.

Long-term: takes structured JSON from the other agents and drives the Unity 3D
visualization (organ appearance, avatar state, digestion animation). Not implemented
in Phase 1 — Phase 1's Unity side only does capture, see unity/BodyTwinCapture/.
"""

from __future__ import annotations

from .base_agent import Agent, AgentMessage


class RenderAgent(Agent):
    name = "render"

    def handle_message(self, message: AgentMessage) -> AgentMessage:
        raise NotImplementedError("Not implemented in Phase 1.")
