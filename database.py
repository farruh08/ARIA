# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Database (SQLite, users + stats)
# ═══════════════════════════════════════════════════════════════

import sqlite3, os, json
from datetime import datetime

DB_FILE = "aria.db"


def get_conn():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            username    TEXT,
            full_name   TEXT,
            phone       TEXT,
            registered  INTEGER DEFAULT 0,
            joined_at   TEXT,
            last_seen   TEXT,
            msg_count   INTEGER DEFAULT 0,
            blocked     INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS stats (
            key   TEXT PRIMARY KEY,
            value TEXT
        );
    """)
    conn.commit()
    conn.close()


# ── User operations ───────────────────────────────────────────
def get_user(user_id: int) -> dict | None:
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def is_registered(user_id: int) -> bool:
    u = get_user(user_id)
    return bool(u and u["registered"])


def is_blocked(user_id: int) -> bool:
    u = get_user(user_id)
    return bool(u and u["blocked"])


def register_user(user_id: int, username: str, full_name: str, phone: str):
    now = datetime.now().isoformat(timespec="seconds")
    conn = get_conn()
    conn.execute("""
        INSERT INTO users (user_id, username, full_name, phone, registered, joined_at, last_seen, msg_count)
        VALUES (?, ?, ?, ?, 1, ?, ?, 0)
        ON CONFLICT(user_id) DO UPDATE SET
            username=excluded.username,
            full_name=excluded.full_name,
            phone=excluded.phone,
            registered=1,
            joined_at=COALESCE(joined_at, excluded.joined_at),
            last_seen=excluded.last_seen
    """, (user_id, username or "", full_name or "", phone, now, now))
    conn.commit()
    conn.close()


def touch_user(user_id: int):
    now = datetime.now().isoformat(timespec="seconds")
    conn = get_conn()
    conn.execute("""
        UPDATE users SET last_seen=?, msg_count=msg_count+1 WHERE user_id=?
    """, (now, user_id))
    conn.commit()
    conn.close()


def block_user(user_id: int):
    conn = get_conn()
    conn.execute("UPDATE users SET blocked=1 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()


def unblock_user(user_id: int):
    conn = get_conn()
    conn.execute("UPDATE users SET blocked=0 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()


def get_all_users() -> list[dict]:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM users ORDER BY joined_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_user_count() -> int:
    conn = get_conn()
    n = conn.execute("SELECT COUNT(*) FROM users WHERE registered=1").fetchone()[0]
    conn.close()
    return n


def get_total_messages() -> int:
    conn = get_conn()
    n = conn.execute("SELECT SUM(msg_count) FROM users").fetchone()[0]
    conn.close()
    return n or 0