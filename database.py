import os
import sqlite3

# Database file name. In production this is set with the DB_NAME environment
# variable; on a local laptop it falls back to waste.db.
DB_NAME = os.environ.get("DB_NAME", "waste.db")

def connect():
    return sqlite3.connect(DB_NAME)

def create_tables():
    conn = connect()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bins (
            bin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT NOT NULL,
            fill_level INTEGER DEFAULT 0
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS collections (
            collection_id INTEGER PRIMARY KEY AUTOINCREMENT,
            bin_id INTEGER,
            collected_on TEXT,
            FOREIGN KEY (bin_id) REFERENCES bins(bin_id)
        )
    """)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_tables()
    print("Database ready")
