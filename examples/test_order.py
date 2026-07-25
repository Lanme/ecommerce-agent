from repositories.order_repository import OrderRepository


def main():

    repo = OrderRepository()


    order = repo.get_order_by_id(
        "order_1"
    )

    print(order)



if __name__ == "__main__":
    main()