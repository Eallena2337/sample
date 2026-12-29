import sqlite3
from contextlib import contextmanager
from pathlib import Path
from config import DATABASE_PATH

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT NOT NULL,
 email TEXT UNIQUE NOT NULL,
 password_hash TEXT NOT NULL,
 auth_token TEXT UNIQUE,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS categories (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS coupons (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 category_id INTEGER REFERENCES categories(id),
 title TEXT NOT NULL,
 brand TEXT NOT NULL,
 code TEXT NOT NULL,
 discount TEXT NOT NULL,
 minimum_purchase REAL NOT NULL DEFAULT 0,
 expiry_date TEXT NOT NULL,
 description TEXT,
 terms TEXT,
 is_favourite INTEGER NOT NULL DEFAULT 0 CHECK(is_favourite IN (0,1)),
 is_used INTEGER NOT NULL DEFAULT 0 CHECK(is_used IN (0,1)),
 used_at TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS usage_history (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 coupon_id INTEGER NOT NULL REFERENCES coupons(id) ON DELETE CASCADE,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 used_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 notes TEXT
);
CREATE TABLE IF NOT EXISTS notification_settings (
 user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
 enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0,1)),
 reminder_7 INTEGER NOT NULL DEFAULT 1,
 reminder_3 INTEGER NOT NULL DEFAULT 1,
 reminder_0 INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS reminders (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 coupon_id INTEGER NOT NULL REFERENCES coupons(id) ON DELETE CASCADE,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 reminder_day INTEGER NOT NULL,
 sent_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(coupon_id, reminder_day)
);
"""

def init_db():
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    with connect() as con:
        con.executescript(SCHEMA)
        con.executemany("INSERT OR IGNORE INTO categories(name) VALUES (?)",
                        [(x,) for x in ["Fashion","Electronics","Food","Beauty","Travel","Grocery","Entertainment","Others"]])

@contextmanager
def connect():
    con = sqlite3.connect(DATABASE_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

