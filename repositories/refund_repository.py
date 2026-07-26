from datetime import datetime
from typing import Optional

from database.sqlite import get_connection


class RefundRepository:

    def create_refund(
        self,
        refund_id: str,
        order_id: str,
        reason: str,
        refund_type: str,
    ) -> dict:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO refunds
            (
                refund_id,
                order_id,
                reason,
                refund_type,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                refund_id,
                order_id,
                reason,
                refund_type,
                "待审核",
                datetime.now().isoformat(),
            ),
        )

        conn.commit()
        conn.close()

        return {
            "refund_id": refund_id,
            "order_id": order_id,
            "reason": reason,
            "refund_type": refund_type,
            "status": "待审核",
        }

    # ==========================================
    # 💡 新增方法 1：根据 order_id 查询最近的一条退款记录
    # ==========================================
    def find_by_order_id(self, order_id: str) -> Optional[dict]:
        """
        查询指定订单是否有退款记录（优先取最新的）
        """
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM refunds
            WHERE order_id = ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (order_id,),
        )

        row = cursor.fetchone()
        conn.close()

        if row is None:
            return None

        return dict(row)

    # ==========================================
    # 💡 新增方法 2：更新已有退款单的类型和原因
    # ==========================================
    def update_refund(
        self,
        refund_id: str,
        reason: str,
        refund_type: str,
    ) -> Optional[dict]:
        """
        更新已有的退款单参数（如退款类型从‘仅退款’改为‘退货退款’）
        """
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE refunds
            SET reason = ?, refund_type = ?
            WHERE refund_id = ?
            """,
            (
                reason,
                refund_type,
                refund_id,
            ),
        )

        conn.commit()
        conn.close()

        # 返回更新后的最新对象
        return self.get_refund_by_id(refund_id)

    def get_refund_by_id(self, refund_id: str) -> Optional[dict]:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM refunds
            WHERE refund_id = ?
            """,
            (refund_id,),
        )

        row = cursor.fetchone()
        conn.close()

        if row is None:
            return None

        return dict(row)

    def update_status(
        self,
        refund_id: str,
        status: str,
    ) -> bool:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE refunds
            SET status = ?
            WHERE refund_id = ?
            """,
            (
                status,
                refund_id,
            ),
        )

        conn.commit()
        updated = cursor.rowcount > 0
        conn.close()

        return updated

    def get_pending_reviews(
        self,
        status: str,
    ) -> list[dict]:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM refunds
            WHERE status = ?
            ORDER BY created_at DESC
            """,
            (status,),
        )

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]