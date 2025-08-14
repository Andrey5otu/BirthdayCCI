import sqlite3
from .config import DB_PATH, PROTECTED_ADMINS

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            branch TEXT,
            name TEXT,
            birthday TEXT,
            phone TEXT,
            photo_path TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            user_id INTEGER PRIMARY KEY
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            text TEXT,
            remind_at TEXT,
            is_done INTEGER DEFAULT 0,
            is_daily INTEGER DEFAULT 0,
            is_sent INTEGER DEFAULT 0
        )
    """)

    cur.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT,
                photo_path TEXT,
                publish_at TEXT, -- null если ручной
                is_posted INTEGER DEFAULT 0
            )
        """)


    for uid in PROTECTED_ADMINS:
        cur.execute("INSERT OR IGNORE INTO admins(user_id) VALUES(?)", (uid,))

    conn.commit()
    conn.close()

def is_admin(user_id: int) -> bool:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM admins WHERE user_id=?", (user_id,))
    exists = cur.fetchone() is not None
    conn.close()
    return exists

def init_posts_table():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT,
            photo_path TEXT,
            publish_at TEXT, -- null если ручной
            is_posted INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()