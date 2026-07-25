from __future__ import annotations

import json
from agent.state import RefundState
from agent.extractor import update_refund_state
from schemas.message import Message, Role
from schemas.tool import ToolResult
from agent.prompt_builder import build_state_prompt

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
        self.refund_state = RefundState()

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

        
        # ① 更新退款状态
        update_refund_state(
            self.refund_state,
            user_input,
        )

        # ② 保存用户消息
        session.add_message(
            Message(
                role=Role.USER,
                content=user_input,
            )
        )
        # print(self.refund_state)

        for _ in range(self.MAX_TOOL_ROUNDS):

            state_prompt = build_state_prompt(
                self.refund_state
            )

            messages = session.history.copy()

            messages.insert(
                1,
                Message(
                    role=Role.SYSTEM,
                    content=state_prompt,
                )
            )
            print("LLM输入:", messages)
            response = await self.llm.chat(
                messages=messages,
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
                print("\n========== Agent State ==========")
                print(self.refund_state)
                print("=================================\n")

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
            # 同步更新 Agent State

            if tool_call.name == "get_order":

                self.refund_state.order_status = result.data.get(
                    "order_status"
                )

            elif tool_call.name == "get_logistics":

                self.refund_state.logistics_status = result.data.get(
                    "status"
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