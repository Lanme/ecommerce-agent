from __future__ import annotations

from collections import OrderedDict, deque
from dataclasses import dataclass, field

from schemas.message import Message, Role

MAX_ACTIVE_ORDERS = 5
MAX_CHAT_HISTORY = 10      # 最近5轮(user+assistant)


@dataclass
class OrderContext:
    """
    单个订单上下文
    """

    order_id: str

    refund_reason: str | None = None

    refund_type: str | None = None

    order_status: str | None = None

    logistics_status: str | None = None

    refund_id: str | None = None

    ticket_id: str | None = None

    last_tool_result: dict | None = None


@dataclass
class ConversationState:
    """
    整个Agent会话状态
    """

    # 当前意图
    intent: str | None = None

    # 当前RAG问题
    rag_question: str | None = None

    # 当前处理订单
    current_order_id: str | None = None

    # 最近5个咨询订单
    orders: OrderedDict[str, OrderContext] = field(
        default_factory=OrderedDict
    )

    # 最近5轮聊天
    chat_history: deque[Message] = field(
        default_factory=lambda: deque(maxlen=MAX_CHAT_HISTORY)
    )

    # 最近一次Tool结果
    last_tool_result: dict | None = None

    # ==============================
    # Order
    # ==============================

    def get_order(
        self,
        order_id: str,
    ) -> OrderContext:

        if order_id not in self.orders:

            if len(self.orders) >= MAX_ACTIVE_ORDERS:
                self.orders.popitem(last=False)

            self.orders[order_id] = OrderContext(
                order_id=order_id
            )

        else:
            # 最近访问移动到最后
            self.orders.move_to_end(order_id)

        self.current_order_id = order_id

        return self.orders[order_id]

    def current(self) -> OrderContext | None:

        if self.current_order_id is None:
            return None

        return self.orders.get(
            self.current_order_id
        )

    def remove_order(
        self,
        order_id: str,
    ):

        if order_id in self.orders:
            del self.orders[order_id]

        if self.current_order_id == order_id:

            self.current_order_id = (
                next(reversed(self.orders))
                if self.orders
                else None
            )

    # ==============================
    # Chat History
    # ==============================

    def add_message(
        self,
        message: Message,
    ):

        # Tool消息不进入上下文
        if message.role == Role.TOOL:
            return

        # 空assistant(tool_call阶段)也不要
        if (
            message.role == Role.ASSISTANT
            and message.content is None
        ):
            return

        self.chat_history.append(message)

    # ==============================
    # Reset
    # ==============================

    def clear(self):

        self.intent = None

        self.rag_question = None

        self.current_order_id = None

        self.last_tool_result = None

        self.orders.clear()

        self.chat_history.clear()