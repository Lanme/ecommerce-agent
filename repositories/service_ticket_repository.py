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
        description: str,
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
                description,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ticket_id,
                ticket_type,
                related_id,
                order_id,
                "待处理",
                description,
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
        self
    ) -> list[dict]:
        """
        查询所有等待人工处理的工单
        """

        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            SELECT *
            FROM service_tickets
            WHERE status = ?
            """,
            ("待处理",)
        )


        rows = cursor.fetchall()

        conn.close()


        return [
            dict(row)
            for row in rows
        ]



    def update_status(
        self,
        refund_id: str,
        status: str,
    ) -> bool:
        """
        更新工单状态
        """

        conn = get_connection()

        cursor = conn.cursor()


        cursor.execute(
            """
            UPDATE service_tickets
            SET status = ?
            WHERE related_id = ?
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