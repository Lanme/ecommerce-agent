from database.sqlite import get_connection


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # 开启外键约束（注意：在同一个 connection 下有效）
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 删除已存在的表（注意删除顺序，先删有外键引用的子表）
    tables_to_drop = [
        "service_tickets",
        "refunds",
        "logistics",
        "orders",
        "users",
    ]
    for table in tables_to_drop:
        cursor.execute(f"DROP TABLE IF EXISTS {table};")

    # 1. 用户表
    cursor.execute(
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE NOT NULL,
            name TEXT,
            phone TEXT,
            created_at TEXT
        )
        """
    )

    # 2. 订单表
    cursor.execute(
        """
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            user_id TEXT NOT NULL,
            product_name TEXT,
            price REAL,
            shipping_fee REAL DEFAULT 0,
            free_shipping INTEGER DEFAULT 0,
            order_status TEXT CHECK (
                order_status IN ('待付款', '已付款', '退款中', '已完成')
            ),
            created_at TEXT,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        )
        """
    )

    # 3. 物流表
    cursor.execute(
        """
        CREATE TABLE logistics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            company TEXT,
            tracking_number TEXT,
            status TEXT CHECK (
                status IN ('待发货', '已发货', '运输中', '派件中', '已签收', '已拦截')
            ),
            location TEXT,
            updated_at TEXT,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        )
        """
    )

    # 4. 退款表
    cursor.execute(
        """
        CREATE TABLE refunds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            refund_id TEXT UNIQUE NOT NULL,
            order_id TEXT NOT NULL,
            reason TEXT,
            refund_type TEXT CHECK (
                refund_type IN ('仅退款', '退货退款')
            ),
            status TEXT CHECK (
                status IN (
                    '待审核',
                    '审核通过',
                    '审核拒绝',
                    '等待物流拦截',
                    '等待买家寄回',
                    '退款完成',
                    '退款失败'
                )
            ),
            created_at TEXT,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        )
        """
    )

    # 5. 人工工单/任务表 (已修复语法错误)
    cursor.execute(
        """
        CREATE TABLE service_tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id TEXT UNIQUE NOT NULL,
            ticket_type TEXT CHECK (
                ticket_type IN ('退款审核', '物流拦截', '投诉处理', '维修咨询')
            ),
            related_id TEXT,
            order_id TEXT NOT NULL,
            status TEXT CHECK (
                status IN ('待处理', '已完成') -- 👈 移除了末尾的多余逗号
            ),
            description TEXT,
            created_at TEXT,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        )
        """
    )

    conn.commit()
    conn.close()
    print("数据库初始化成功！")


if __name__ == "__main__":
    init_db()