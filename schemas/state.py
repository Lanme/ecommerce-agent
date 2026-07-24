"""Agent state schema definitions."""

from typing import Any

from pydantic import BaseModel, Field

from schemas.session import Session


class AgentState(BaseModel):
    """Runtime state carried by the agent during a turn."""

    session: Session = Field(description="Active conversation session.")
    current_query: str = Field(description="User query being handled in the current turn.")
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary metadata attached to the current agent state.",
    )
