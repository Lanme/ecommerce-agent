from __future__ import annotations

import json

from schemas.message import Message, Role
from schemas.tool import ToolResult

from llm.base import BaseLLM
from tools.registry import ToolRegistry
from .session import ChatSession
from schemas.tool import ToolCall

class Agent:
    """
    Agent核心执行器

    负责:
    1. 管理LLM调用
    2. 调用Tool
    3. 维护会话上下文
    """

    MAX_TOOL_ROUNDS = 5
    def __init__(
        self,
        llm: BaseLLM,
        tool_registry: ToolRegistry,
        system_prompt: str,
    ):
        self.llm = llm
        self.tool_registry = tool_registry
        self.system_prompt = system_prompt


    async def chat(
        self,
        session: ChatSession,
        user_input: str,
    ) -> str:

        if not session.history:
            session.add_message(
                Message(
                    role=Role.SYSTEM,
                    content=self.system_prompt,
                )
            )

        session.add_message(
            Message(
                role=Role.USER,
                content=user_input,
            )
        )

        for _ in range(self.MAX_TOOL_ROUNDS):
            print("LLM输入:", session.history)
            response = await self.llm.chat(
                messages=session.history,
                tools=self.tool_registry.definitions(),
            )

            print("LLM输出:", response)

            # 没有Tool，结束
            if not response.tool_calls:

                session.add_message(
                    Message(
                        role=Role.ASSISTANT,
                        content=response.content,
                    )
                )

                return response.content


            # 保存Assistant Tool Call
            session.add_message(
                Message(
                    role=Role.ASSISTANT,
                    content=response.content,
                    tool_calls=response.tool_calls,
                )
            )
            await self._execute_tool_calls(
            session,
            response.tool_calls,
            )


        raise RuntimeError("Tool calling exceeded maximum rounds.")
        
    async def _execute_tool_calls(
    self,
    session: ChatSession,
    tool_calls: list[ToolCall],
    ):
        for tool_call in tool_calls:

            tool = self.tool_registry.get(
                tool_call.name
            )

            result = await tool.execute(
                **tool_call.arguments
            )

            session.add_message(
                Message(
                    role=Role.TOOL,
                    tool_call_id=tool_call.id,
                    content=json.dumps(
                        result.data,
                        ensure_ascii=False,
                    ),
                )
            )