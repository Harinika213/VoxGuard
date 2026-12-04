import sqlite3
import json
from pathlib import Path


DB_PATH = Path("voxguard.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=10)

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 10000")

    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    connection = get_connection()
    connection.execute("PRAGMA journal_mode = WAL")

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS call_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                call_id TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                total_findings INTEGER NOT NULL,
                findings_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_call_id
            ON call_records(call_id)
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS audit_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                call_id TEXT NOT NULL UNIQUE,
                event_type TEXT NOT NULL,
                event_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (call_id)
                    REFERENCES call_records(call_id)
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_call_record(call_id, risk, findings):

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        cursor = connection.execute("""
            INSERT OR IGNORE INTO call_records (
                call_id,
                risk_score,
                risk_level,
                total_findings,
                findings_json
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            call_id,
            risk["risk_score"],
            risk["risk_level"],
            risk["total_findings"],
            json.dumps(findings)
        ))

        # Do not create another audit event for duplicate calls.
        if cursor.rowcount == 0:
            connection.rollback()
            return False

        audit_data = {
            "risk": risk,
            "findings": findings
        }

        connection.execute("""
            INSERT INTO audit_events (
                call_id,
                event_type,
                event_data
            )
            VALUES (?, ?, ?)
        """, (
            call_id,
            "CALL_ANALYZED",
            json.dumps(audit_data)
        ))

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_records():

    connection = get_connection()

    try:
        records = connection.execute("""
            SELECT * FROM call_records
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()


def get_all_audit_events():

    connection = get_connection()

    try:
        events = connection.execute("""
            SELECT * FROM audit_events
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(event) for event in events]

    finally:
        connection.close()