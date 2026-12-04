import json
import tempfile
from pathlib import Path

from src.analyzer.rules import analyze_transcript
from src.risk_engine.risk import calculate_risk
from src.database import db


def run_demo():
    print("\n========== VOXGUARD END-TO-END DEMO ==========\n")

    dataset_path = Path("sample_data/evaluation_dataset.json")

    with dataset_path.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    original_db_path = db.DB_PATH

    try:
        # Use a fresh temporary database for a repeatable demo.
        with tempfile.TemporaryDirectory() as temp_dir:
            db.DB_PATH = Path(temp_dir) / "voxguard_demo.db"

            db.initialize_database()

            for sample in dataset:
                call_id = sample["call_id"]
                transcript = sample["transcript"]

                # Step 1: Analyze transcript.
                findings = analyze_transcript(transcript)

                # Step 2: Calculate risk.
                risk = calculate_risk(findings)

                # Step 3: Store call and audit event.
                db.save_call_record(call_id, risk, findings)

                print(
                    f"{call_id}: "
                    f"Risk={risk['risk_level']}, "
                    f"Findings={risk['total_findings']}"
                )

            records = db.get_all_records()
            audit_events = db.get_all_audit_events()

            print("\n---------- DEMO SUMMARY ----------")
            print("Sample calls processed:", len(dataset))
            print("Call records stored:", len(records))
            print("Audit events stored:", len(audit_events))
            print("----------------------------------")

            if len(records) != len(dataset):
                raise RuntimeError("Not all call records were stored.")

            if len(audit_events) != len(dataset):
                raise RuntimeError("Not all audit events were stored.")

    finally:
        db.DB_PATH = original_db_path

    print("\nEnd-to-end processing completed successfully.")


if __name__ == "__main__":
    run_demo()