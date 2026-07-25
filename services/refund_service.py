import uuid

from repositories.refund_repository import RefundRepository
from repositories.order_repository import OrderRepository
from repositories.service_ticket_repository import ServiceTicketRepository
from repositories.logistic_repository import LogisticRepository


class RefundService:

    def __init__(self):

        self.refund_repo = RefundRepository()
        self.order_repo = OrderRepository()
        self.ticket_repo = ServiceTicketRepository()
        self.logistic_repo = LogisticRepository()


    def list_pending_refunds(self) -> list[dict]:
        """待审核退款列表，附带物流状态。"""

        refunds = self.refund_repo.get_pending_reviews("待审核")

        result: list[dict] = []

        for refund in refunds:

            logistic = self.logistic_repo.get_logistic_by_order_id(
                refund["order_id"]
            )

            item = dict(refund)
            item["logistic_status"] = (
                logistic["status"]
                if logistic
                else "暂无物流信息"
            )
            item["tracking_number"] = (
                logistic["tracking_number"]
                if logistic
                else None
            )
            item["logistic_company"] = (
                logistic["company"]
                if logistic
                else None
            )
            result.append(item)

        return result


    def list_pending_intercept_tickets(self) -> list[dict]:
        """待处理的物流拦截工单列表。"""

        tickets = self.ticket_repo.get_pending_tickets(
            ticket_type="物流拦截"
        )

        result: list[dict] = []

        for ticket in tickets:

            item = dict(ticket)

            logistic = self.logistic_repo.get_logistic_by_order_id(
                ticket["order_id"]
            )
            item["logistic_status"] = (
                logistic["status"]
                if logistic
                else "暂无物流信息"
            )

            refund = None
            if ticket.get("related_id"):
                refund = self.refund_repo.get_refund_by_id(
                    ticket["related_id"]
                )
            item["refund_id"] = (
                refund["refund_id"]
                if refund
                else ticket.get("related_id")
            )
            item["refund_status"] = (
                refund["status"]
                if refund
                else None
            )
            item["refund_reason"] = (
                refund["reason"]
                if refund
                else None
            )

            result.append(item)

        return result


    def approve_refund(
        self,
        refund_id: str
    ) -> dict:

        refund = self.refund_repo.get_refund_by_id(
            refund_id
        )

        if refund is None:
            raise Exception(
                "退款申请不存在"
            )

        # 1. 更新退款状态
        self.refund_repo.update_status(
            refund_id,
            "审核通过"
        )

        # 2. 更新订单状态
        self.order_repo.update_order_status(
            refund["order_id"],
            "退款中"
        )

        # 3. 完成退款审核工单
        self.ticket_repo.update_status(
            refund_id,
            "已完成",
            ticket_type="退款审核",
        )

        # 4. 仅「退货退款」才创建物流拦截工单；「仅退款」无需拦截
        ticket_result = None

        if refund.get("refund_type") == "退货退款":

            ticket_id = (
                "ticket_"
                +
                uuid.uuid4().hex[:8]
            )

            ticket_result = self.ticket_repo.create_ticket(
                ticket_id=ticket_id,
                ticket_type="物流拦截",
                related_id=refund_id,
                order_id=refund["order_id"],
                description=f"物流拦截：退款 {refund_id}",
            )

        return {
            "refund_id": refund_id,
            "status": "审核通过",
            "refund_type": refund.get("refund_type"),
            "ticket": ticket_result,
        }


    def reject_refund(
        self,
        refund_id: str
    ) -> dict:

        refund = self.refund_repo.get_refund_by_id(
            refund_id
        )

        if refund is None:
            raise Exception(
                "退款申请不存在"
            )

        self.refund_repo.update_status(
            refund_id,
            "审核拒绝"
        )

        self.ticket_repo.update_status(
            refund_id,
            "已完成",
            ticket_type="退款审核",
        )

        return {
            "refund_id": refund_id,
            "status": "审核拒绝",
        }


    def confirm_intercept_success(
        self,
        ticket_id: str
    ) -> dict:
        """客服确认已成功拦截物流。"""

        ticket = self.ticket_repo.get_ticket_by_id(
            ticket_id
        )

        if ticket is None:
            raise Exception(
                "工单不存在"
            )

        refund_id = ticket["related_id"]
        order_id = ticket["order_id"]

        self.logistic_repo.update_logistic_status(
            order_id,
            "已拦截",
        )

        self.refund_repo.update_status(
            refund_id,
            "等待买家寄回",
        )

        self.ticket_repo.update_status_by_ticket_id(
            ticket_id,
            "已完成",
        )

        return {
            "ticket_id": ticket_id,
            "refund_id": refund_id,
            "refund_status": "等待买家寄回",
            "logistic_status": "已拦截",
        }


    def confirm_wait_return(
        self,
        ticket_id: str
    ) -> dict:
        """客服确认无需拦截 / 等待用户寄回。"""

        ticket = self.ticket_repo.get_ticket_by_id(
            ticket_id
        )

        if ticket is None:
            raise Exception(
                "工单不存在"
            )

        refund_id = ticket["related_id"]

        self.refund_repo.update_status(
            refund_id,
            "等待买家寄回",
        )

        self.ticket_repo.update_status_by_ticket_id(
            ticket_id,
            "已完成",
        )

        return {
            "ticket_id": ticket_id,
            "refund_id": refund_id,
            "refund_status": "等待买家寄回",
        }
