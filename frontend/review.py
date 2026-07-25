import sys
from pathlib import Path

# 获取当前文件 (review.py) 的上一级目录（即项目根目录）
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))
    
import streamlit as st
from services.refund_service import RefundService
from database.sqlite import get_connection


st.set_page_config(
    page_title="退款审核后台",
    layout="wide",
)

st.title("退款审核后台")


conn = get_connection()
refund_service = RefundService()
cursor = conn.cursor()


cursor.execute(
    """
    SELECT *
    FROM refunds
    WHERE status='待审核'
    """
)

refunds = cursor.fetchall()


left, right = st.columns(
    [1,2]
)


with left:

    st.subheader("待审核退款")

    if len(refunds) == 0:

        st.info("暂无退款申请")

    else:

        refund_ids = [
            row["refund_id"]
            for row in refunds
        ]

        selected = st.radio(
            "退款申请",
            refund_ids
        )


with right:

    if len(refunds):

        refund = next(
            r
            for r in refunds
            if r["refund_id"] == selected
        )

        st.subheader("退款详情")

        st.write(
            "退款ID：",
            refund["refund_id"]
        )

        st.write(
            "订单：",
            refund["order_id"]
        )

        st.write(
            "退款原因：",
            refund["reason"]
        )

        st.write(
            "退款类型：",
            refund["refund_type"]
        )

        st.write(
            "状态：",
            refund["status"]
        )


        col1, col2 = st.columns(2)
        with col1:

            if st.button(
                "审核通过"
            ):

                result = refund_service.approve_refund(
                    refund["refund_id"]
                )

                st.success(
                    f"退款审核通过: {result['refund_id']}"
                )

                st.rerun()



        with col2:

            if st.button(
                "审核拒绝"
            ):

                result = refund_service.reject_refund(
                    refund["refund_id"]
                )

                st.warning(
                    f"退款审核拒绝: {result['refund_id']}"
                )

                st.rerun()
conn.close()