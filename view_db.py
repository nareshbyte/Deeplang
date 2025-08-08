import sqlite3

# Connect to the database
conn = sqlite3.connect("deeplaang.db")
c = conn.cursor()

# Fetch all translations
c.execute("SELECT * FROM translations")
rows = c.fetchall()

# Display them
for row in rows:
    print(f"ID: {row[0]}, Language: {row[1]}, Original: {row[2]}, Translated: {row[3]}")

conn.close()