import sqlite3
import os

# Database path
db_path = os.path.join(
    os.path.expanduser("~"),
    "Desktop",
    "RailSahay2",
    "railsahay.db"
)

# Create directory if it doesn't exist
os.makedirs(os.path.dirname(db_path), exist_ok=True)

# Connect to SQLite database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Enable foreign key constraints
cursor.execute("PRAGMA foreign_keys = ON;")

# Create admin table
cursor.execute("""
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    password TEXT,
    station TEXT
);
""")

# Create officer table
cursor.execute("""
CREATE TABLE IF NOT EXISTS officer (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    mobile TEXT,
    email TEXT,
    status TEXT,
    password TEXT,
    station TEXT
);
""")

# Create user table
cursor.execute("""
CREATE TABLE IF NOT EXISTS user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    mobile TEXT,
    password TEXT
);
""")

# Create reports table
cursor.execute("""
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    object TEXT,
    description TEXT,
    train_number TEXT,
    train_start_date TEXT,
    coach_seat TEXT,
    officer_id INTEGER,
    submission_date TEXT,
    closed_date TEXT,
    station TEXT,

    FOREIGN KEY (user_id)
        REFERENCES user(id),

    FOREIGN KEY (officer_id)
        REFERENCES officer(id)
);
""")

# Create selenium_log table
cursor.execute("""
CREATE TABLE IF NOT EXISTS selenium_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id INTEGER,
    train_number TEXT,
    train_start_date TEXT,
    next_station TEXT,
    status TEXT,
    created_at TEXT
);
""")

# Commit changes
conn.commit()

# Display created tables
cursor.execute("""
SELECT name FROM sqlite_master
WHERE type='table'
ORDER BY name;
""")

print("Database created successfully!")
print("Database location:", db_path)
print("\nTables created:")

for table in cursor.fetchall():
    print("-", table[0])

# Close connection
conn.close()
