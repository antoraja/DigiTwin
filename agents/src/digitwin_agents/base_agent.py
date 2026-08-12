"""Shared envelope and base class for all DigiTwin agents.

Mirrors schemas/agent_message_envelope.schema.json — keep the two in sync if either
changes.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentMessage:
    """Envelope for data passed between DigiTwin agents."""

    message_id: str
    source_agent: str
    target_agent: str
    message_type: str
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: str = ""


class Agent(ABC):
    """Base interface every DigiTwin agent implements.

    Phase 1 scope is body-scan capture only — no subclass here does anything real yet.
    """

    name: str

    @abstractmethod
    def handle_message(self, message: AgentMessage) -> AgentMessage:
        """Process an incoming message and return a response envelope."""
        raise NotImplementedError
