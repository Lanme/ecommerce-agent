import re

from agent.state import RefundState
##后期可用LLM来识别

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


def update_refund_state(
    state: RefundState,
    text: str,
):

    # -----------------------
    # order_id
    # -----------------------

    match = re.search(
        r"order[_ ]?\d+",
        text,
        re.IGNORECASE,
    )

    if match:

        state.order_id = match.group(0)

    # -----------------------
    # refund_type
    # -----------------------

    if "仅退款" in text:

        state.refund_type = "仅退款"

    elif "退货退款" in text:

        state.refund_type = "退货退款"

    # -----------------------
    # refund_reason
    # -----------------------

    for keyword in REASON_KEYWORDS:

        if keyword in text:

            state.refund_reason = text

            break