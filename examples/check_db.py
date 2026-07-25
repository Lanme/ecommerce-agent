from database.sqlite import get_connection


conn = get_connection()

cursor = conn.cursor()

# cursor.execute(
#         "DELETE FROM service_tickets"
#     )

# cursor.execute(
#         "DELETE FROM refunds"
#     )
# conn.commit()
cursor.execute(
    "select * from orders"
)

rows = cursor.fetchall()
for row in rows:
    print(dict(row))

conn.close()