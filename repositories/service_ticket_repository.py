from datetime import datetime
from typing import Optional

from database.sqlite import get_connection


class ServiceTicketRepository:


    def create_ticket(
        self,
        ticket_id: str,
        ticket_type: str,
        related_id: str,
        order_id: str,
    ) -> dict:
        """
        创建人工处理工单
        """

        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            INSERT INTO service_tickets
            (
                ticket_id,
                ticket_type,
                related_id,
                order_id,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                ticket_id,
                ticket_type,
                related_id,
                order_id,
                "待处理",
                datetime.now().isoformat(),
            )
        )


        conn.commit()

        conn.close()


        return {
            "ticket_id": ticket_id,
            "status": "待处理"
        }



    def get_pending_tickets(
        self,
        ticket_type: str | None = None,
    ) -> list[dict]:
        """
        查询等待人工处理的工单，可按类型过滤。
        """

        conn = get_connection()

        cursor = conn.cursor()

        if ticket_type is None:

            cursor.execute(
                """
                SELECT *
                FROM service_tickets
                WHERE status = ?
                ORDER BY created_at DESC
                """,
                ("待处理",)
            )

        else:

            cursor.execute(
                """
                SELECT *
                FROM service_tickets
                WHERE status = ?
                  AND ticket_type = ?
                ORDER BY created_at DESC
                """,
                ("待处理", ticket_type)
            )


        rows = cursor.fetchall()

        conn.close()


        return [
            dict(row)
            for row in rows
        ]


    def get_ticket_by_id(
        self,
        ticket_id: str,
    ) -> Optional[dict]:

        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            SELECT *
            FROM service_tickets
            WHERE ticket_id = ?
            """,
            (ticket_id,)
        )


        row = cursor.fetchone()

        conn.close()


        if row is None:
            return None


        return dict(row)


    def update_status(
        self,
        related_id: str,
        status: str,
        ticket_type: str | None = None,
    ) -> bool:
        """
        按 related_id 更新工单状态，可限定 ticket_type。
        """

        conn = get_connection()

        cursor = conn.cursor()

        if ticket_type is None:

            cursor.execute(
                """
                UPDATE service_tickets
                SET status = ?
                WHERE related_id = ?
                """,
                (
                    status,
                    related_id,
                )
            )

        else:

            cursor.execute(
                """
                UPDATE service_tickets
                SET status = ?
                WHERE related_id = ?
                  AND ticket_type = ?
                """,
                (
                    status,
                    related_id,
                    ticket_type,
                )
            )


        conn.commit()


        updated = cursor.rowcount > 0


        conn.close()


        return updated


    def update_status_by_ticket_id(
        self,
        ticket_id: str,
        status: str,
    ) -> bool:
        """
        按 ticket_id 更新工单状态。
        """

        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            UPDATE service_tickets
            SET status = ?
            WHERE ticket_id = ?
            """,
            (
                status,
                ticket_id,
            )
        )


        conn.commit()


        updated = cursor.rowcount > 0


        conn.close()


        return updated
    def get_ticket_by_related_id(
            self,
            related_id: str,
        ) -> Optional[dict]:
            """
            通过关联业务 ID (如 refund_id) 查询对应的工单记录
            """
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
            """
            SELECT *
            FROM service_tickets
            WHERE related_id = ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
                (related_id,)
            )

            row = cursor.fetchone()
            conn.close()

            if row is None:
                return None

            return dict(row)