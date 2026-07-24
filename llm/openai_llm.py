"""OpenAI Chat Completions LLM client."""

from __future__ import annotations

import json
from typing import Any, Optional

from openai import AsyncOpenAI

from llm.base import BaseLLM
from schemas.message import Message
from schemas.tool import LLMResponse, ToolCall, ToolDefinition


class OpenAILLM(BaseLLM):
    """LLM client backed by the official OpenAI Python SDK."""

    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        """Initialize the OpenAI-compatible chat client.

        Args:
            api_key: API key used to authenticate requests.
            base_url: Base URL of the OpenAI-compatible endpoint.
            model: Model identifier for chat completions.
        """
        self.api_key: str = api_key
        self.base_url: str = base_url
        self.model: str = model
        self._client: AsyncOpenAI = AsyncOpenAI(api_key=api_key, base_url=base_url)

    async def chat(
        self,
        messages: list[Message],
        tools: Optional[list[ToolDefinition]] = None,
    ) -> LLMResponse:
        """Run a chat completion, optionally with function calling.

        Args:
            messages: Conversation messages in the internal schema format.
            tools: Optional tool definitions exposed to the model.

        Returns:
            Normalized ``LLMResponse`` (never the raw OpenAI response object).
        """
        request_messages: list[dict[str, Any]] = [
            self._to_openai_message(message) for message in messages
        ]
        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": request_messages,
        }
        if tools:
            kwargs["tools"] = [self._to_openai_tool(tool) for tool in tools]

        response = await self._client.chat.completions.create(**kwargs)
        # print(type(response))
        # print(response)
        return self._to_llm_response(response)

    def _to_openai_message(self, message: Message) -> dict[str, Any]:
        """Convert an internal ``Message`` to OpenAI chat message format.

        Args:
            message: Internal message model.

        Returns:
            OpenAI-compatible message dictionary.
        """
        payload: dict[str, Any] = {
            "role": message.role.value,
            "content": message.content,
        }
        if message.tool_call_id is not None:
            payload["tool_call_id"] = message.tool_call_id
        if message.tool_calls:
            payload["tool_calls"] = [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.name,
                        "arguments": json.dumps(tool_call.arguments, ensure_ascii=False),
                    },
                }
                for tool_call in message.tool_calls
            ]
        return payload

    def _to_openai_tool(self, tool: ToolDefinition) -> dict[str, Any]:
        """Convert an internal tool definition to OpenAI tools format.

        Args:
            tool: Internal tool definition.

        Returns:
            OpenAI-compatible tool dictionary.
        """
        return {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
            },
        }

    def _to_llm_response(self, response: Any) -> LLMResponse:
        """Convert an OpenAI chat completion response to ``LLMResponse``.

        Args:
            response: Raw OpenAI chat completion response object.

        Returns:
            Normalized LLM response.
        """
        choice_message = response.choices[0].message
        tool_calls: list[ToolCall] = []
        raw_tool_calls = choice_message.tool_calls or []
        for raw_tool_call in raw_tool_calls:
            tool_calls.append(
                ToolCall(
                    id=raw_tool_call.id,
                    name=raw_tool_call.function.name,
                    arguments=self._parse_arguments(raw_tool_call.function.arguments),
                )
            )
        return LLMResponse(content=choice_message.content, tool_calls=tool_calls)

    def _parse_arguments(self, raw_arguments: str | dict[str, Any] | None) -> dict[str, Any]:
        """Parse tool-call arguments from OpenAI into a dictionary.

        Args:
            raw_arguments: JSON string or dictionary of tool arguments.

        Returns:
            Parsed argument dictionary; empty when parsing is not possible.
        """
        if raw_arguments is None:
            return {}
        if isinstance(raw_arguments, dict):
            return raw_arguments
        if not raw_arguments:
            return {}
        try:
            parsed: Any = json.loads(raw_arguments)
        except json.JSONDecodeError:
            return {}
        if isinstance(parsed, dict):
            return parsed
        return {}
