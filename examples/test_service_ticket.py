from repositories.service_ticket_repository import ServiceTicketRepository


def main():

    repo = ServiceTicketRepository()


    result = repo.create_ticket(
        ticket_id="ticket_test_001",
        ticket_type="退款审核",
        related_id="refund_test_001",
        order_id="order_001",
        description="用户申请退款，需要人工审核"
    )


    print("创建工单:")
    print(result)


    print("\n待处理工单:")

    tickets = repo.get_pending_tickets()

    for ticket in tickets:
        print(ticket)



    print("\n更新状态:")

    updated = repo.update_status(
        "ticket_test_001",
        "已完成"
    )

    print(updated)



if __name__ == "__main__":
    main()