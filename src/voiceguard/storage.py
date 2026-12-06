
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "voiceguard.db"


def initialize_database():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS voice_audits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                call_id TEXT UNIQUE NOT NULL,
                timestamp TEXT NOT NULL,
                transcript TEXT NOT NULL,
                assistant_response TEXT NOT NULL,
                audit_status TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                violations TEXT NOT NULL
            )
        """)


def save_voice_audit(
    call_id,
    transcript,
    response,
    status,
    risk_score,
    violations,
):
    initialize_database()

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            INSERT INTO voice_audits (
                call_id,
                timestamp,
                transcript,
                assistant_response,
                audit_status,
                risk_score,
                violations
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            call_id,
            datetime.now(timezone.utc).isoformat(),
            transcript,
            response,
            status,
            risk_score,
            ", ".join(violations),
        ))


def get_voice_audit_history():
    initialize_database()

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute("""
            SELECT * FROM voice_audits
            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]
