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
            )
        )


        conn.commit()
        conn.close()


        return {
            "refund_id": refund_id,
            "status": "待审核"
        }



    def get_refund_by_id(
        self,
        refund_id: str
    ) -> Optional[dict]:

        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            SELECT *
            FROM refunds
            WHERE refund_id = ?
            """,
            (refund_id,)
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
                refund_id
            )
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
            (
                status,
            )
        )


        rows = cursor.fetchall()

        conn.close()


        return [
            dict(row)
            for row in rows
        ]