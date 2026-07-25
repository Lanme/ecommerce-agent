import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

##上面不能更改
import streamlit as st
from services.refund_service import RefundService


st.set_page_config(
    page_title="客服人工后台",
    layout="wide",
)


refund_service = RefundService()


st.sidebar.title("客服人工后台")
page = st.sidebar.radio(
    "功能页面",
    [
        "退款审核",
        "人工工单",
    ],
)


def render_refund_review_page() -> None:

    st.title("退款审核")

    refunds = refund_service.list_pending_refunds()

    left, right = st.columns([1, 2])

    with left:

        st.subheader("待审核退款")

        if len(refunds) == 0:

            st.info("暂无退款申请")
            selected = None

        else:

            refund_ids = [
                row["refund_id"]
                for row in refunds
            ]

            selected = st.radio(
                "退款申请",
                refund_ids,
                key="refund_review_radio",
            )

    with right:

        if not selected:
            return

        refund = next(
            r
            for r in refunds
            if r["refund_id"] == selected
        )

        st.subheader("退款详情")

        st.write("退款ID：", refund["refund_id"])
        st.write("订单ID：", refund["order_id"])
        st.write("物流状态：", refund["logistic_status"])
        st.write("退款原因：", refund["reason"])

        if refund.get("tracking_number"):
            st.write(
                "快递单号：",
                refund["tracking_number"],
            )

        if refund.get("refund_type"):
            st.write(
                "退款类型：",
                refund["refund_type"],
            )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "审核通过",
                key=f"approve_{refund['refund_id']}",
            ):

                result = refund_service.approve_refund(
                    refund["refund_id"]
                )

                if result.get("ticket"):
                    st.success(
                        f"退款审核通过：{result['refund_id']}，"
                        f"已创建物流拦截工单：{result['ticket']['ticket_id']}"
                    )
                else:
                    st.success(
                        f"退款审核通过：{result['refund_id']}，"
                        f"类型为仅退款，无需物流拦截"
                    )
                st.rerun()

        with col2:

            if st.button(
                "审核拒绝",
                key=f"reject_{refund['refund_id']}",
            ):

                result = refund_service.reject_refund(
                    refund["refund_id"]
                )

                st.warning(
                    f"退款审核拒绝：{result['refund_id']}"
                )
                st.rerun()


def render_intercept_ticket_page() -> None:

    st.title("人工工单（物流拦截）")

    tickets = refund_service.list_pending_intercept_tickets()

    left, right = st.columns([1, 2])

    with left:

        st.subheader("待处理工单")

        if len(tickets) == 0:

            st.info("暂无物流拦截工单")
            selected = None

        else:

            ticket_ids = [
                row["ticket_id"]
                for row in tickets
            ]

            selected = st.radio(
                "物流拦截工单",
                ticket_ids,
                key="intercept_ticket_radio",
            )

    with right:

        if not selected:
            return

        ticket = next(
            t
            for t in tickets
            if t["ticket_id"] == selected
        )

        st.subheader("工单详情")

        st.write("工单ID：", ticket["ticket_id"])
        st.write("订单ID：", ticket["order_id"])
        st.write("退款ID：", ticket.get("refund_id"))
        st.write("物流状态：", ticket.get("logistic_status"))
        st.write("退款状态：", ticket.get("refund_status"))
        st.write("退款原因：", ticket.get("refund_reason"))
        st.write("工单说明：", ticket.get("description"))

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "成功拦截物流",
                key=f"intercept_ok_{ticket['ticket_id']}",
            ):

                result = refund_service.confirm_intercept_success(
                    ticket["ticket_id"]
                )

                st.success(
                    f"已确认拦截成功，退款状态更新为："
                    f"{result['refund_status']}"
                )
                st.rerun()

        with col2:

            if st.button(
                "等待用户寄回",
                key=f"wait_return_{ticket['ticket_id']}",
            ):

                result = refund_service.confirm_wait_return(
                    ticket["ticket_id"]
                )

                st.info(
                    f"已确认等待用户寄回，退款状态更新为："
                    f"{result['refund_status']}"
                )
                st.rerun()


if page == "退款审核":
    render_refund_review_page()
else:
    render_intercept_ticket_page()
