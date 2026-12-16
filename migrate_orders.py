
import sqlite3

DB_PATH = "generated/ecommerce.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# Check existing columns in the orders table
cursor.execute("PRAGMA table_info(orders)")
columns = [row[1] for row in cursor.fetchall()]

print("Existing orders columns:", columns)

if "total_amount" not in columns:
    print("Adding total_amount column...")
    cursor.execute(
        "ALTER TABLE orders ADD COLUMN total_amount FLOAT NOT NULL DEFAULT 0"
    )
    print("total_amount column added successfully.")
else:
    print("total_amount column already exists.")

connection.commit()
connection.close()

print("Orders database migration completed.")

import sqlite3

DB_PATH = "generated/ecommerce.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

cursor.execute("PRAGMA table_info(orders)")
columns = {row[1] for row in cursor.fetchall()}

if not columns:
    raise RuntimeError("The orders table does not exist.")

print("Existing columns:", sorted(columns))

# Add missing columns without deleting existing data.
if "total_amount" not in columns:
    cursor.execute(
        "ALTER TABLE orders ADD COLUMN total_amount FLOAT NOT NULL DEFAULT 0"
    )
    print("Added total_amount")

if "created_at" not in columns:
    cursor.execute(
        "ALTER TABLE orders ADD COLUMN created_at DATETIME"
    )
    print("Added created_at")

connection.commit()

cursor.execute("PRAGMA table_info(orders)")
print("Updated columns:", [row[1] for row in cursor.fetchall()])

connection.close()
print("Migration completed.")

