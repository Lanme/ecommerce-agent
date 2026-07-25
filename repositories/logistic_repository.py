from typing import Optional

from database.sqlite import get_connection


class LogisticRepository:


    def get_logistic_by_order_id(
        self,
        order_id: str
    ) -> Optional[dict]:
        """按订单查物流
        """
        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            SELECT *
            FROM logistics
            WHERE order_id = ?
            """,
            (order_id,)
        )


        row = cursor.fetchone()

        conn.close()


        if row is None:
            return None


        return dict(row)


    def get_logistic_by_tracking_number(
        self,
        tracking_number: str
    ) -> Optional[dict]:
        """
        按快递单号查
        """    
        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            SELECT *
            FROM logistics
            WHERE tracking_number = ?
            """,
            (tracking_number,)
        )


        row = cursor.fetchone()

        conn.close()


        if row is None:
            return None


        return dict(row)


    def update_logistic_status(
        self,
        order_id: str,
        status: str,
        location: str | None = None,
    ) -> bool:
        """
        更新物流状态（预留拦截等场景）
        """
        conn = get_connection()
        cursor = conn.cursor()

        if location is not None:

            cursor.execute(
                """
                UPDATE logistics
                SET status = ?,
                    location = ?,
                    updated_at = datetime('now')
                WHERE order_id = ?
                """,
                (
                    status,
                    location,
                    order_id,
                )
            )

        else:

            cursor.execute(
                """
                UPDATE logistics
                SET status = ?,
                    updated_at = datetime('now')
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


    def get_latest_logistic_by_user(
        self,
        user_id: str
    ) -> Optional[dict]:
        """
        按用户最近一笔订单查物流（JOIN orders）
        """
        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            SELECT l.*
            FROM logistics AS l
            JOIN orders AS o
                ON l.order_id = o.order_id
            WHERE o.user_id = ?
            ORDER BY o.created_at DESC
            LIMIT 1
            """,
            (user_id,)
        )


        row = cursor.fetchone()

        conn.close()


        if row is None:
            return None


        return dict(row)
