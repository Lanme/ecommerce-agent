"""Session-related schema definitions."""

from pydantic import BaseModel, Field

from schemas.message import Message


class Session(BaseModel):
    """Conversation session that tracks identity and message history."""

    session_id: str = Field(description="Unique identifier of the session.")
    user_id: str = Field(description="Identifier of the user owning the session.")
    history: list[Message] = Field(
        default_factory=list,
        description="Ordered list of messages in the session.",
    )
