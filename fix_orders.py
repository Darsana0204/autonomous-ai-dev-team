
import sqlite3

db = sqlite3.connect("generated/ecommerce.db")

try:
    db.execute("PRAGMA foreign_keys=OFF")

    # Remove the obsolete column
    db.execute("""
        ALTER TABLE orders
        DROP COLUMN total_price
    """)

    db.commit()
    print("Successfully removed old total_price column.")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
