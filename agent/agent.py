from __future__ import annotations

import json

from agent.state import ConversationState
from agent.extractor import update_conversation_state
from agent.prompt_builder import build_state_prompt

from schemas.message import Message, Role
from schemas.tool import ToolCall

from llm.base import BaseLLM
from tools.registry import ToolRegistry
from .session import ChatSession


class Agent:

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
        self.state = ConversationState()

    async def chat(
        self,
        session: ChatSession,
        user_input: str,
    ) -> str:

        # 1. 从用户输入中提取信息更新状态
        update_conversation_state(
            self.state,
            user_input,
        )

        user_msg = Message(
            role=Role.USER,
            content=user_input,
        )

        await session.add_message(user_msg)
        # 将用户消息存入长期历史
        self.state.add_message(user_msg)

        # --------------------------------------------------------
        # 核心修改点：构建本次对话轮次（Turn）的临时消息列表
        # --------------------------------------------------------
        current_turn_messages = [
            Message(
                role=Role.SYSTEM,
                content=self.system_prompt,
            ),
            Message(
                role=Role.SYSTEM,
                content=build_state_prompt(self.state),
            ),
        ]
        # 引入之前的历史对话 (仅包含 USER 和最终的 ASSISTANT)
        current_turn_messages.extend(list(self.state.chat_history))

        # 2. Tool Loop
        for _ in range(self.MAX_TOOL_ROUNDS):

            print("LLM输入：")
            print(current_turn_messages)

            response = await self.llm.chat(
                messages=current_turn_messages,
                tools=self.tool_registry.definitions(),
            )

            print("LLM输出：")
            print(response)

            # -----------------------------------
            # 分支 A: 模型不需要调用 Tool，输出最终文本
            # -----------------------------------
            if not response.tool_calls:

                assistant_msg = Message(
                    role=Role.ASSISTANT,
                    content=response.content,
                )

                await session.add_message(assistant_msg)
                # 只有最终的文本回复才放入长期 chat_history
                self.state.add_message(assistant_msg)

                print("\n========== ConversationState ==========")
                print(self.state)
                print("=======================================\n")

                return response.content

            # -----------------------------------
            # 分支 B: 模型发起了 Tool Call
            # -----------------------------------
            
            # 1) 构造带有 tool_calls 的 ASSISTANT 消息
            assistant_tool_msg = Message(
                role=Role.ASSISTANT,
                content=response.content,
                tool_calls=response.tool_calls,
            )
            await session.add_message(assistant_tool_msg)
            
            # 【关键修补】：将带有 tool_calls 的 ASSISTANT 消息追加到当前轮次消息中
            current_turn_messages.append(assistant_tool_msg)

            # 2) 执行 Tool 并拿到 Tool 消息列表
            tool_msgs = await self._execute_tool_calls(
                session,
                response.tool_calls,
            )

            # 【关键修补】：将 ROLE.TOOL 的消息紧接着追加到当前轮次消息中
            current_turn_messages.extend(tool_msgs)

        raise RuntimeError("Tool calling exceeded maximum rounds.")

    async def _execute_tool_calls(
        self,
        session: ChatSession,
        tool_calls: list[ToolCall],
    ) -> list[Message]:
        
        tool_msgs = []

        for tool_call in tool_calls:

            tool = self.tool_registry.get(tool_call.name)

            result = await tool.execute(**tool_call.arguments)

            # --------------------------------------------------------
            # 🛡️ 增加防御性判断：仅在工具执行成功且包含必要字段时更新状态
            # --------------------------------------------------------
            if result.success and isinstance(result.data, dict):

                if tool_call.name == "get_order":
                    # 使用 .get() 避免 KeyError
                    order_id = result.data.get("order_id")
                    if order_id:
                        order = self.state.get_order(order_id)
                        order.order_status = result.data.get("order_status")
                        self.state.last_tool_result = result.data

                elif tool_call.name == "get_logistics":
                    order_id = result.data.get("order_id")
                    if order_id:
                        order = self.state.get_order(order_id)
                        order.logistics_status = result.data.get("status")
                        self.state.last_tool_result = result.data

                elif tool_call.name == "submit_refund_request":
                    refund = result.data.get("refund")
                    ticket = result.data.get("ticket")
                    order = self.state.current()
                    if order and refund and ticket:
                        order.refund_id = refund.get("refund_id")
                        order.ticket_id = ticket.get("ticket_id")
                        self.state.last_tool_result = result.data

            # 构建 Tool 回复消息
            tool_msg = Message(
                role=Role.TOOL,
                tool_call_id=tool_call.id,
                content=json.dumps(
                    result.data if isinstance(result.data, dict) else {"error": str(result.data)},
                    ensure_ascii=False,
                ),
            )

            await session.add_message(tool_msg)
            tool_msgs.append(tool_msg)

        # 返回生成的 Tool 消息列表，供外部临时拼接
        return tool_msgs