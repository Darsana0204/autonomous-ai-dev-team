
import sqlite3

DB_PATH = "generated/ecommerce.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

def add_missing_columns(table, required_columns):
    cursor.execute(f"PRAGMA table_info({table})")
    existing = {row[1] for row in cursor.fetchall()}

    if not existing:
        raise RuntimeError(f"Table '{table}' does not exist.")

    for column, definition in required_columns.items():
        if column not in existing:
            print(f"Adding {table}.{column}")
            cursor.execute(
                f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
            )

# Repair orders table
add_missing_columns("orders", {
    "total_amount": "FLOAT NOT NULL DEFAULT 0",
    "status": "VARCHAR DEFAULT 'pending'",
    "created_at": "DATETIME"
})

connection.commit()

# Display final schema
for table in ["users", "products", "cart_items", "orders"]:
    cursor.execute(f"PRAGMA table_info({table})")
    print(f"\n{table}:")
    for column in cursor.fetchall():
        print(" ", column[1], column[2])

connection.close()

print("\nDatabase migration completed.")
