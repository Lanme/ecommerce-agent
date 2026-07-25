from repositories.order_repository import OrderRepository

repo = OrderRepository()

repo.update_order_status(
    "order_1",
    "refund_pending"
)

print(
    repo.get_order_by_id(
        "order_1"
    )
)