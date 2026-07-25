from datetime import datetime, timedelta
import random

from database.sqlite import get_connection


def seed_users(cursor):

    users = [
        (
            f"user_{i}",
            f"用户{i}",
            f"138000000{i:03d}",
            datetime.now().isoformat()
        )
        for i in range(1, 21)
    ]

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
        users
    )


def seed_orders(cursor):

    products = [
        "无线耳机",
        "机械键盘",
        "智能手表",
        "手机支架",
        "蓝牙音箱"
    ]


    order_statuses = [
        "待付款",
        "已支付",
        "运输中",
        "已完成"
    ]


    orders = []


    for i in range(1,21):

        free_shipping = random.choice(
            [0,1]
        )

        shipping_fee = (
            0
            if free_shipping
            else random.choice(
                [8,12,15,20]
            )
        )


        orders.append(
            (
                f"order_{i}",

                f"user_{random.randint(1,20)}",

                random.choice(products),

                random.randint(50,1000),

                shipping_fee,

                free_shipping,

                random.choice(order_statuses),

                (
                    datetime.now()
                    -
                    timedelta(
                        days=random.randint(1,30)
                    )
                ).isoformat()
            )
        )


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
        orders
    )

def seed_logistics(cursor):

    companies = [
        "顺丰",
        "中通",
        "圆通"
    ]

    status = [
        "运输中",
        "派送中",
        "已签收"
    ]

    locations = [
        "广州转运中心",
        "深圳仓库",
        "北京分拨中心"
    ]


    logistics=[]

    for i in range(1,21):

        logistics.append(
            (
                f"order_{i}",
                random.choice(companies),
                f"SF{100000+i}",
                random.choice(status),
                random.choice(locations),
                datetime.now().isoformat()
            )
        )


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
        logistics
    )


def main():

    conn = get_connection()

    cursor = conn.cursor()


    # 清空旧数据
    cursor.execute(
        "DELETE FROM logistics"
    )

    cursor.execute(
        "DELETE FROM orders"
    )

    cursor.execute(
        "DELETE FROM users"
    )

    seed_users(cursor)

    seed_orders(cursor)

    seed_logistics(cursor)


    conn.commit()

    conn.close()


if __name__ == "__main__":
    main()