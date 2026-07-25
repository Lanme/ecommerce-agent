from repositories.refund_repository import RefundRepository
from repositories.order_repository import OrderRepository
from repositories.service_ticket_repository import ServiceTicketRepository

class RefundService:


    def __init__(self):

        self.refund_repo = RefundRepository()
        self.order_repo = OrderRepository()
        self.ticket_repo = ServiceTicketRepository()


    def approve_refund(
        self,
        refund_id: str
    ):

        refund = self.refund_repo.get_refund_by_id(
            refund_id
        )


        if refund is None:
            raise Exception(
                "退款申请不存在"
            )


        # 更新退款状态
        self.refund_repo.update_status(
            refund_id,
            "审核通过"
        )

        # 更新订单状态
        self.order_repo.update_order_status(
            refund["order_id"],
            "退款中"
        )
        self.ticket_repo.update_status(
            refund_id,
            "已完成"
        )

        return {
            "refund_id": refund_id,
            "status": "approved"
        }



    def reject_refund(
        self,
        refund_id: str
    ):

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


        return {
            "refund_id": refund_id,
            "status": "rejected"
        }