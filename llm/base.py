"""Abstract base types for LLM providers."""

from abc import ABC, abstractmethod
from typing import Optional

from schemas.message import Message
from schemas.tool import LLMResponse, ToolDefinition


class BaseLLM(ABC):
    """Abstract interface for chat-completion LLM providers."""

    @abstractmethod
    async def chat(
        self,
        messages: list[Message],
        tools: Optional[list[ToolDefinition]] = None,
    ) -> LLMResponse:
        """Send a chat completion request.

        Args:
            messages: Conversation messages in the internal schema format.
            tools: Optional tool definitions for function calling.

        Returns:
            Normalized LLM response.
        """
