# agent/extractor.py

import re

from agent.state import ConversationState

# 后期可替换成 LLM Extractor

REASON_KEYWORDS = [
    "太贵",
    "买多了",
    "买其他",
    "不喜欢",
    "尺寸",
    "颜色",
    "七天无理由",
    "质量",
    "坏了",
]


def update_conversation_state(
    state: ConversationState,
    text: str,
):
    """
    从用户输入抽取信息，更新 ConversationState
    """

    # ----------------------------
    # order_id（支持多个）
    # ----------------------------

    order_ids = re.findall(
        r"order[_ ]?\d+",
        text,
        flags=re.IGNORECASE,
    )

    for order_id in order_ids:

        order_id = order_id.replace(" ", "_")

        state.get_order(order_id)

    # ----------------------------
    # refund_type
    # ----------------------------

    refund_type = None

    if "仅退款" in text:

        refund_type = "仅退款"

    elif "退货退款" in text:

        refund_type = "退货退款"

    # ----------------------------
    # refund_reason
    # ----------------------------

    refund_reason = None

    for keyword in REASON_KEYWORDS:

        if keyword in text:

            refund_reason = text
            break

    # ----------------------------
    # 更新所有订单
    # ----------------------------

    if order_ids:

        for order_id in order_ids:

            order = state.get_order(order_id)

            if refund_type:

                order.refund_type = refund_type

            if refund_reason:

                order.refund_reason = refund_reason

    # ----------------------------
    # 如果没有order_id
    # 默认更新最近操作订单
    # ----------------------------

    elif state.current_order_id:

        order = state.get_order(
            state.current_order_id
        )

        if refund_type:

            order.refund_type = refund_type

        if refund_reason:

            order.refund_reason = refund_reason