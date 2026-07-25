from datetime import datetime, timedelta
import random

from database.sqlite import get_connection


PRODUCTS = [
    ("无线耳机", 299),
    ("机械键盘", 399),
    ("智能手表", 899),
    ("手机支架", 59),
    ("蓝牙音箱", 499),
]

COMPANIES = [
    "顺丰",
    "中通",
    "圆通",
]

LOCATION_MAP = {
    "待发货": "广州仓",
    "已发货": "广州仓",
    "运输中": "广州转运中心",
    "派件中": "深圳派送站",
    "已签收": "用户已签收",
    "已拦截": "广州物流中心",
}


def seed_users(cursor):

    users = []

    for i in range(1, 21):
        users.append(
            (
                f"user_{i}",
                f"用户{i}",
                f"138000000{i:03d}",
                datetime.now().isoformat(),
            )
        )

    cursor.executemany(
        """
        INSERT INTO users
        (
            user_id,
            name,
            phone,
            created_at
        )
        VALUES (?, ?, ?, ?)
        """,
        users,
    )


def generate_order_data():

    orders = []
    logistics = []

    order_index = 1

    # -------------------------
    # 固定测试数据（方便Agent测试）
    # -------------------------

    fixed_orders = [
        ("user_1", "无线耳机", 299, "已付款", "待发货"),
        ("user_1", "机械键盘", 399, "已付款", "运输中"),
        ("user_2", "蓝牙音箱", 499, "已付款", "派件中"),
        ("user_3", "智能手表", 899, "已完成", "已签收"),
        ("user_4", "手机支架", 59, "已完成", "已签收"),
    ]

    for user_id, product_name, price, order_status, logistics_status in fixed_orders:

        created_at = (
            datetime.now()
            - timedelta(days=random.randint(3, 30))
        )

        updated_at = created_at + timedelta(
            hours=random.randint(6, 48)
        )

        free_shipping = random.choice([0, 1])

        shipping_fee = (
            0
            if free_shipping
            else random.choice([8, 12, 15])
        )

        order_id = f"order_{order_index}"

        orders.append(
            (
                order_id,
                user_id,
                product_name,
                price,
                shipping_fee,
                free_shipping,
                order_status,
                created_at.isoformat(),
            )
        )

        logistics.append(
            (
                order_id,
                random.choice(COMPANIES),
                f"SF{100000 + order_index}",
                logistics_status,
                LOCATION_MAP[logistics_status],
                updated_at.isoformat(),
            )
        )

        order_index += 1

    # -------------------------
    # 随机数据
    # -------------------------

    for user in range(1, 21):

        order_count = random.randint(1, 3)

        for _ in range(order_count):

            if order_index <= 5:
                continue

            product_name, price = random.choice(PRODUCTS)

            order_status = random.choices(
                ["已付款", "已完成"],
                weights=[7, 3],
            )[0]

            if order_status == "已完成":
                logistics_status = "已签收"
            else:
                logistics_status = random.choice(
                    [
                        "待发货",
                        "已发货",
                        "运输中",
                        "派件中",
                    ]
                )

            free_shipping = random.choice([0, 1])

            shipping_fee = (
                0
                if free_shipping
                else random.choice([8, 12, 15])
            )

            created_at = (
                datetime.now()
                - timedelta(days=random.randint(1, 30))
            )

            updated_at = created_at + timedelta(
                hours=random.randint(2, 72)
            )

            order_id = f"order_{order_index}"

            orders.append(
                (
                    order_id,
                    f"user_{user}",
                    product_name,
                    price,
                    shipping_fee,
                    free_shipping,
                    order_status,
                    created_at.isoformat(),
                )
            )

            logistics.append(
                (
                    order_id,
                    random.choice(COMPANIES),
                    f"SF{100000 + order_index}",
                    logistics_status,
                    LOCATION_MAP[logistics_status],
                    updated_at.isoformat(),
                )
            )

            order_index += 1

    return orders, logistics


def insert_orders(cursor, orders):

    cursor.executemany(
        """
        INSERT INTO orders
        (
            order_id,
            user_id,
            product_name,
            price,
            shipping_fee,
            free_shipping,
            order_status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        orders,
    )


def insert_logistics(cursor, logistics):

    cursor.executemany(
        """
        INSERT INTO logistics
        (
            order_id,
            company,
            tracking_number,
            status,
            location,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        logistics,
    )


def main():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("DELETE FROM service_tickets")
    cursor.execute("DELETE FROM refunds")
    cursor.execute("DELETE FROM logistics")
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM users")

    seed_users(cursor)

    orders, logistics = generate_order_data()

    insert_orders(cursor, orders)

    insert_logistics(cursor, logistics)

    conn.commit()

    conn.close()

    print("测试数据生成完成！")


if __name__ == "__main__":
    main()