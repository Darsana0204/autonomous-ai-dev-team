
import sqlite3

db_path = "generated/ecommerce.db"

connection = sqlite3.connect(db_path)
cursor = connection.cursor()

print("\n===== ORDERS TABLE STRUCTURE =====")

cursor.execute("""
    SELECT sql
    FROM sqlite_master
    WHERE type='table' AND name='orders'
""")

print(cursor.fetchone())

print("\n===== ORDERS TABLE COLUMNS =====")

cursor.execute("PRAGMA table_info(orders)")

for column in cursor.fetchall():
    print(column)

connection.close()
