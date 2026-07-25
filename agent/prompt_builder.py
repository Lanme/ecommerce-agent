from agent.state import RefundState


def build_state_prompt(
    state: RefundState,
) -> str:

    return f"""
【当前已知退款信息】

订单号：
{state.order_id}
退款原因：
{state.refund_reason}
退款方式：
{state.refund_type}
订单状态：
{state.order_status}
物流状态：
{state.logistics_status}

=======================
请遵循以下规则：
1.
不要重复询问已经确认的信息。
2.
只有缺失的信息才询问。
例如：
退款原因已有，
则不得再次询问退款原因。
退款方式为空，
才询问：
仅退款
还是
退货退款。
如果信息已经足够，
请直接调用工具。
"""