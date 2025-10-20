import sqlite3

# Connect to DB
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

# Show tables
print("Tables:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print(cursor.fetchall())

# Show first 10 rows from users (if table exists)
try:
    cursor.execute("SELECT * FROM users LIMIT 10;")
    rows = cursor.fetchall()
    print("\nSample data from 'users':")
    for row in rows:
        print(row)
except Exception as e:
    print("\nError:", e)

conn.close()
