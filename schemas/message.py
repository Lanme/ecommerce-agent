"""Message-related schema definitions."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

from schemas.tool import ToolCall


class Role(str, Enum):
    """Enumeration of message roles in a conversation."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class Message(BaseModel):
    """A single chat message exchanged between the user, assistant, or tools."""

    role: Role = Field(description="Role of the message sender.")
    # content: str = Field(description="Textual content of the message.")
    content: str | None = Field(
    default=None,
    description="Textual content of the message."
)
    tool_calls: Optional[list[ToolCall]] = Field(
        default=None,
        description="Tool calls requested by the assistant, if any.",
    )
    tool_call_id: Optional[str] = Field(
        default=None,
        description="Identifier of the tool call this message responds to, if any.",
    )
