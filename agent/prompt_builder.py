from agent.state import ConversationState


def build_state_prompt(
    state: ConversationState,
) -> str:

    if not state.orders:
        return ""

    lines = [
        "【当前会话状态】",
        "",
        "最近涉及的订单：",
        "",
    ]

    for order in state.orders.values():

        lines.extend(
            [
                f"订单号：{order.order_id}",
                f"退款原因：{order.refund_reason or '未知'}",
                f"退款方式：{order.refund_type or '未知'}",
                f"订单状态：{order.order_status or '未知'}",
                f"物流状态：{order.logistics_status or '未知'}",
                "",
            ]
        )

    if state.current_order_id:

        lines.extend(
            [
                "当前正在处理：",
                state.current_order_id,
                "",
            ]
        )

    lines.extend(
        [
            "规则：",
            "1. 优先使用上面的订单信息。",
            "2. 不要重复询问已经知道的信息。",
            "3. 如果缺失信息，仅询问缺失项。",
            "4. 一个会话可能同时存在多个订单。",
            "5. 当前订单优先指 current_order_id。",
            "6. 如果信息足够，请直接调用Tool。",
        ]
    )

    return "\n".join(lines)