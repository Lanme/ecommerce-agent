from typing import Optional

from database.sqlite import get_connection


class OrderRepository:


    def get_order_by_id(
        self,
        order_id: str
    ) -> Optional[dict]:

        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            SELECT *
            FROM orders
            WHERE order_id = ?
            """,
            (order_id,)
        )


        row = cursor.fetchone()

        conn.close()


        if row is None:
            return None


        return dict(row)

    def update_order_status(
    self,
    order_id: str,
    status: str,
    ) -> bool:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE orders
            SET order_status = ?
            WHERE order_id = ?
            """,
            (
                status,
                order_id,
            )
        )

        conn.commit()

        success = cursor.rowcount > 0

        conn.close()

        return success


    def get_latest_order_by_user(
        self,
        user_id: str
    ) -> Optional[dict]:

        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            SELECT *
            FROM orders
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (user_id,)
        )


        row = cursor.fetchone()

        conn.close()


        if row is None:
            return None


        return dict(row)