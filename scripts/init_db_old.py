from database.sqlite import get_connection


def init_db():

    conn = get_connection()

    cursor = conn.cursor()


    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE,
            name TEXT,
            phone TEXT,
            created_at TEXT
        )
        """
    )


    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id TEXT UNIQUE,
        user_id TEXT,
        product_name TEXT,
        price REAL,
        shipping_fee REAL DEFAULT 0,
        free_shipping INTEGER DEFAULT 1,
        order_status TEXT,
        created_at TEXT
    )"""
    )


    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS logistics(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT,
            company TEXT,
            tracking_number TEXT,
            status TEXT,
            location TEXT,
            updated_at TEXT
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS refunds (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        refund_id TEXT UNIQUE,
        order_id TEXT,
        reason TEXT,
        refund_type TEXT,
        status TEXT,
        created_at TEXT
    )
        """
    )
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS service_tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticket_id TEXT UNIQUE,
        ticket_type TEXT,
        related_id TEXT,
        order_id TEXT,
        status TEXT,
        description TEXT,
        created_at TEXT
    )
        """
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()