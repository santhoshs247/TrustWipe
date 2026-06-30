"""
Local Database Module
Stores wipe logs and certificate records using SQLite, so TrustWipe
can keep an audit trail without needing any internet connection.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "logs.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS wipe_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            certificate_id TEXT NOT NULL,
            device TEXT NOT NULL,
            wipe_method TEXT,
            verified INTEGER,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()


def insert_log(certificate_id, device, wipe_method, verified, timestamp):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO wipe_logs (certificate_id, device, wipe_method, verified, timestamp) "
        "VALUES (?, ?, ?, ?, ?)",
        (certificate_id, device, wipe_method, int(verified), timestamp),
    )
    conn.commit()
    conn.close()


def get_all_logs():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("SELECT * FROM wipe_logs ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows
