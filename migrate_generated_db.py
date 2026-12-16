
import sqlite3

DB_PATH = "generated/ecommerce.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# Check whether the email column already exists.
cursor.execute("PRAGMA table_info(users)")
columns = [row[1] for row in cursor.fetchall()]

if "email" not in columns:
    print("Adding missing email column...")
    cursor.execute("ALTER TABLE users ADD COLUMN email VARCHAR")

# Give existing users unique placeholder emails.
cursor.execute("""
    UPDATE users
    SET email = username || '@legacy.local'
    WHERE email IS NULL OR email = ''
""")

connection.commit()

# Add a unique index for email addresses.
cursor.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS
    ix_users_email_migration
    ON users(email)
""")

connection.commit()
connection.close()

print("Database migration completed successfully.")
