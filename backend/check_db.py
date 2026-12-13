import sqlite3

conn = sqlite3.connect("event_booking.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
""")

tables = cursor.fetchall()

print("Tables in database:")
for table in tables:
    print(table[0])

conn.close()