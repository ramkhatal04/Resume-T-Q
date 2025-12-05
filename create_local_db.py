import sqlite3
import os

db_path = r"D:\Agent\local_candidates.db"
print("Creating DB at:", db_path)

conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Create candidates table
cur.execute("""
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    skills TEXT,
    experience TEXT,
    additional_info TEXT
)
""")

# Insert some sample data
rows = [
    ("John Doe", "Python, Flask, SQL", "2 years", "Good problem solving"),
    ("Alice Smith", "JavaScript, React", "3 years", "Frontend focused"),
    ("Rohan Patel", "Java, Spring Boot", "4 years", "Backend developer"),
    ("Sara Khan", "Python, Machine Learning", "1 year", "Interested in ML"),
    ("Priya Sharma", "UI/UX, Figma", "2 years", "Creative designer"),
]

cur.executemany(
    "INSERT INTO candidates (name, skills, experience, additional_info) VALUES (?, ?, ?, ?)",
    rows
)

conn.commit()
conn.close()
print("Done. Inserted sample data.")
