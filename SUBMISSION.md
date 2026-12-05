Yubi Engineering Campus Challenge

Name: Harinika Mohan  
College Name: College of Engineering,Guindy(Anna University)  
College Roll Number: 2023103064  
Problem: Problem 4 – AI Voice Agent Safety & Invariant Verification  
Project: VoxGuard
GitHub Repository Link: https://github.com/Harinika213/VoxGuard
Target Commit Hash: cca814ae4002d4115010ee13273a8ee14d44c0a1

1. Problem Definition

Autonomous voice agents may make unsupported financial guarantees or disclose sensitive customer information during conversations. VoxGuard provides a validation framework to identify these policy violations in voice-agent transcripts and maintain an audit record of processed calls.

2. Solution Approach

VoxGuard analyzes incoming transcripts using speaker-aware, rule-based policy checks.

It currently identifies:
- VG001: Unsupported financial guarantees and misleading investment claims.
- VG002: Exposure of sensitive account-number information.

Each finding includes a policy identifier, severity, and evidence. Sensitive account numbers are redacted in the evidence. A risk engine assigns a priority score based on the highest finding severity.

3. UI Design

The current prototype provides REST API endpoints rather than a graphical dashboard. Reviewers can interact with the API through its documentation interface at `/docs`.

4. System Architecture & Technical Approach

The system uses Python, FastAPI, Pydantic, regular expressions, SQLite, and pytest.

The processing flow is:

Transcript Input → Request Validation → Speaker Identification → Policy Analysis → Risk Scoring → Transactional Database Storage → API Response.

SQLite stores call records and corresponding audit events. Database writes use transactions, unique call identifiers, foreign-key constraints, and WAL mode. The unique call identifier prevents duplicate records from being inserted.

5. Invariants, Concurrency & Edge Conditions

The implementation enforces these invariants:

- A call identifier must be unique.
- A call record and its audit event must be stored atomically.
- A failed audit insertion must roll back the call record.
- Customer statements must not automatically be treated as agent violations.
- Negated guarantees must not automatically be classified as violations.
- Account numbers must be redacted in finding evidence.

Automated tests cover policy detection, contextual cases, duplicate submissions, concurrent writes, and transaction rollback.

6. Empirical Benchmarks & Performance Metrics

The policy evaluation dataset contains 13 samples.

- VG001: 5 true positives, 0 false positives, 0 false negatives.
- VG002: 2 true positives, 0 false positives, 0 false negatives.
- Wrong policy predictions: 0.

A local API load test processed 1,000 requests with 50 concurrent clients.

- Successful requests: 1,000
- Failed requests: 0
- Total duration: 20.592 seconds
- Average latency: 986.2 ms
- P95 latency: 2,869.25 ms
- Throughput: 48.56 requests/second

These are prototype measurements from a local Windows environment, not production capacity guarantees. The evaluation dataset is small and hand-crafted; its metrics should not be interpreted as real-world accuracy.

7. Trade-Off Analysis & Scalability Limits

Regular expressions provide predictable and explainable policy checks, but may miss complex language, indirect claims, and paraphrases. SQLite is simple to deploy and suitable for the prototype, but its single-writer model can become a bottleneck under heavy concurrent workloads.

At higher scale, the system could use a distributed ingestion queue, horizontally scaled analysis workers, and a production database such as PostgreSQL. More comprehensive evaluation data and contextual language models could improve detection coverage.

The stated target of 100,000 daily calls is a design objective; it has not been validated by the current benchmark.

8. AI Assistance Audit Log

Tools used: ChatGPT (GPT-6) for development guidance, code suggestions, debugging, test design, and documentation; Visual Studio Code for development; Python, Docker, Git, and GitHub for implementation, testing, and version control.
AI assistance was used during development for code suggestions, test design, debugging, and documentation.

One generated concurrency-test implementation initially defined a function without an argument while passing values through `executor.map`. This caused a function-argument mismatch. The function was corrected to accept an unused argument, and the concurrency test passed.

AI-generated suggestions were reviewed, modified, and tested before being incorporated. Final behavior was checked through automated tests and local load testing.