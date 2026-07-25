from __future__ import annotations

import json

from schemas.message import Message, Role
from schemas.tool import ToolResult

from llm.base import BaseLLM
from tools.registry import ToolRegistry
from .session import ChatSession


class Agent:
    """
    Agent核心执行器

    负责:
    1. 管理LLM调用
    2. 调用Tool
    3. 维护会话上下文
    """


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


        response = await self.llm.chat(
            messages=session.history,
            tools=self.tool_registry.definitions(),
        )
        print (session.history)
        print (self.tool_registry.definitions())
        print("第一次LLM:", response)
        # 普通回答
        if not response.tool_calls:

            session.add_message(
                Message(
                    role=Role.ASSISTANT,
                    content=response.content,
                    tool_calls=response.tool_calls,
                )
            )

            return response.content

        session.add_message(
            Message(
                role=Role.ASSISTANT,
                content=response.content,
                tool_calls=response.tool_calls, 
            )
        )
        # Tool调用
        for tool_call in response.tool_calls:
            print("开始执行Tool:", tool_call.name)

            tool = self.tool_registry.get(
                tool_call.name
            )


            result: ToolResult = await tool.execute(
                **tool_call.arguments
            )

            print("Tool结果:", result.data)
            session.add_message(
                Message(
                    role=Role.TOOL,
                    tool_call_id=tool_call.id,
                    content=json.dumps(
                        result.data,
                        ensure_ascii=False
                    ),
                )
            )


        # Tool结果再次交给LLM
        print (session.history)
        final_response = await self.llm.chat(
            messages=session.history,
            tools=self.tool_registry.definitions(),
        )

        print("第二次LLM:", final_response)
        session.add_message(
            Message(
                role=Role.ASSISTANT,
                content=final_response.content,
            )
        )


        return final_response.content