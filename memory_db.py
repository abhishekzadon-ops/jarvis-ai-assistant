import sqlite3
import datetime

DB_FILE = "jarvis_memory.db"

def init_db():
    """Create the facts and messages tables if they don't exist yet."""
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS facts (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def save_fact(key: str, value: str):
    """Save or update a permanent fact (e.g., name -> Abhishek)."""
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO facts (key, value) VALUES (?, ?)",
            (key.strip().lower(), value.strip()),
        )

def get_all_facts() -> dict:
    """Load all saved facts as a Python dictionary."""
    with sqlite3.connect(DB_FILE) as conn:
        rows = conn.execute("SELECT key, value FROM facts").fetchall()
    return dict(rows)

def log_message(role: str, content: str):
    """Save every conversation turn permanently to SQLite."""
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            "INSERT INTO messages (role, content, created_at) VALUES (?, ?, ?)",
            (role, content, ts),
        )