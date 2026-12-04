import sqlite3
import pytest
import src.database.db as db
from concurrent.futures import ThreadPoolExecutor


def test_duplicate_call_is_not_saved_twice(tmp_path, monkeypatch):
    test_database = tmp_path / "test_voxguard.db"
    monkeypatch.setattr(db, "DB_PATH", test_database)

    db.initialize_database()

    risk = {
        "risk_score": 100,
        "risk_level": "CRITICAL",
        "total_findings": 1
    }

    findings = [
        {"policy_id": "VG002", "severity": "CRITICAL"}
    ]

    first_result = db.save_call_record("TEST001", risk, findings)
    second_result = db.save_call_record("TEST001", risk, findings)

    records = db.get_all_records()

    assert first_result is True
    assert second_result is False
    assert len(records) == 1
    assert records[0]["call_id"] == "TEST001"


def test_concurrent_duplicate_calls(tmp_path, monkeypatch):
    test_database = tmp_path / "concurrent_test.db"
    monkeypatch.setattr(db, "DB_PATH", test_database)

    db.initialize_database()

    risk = {
        "risk_score": 100,
        "risk_level": "CRITICAL",
        "total_findings": 1
    }

    findings = [
        {"policy_id": "VG002", "severity": "CRITICAL"}
    ]

    def save_call(_):
        return db.save_call_record(
            "CONCURRENT001",
            risk,
            findings
        )

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(save_call, range(20)))

    records = db.get_all_records()

    assert results.count(True) == 1
    assert results.count(False) == 19
    assert len(records) == 1
def test_call_record_rolls_back_if_audit_fails(tmp_path, monkeypatch):

    test_database = tmp_path / "rollback_test.db"
    monkeypatch.setattr(db, "DB_PATH", test_database)

    db.initialize_database()

    connection = db.get_connection()

    try:
        connection.execute("""
            CREATE TRIGGER force_audit_failure
            BEFORE INSERT ON audit_events
            BEGIN
                SELECT RAISE(ABORT, 'Simulated audit failure');
            END;
        """)
        connection.commit()
    finally:
        connection.close()

    risk = {
        "risk_score": 100,
        "risk_level": "CRITICAL",
        "total_findings": 1
    }

    findings = [
        {
            "policy_id": "VG002",
            "severity": "CRITICAL"
        }
    ]

    with pytest.raises(sqlite3.IntegrityError):
        db.save_call_record("ROLLBACK001", risk, findings)

    records = db.get_all_records()
    audit_events = db.get_all_audit_events()

    assert len(records) == 0
    assert len(audit_events) == 0