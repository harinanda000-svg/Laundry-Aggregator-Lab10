import sqlite3

conn = sqlite3.connect("laundry.db")
cursor = conn.cursor()

print("Database connected successfully!")

cursor.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
)

tables = cursor.fetchall()

print("Available tables:", tables)

cursor.close()
conn.close()

print("Database connection closed!")