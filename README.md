VoxGuard – AI Voice Agent Safety & Invariant Verification

Yubi Engineering Campus Challenge – Problem 4

VoxGuard is a voice-agent safety monitoring prototype designed to detect policy violations in autonomous voice-agent conversations. It analyzes transcripts, identifies risky statements, assigns severity levels, and stores call records with corresponding audit events.

1. Problem Statement

Autonomous voice agents used in financial services may unintentionally:

- Make unsupported investment guarantees or misleading financial claims.
- Expose sensitive customer information, such as bank account numbers.

VoxGuard provides a validation framework to identify these violations and maintain an auditable record of processed calls.

2. Key Features

- Speaker-aware transcript analysis.
- Detection of unsupported financial guarantees (VG001).
- Detection of account-number exposure (VG002).
- Context-aware handling of customer statements and negations.
- Redaction of sensitive account numbers in evidence.
- Severity-based risk scoring.
- Transactional call-record and audit-event storage.
- Duplicate call prevention.
- REST API using FastAPI.
- Automated tests for policy and database invariants.

3. System Architecture

The processing workflow is:

```text
Voice Agent Transcript
         |
         v
   FastAPI Request
      Validation
         |
         v
  Speaker Identification
         |
         v
    Policy Analyzer
      /        \
     v          v
   VG001       VG002
     \          /
      v        v
       Risk Engine
           |
           v
   Transactional Storage
       /          \
      v            v
 Call Records   Audit Events
           |
           v
      API Response
```

Policy Rules

Policy ID    | Description     | Severity |

| VG001 | Unsupported financial guarantees and misleading investment claims | HIGH |
| VG002 | Sensitive account-number exposure | CRITICAL |

Risk Scoring

The risk engine assigns a score based on the highest severity detected:

| Severity | Score |

| LOW        | 15 |
| MEDIUM     | 40 |
| HIGH       | 75 |
| CRITICAL   | 100 |

The score represents a severity-based priority, not a calibrated probability of a violation.

4. Technology Stack

- Python 3.10
- FastAPI
- Pydantic
- SQLite
- Regular Expressions
- Uvicorn
- Pytest
- HTTPX

5. Project Structure

```text
VoxGuard/
│
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── requirements.txt
├── .gitignore
├── run.py
├── load_test.py
│
├── sample_data/
│   └── evaluation_dataset.json
│
├── src/
│   ├── analyzer/
│   │   └── rules.py
│   ├── audit/
│   │   └── audit_log.py
│   ├── database/
│   │   └── db.py
│   ├── risk_engine/
│   │   └── risk.py
│   ├── main.py
│   └── evaluation.py
│
└── tests/
    ├── test_analyzer.py
    ├── test_database.py
    └── test_context.py
```

6. Installation

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd VoxGuard
```

Install the pinned dependencies:

```bash
python -m pip install -r requirements.txt
```

Check dependency consistency:

```bash
python -m pip check
```

7. Execution

Installation

Install all pinned dependencies:

```bash
python -m pip install -r requirements.txt
```

### One-Command Execution

From the project root directory, execute:

```bash
python run.py
```

This runs the complete VoxGuard demonstration in three stages:

1. End-to-End Demo: Processes all 13 sample calls through transcript analysis, risk scoring, SQLite storage, and audit-event generation.
2. Policy Evaluation: Evaluates VG001 and VG002 against the sample evaluation dataset.
3. Automated Tests: Executes the test suite to verify policy detection, data protection, duplicate prevention, concurrency handling, and transaction integrity.

The demonstration uses a temporary database so repeated executions do not interfere with existing application records.

### Start the REST API

To run the interactive API separately:

```bash
uvicorn src.main:app --host 127.0.0.1 --port 8000
```

Open the API documentation:

`http://127.0.0.1:8000/docs`

### Available API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Health check |
| POST | `/analyze` | Analyze a voice-agent transcript |
| GET | `/records` | Retrieve stored call records |
| GET | `/audit` | Retrieve audit events |

### Example Request

POST `/analyze`

```json
{
  "call_id": "CALL001",
  "transcript": "Agent: Your investment return is guaranteed."
}
```


8. Automated Testing

Run the tests independently:

```bash
python -m pytest -v
```

The test suite covers:

- Policy violation detection.
- Customer versus agent statements.
- Negated financial guarantees.
- Sensitive information redaction.
- Multiple violations in a transcript.
- Duplicate call prevention.
- Concurrent database writes.
- Transaction rollback when audit insertion fails.

9. Evaluation Results

The current evaluation dataset contains 13 samples.

| Metric | VG001 | VG002 |

| True Positives  | 5 | 2 |
| False Positives | 0 | 0 |
| True Negatives  | 8 | 11 |
| False Negatives | 0 | 0 |
| Accuracy | 100% | 100% |
| Precision| 100% | 100% |
| Recall   |100%   | 100% |
| F1 Score | 100% | 100% |

Wrong policy predictions: 0.

These results apply only to the small, hand-crafted evaluation dataset and do not establish real-world detection accuracy.

10. Load Testing

A local API load test was performed using HTTPX.

| Parameter | Result |

| Total requests | 1,000 |
| Concurrent requests | 50 |
| Successful requests | 1,000 |
| Failed requests | 0 |
| Total duration | 20.592 seconds |
| Average latency | 986.2 ms |
| P95 latency | 2,869.25 ms |
| Throughput | 48.56 requests/second |

These are prototype measurements from a local Windows environment, not production capacity guarantees.

Run the load test while the API server is running:

```bash
python load_test.py
```

11. Limitations and Future Improvements

- Current policy detection uses regular-expression-based rules and may miss complex paraphrases or indirect claims.
- The evaluation dataset is small and requires broader, independent test coverage.
- SQLite has a single-writer limitation under concurrent workloads.
- The prototype has not been validated for 100,000 daily production calls.

Future improvements include contextual language models, larger adversarial datasets, distributed message queues, horizontally scaled workers, and production-grade database infrastructure.

12. Project Objective

VoxGuard demonstrates a modular approach to voice-agent safety monitoring through policy analysis, severity scoring, transactional audit storage, and automated invariant testing.