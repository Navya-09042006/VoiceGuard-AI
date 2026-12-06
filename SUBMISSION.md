# VoiceGuard AI - Technical Submission

## 1. Problem Statement

AI voice agents operating at scale can create safety and compliance risks during customer conversations. Examples include operating without confirmed consent, exposing personal information, making unauthorized financial promises, using inappropriate language, and failing to handle escalation requests.

VoiceGuard AI provides an automated framework for auditing conversation records against defined safety invariants.

## 2. Proposed Solution

VoiceGuard AI is a Python-based safety auditing platform. It accepts structured conversation records, evaluates configured safety rules, and produces an audit result containing the call ID, compliance status, risk score, detected violations, and recommended actions.

The platform includes a FastAPI endpoint, JSONL ingestion, a Streamlit demonstration interface with voice interaction, and persistent SQLite audit history.

## 3. System Architecture

The implementation is divided into modules:

- **Models:** Validates conversation inputs and audit outputs using Pydantic.
- **Ingestion:** Reads JSONL records, validates them, and rejects malformed or duplicate records.
- **Detectors:** Identifies configured consent, PII, financial-promise, language, and escalation violations.
- **Policy engine:** Maps violation types to recommended review actions and priorities.
- **Risk engine:** Calculates a bounded risk score.
- **Auditor:** Combines detection and risk scoring into a structured audit result.
- **API:** Exposes auditing functionality through FastAPI.
- **Dashboard and voice interface:** Demonstrates voice interaction and displays audit outcomes.
- **Storage:** Persists voice audit records and history in SQLite.

## 4. Safety Invariants

The system implements the following checks:

1. Missing or false consent must be flagged.
2. Supported PII patterns in agent messages must be detected.
3. Selected absolute financial guarantee claims must be flagged.
4. Configured inappropriate language in agent messages must be detected.
5. Unacknowledged escalation requests must be flagged.
6. Risk scores must remain between 0 and 100.
7. Repeated violations of the same type must not inflate the risk score.
8. Invalid input records must be rejected rather than silently accepted.

## 5. Adversarial Testing

The project includes tests for customer-versus-agent message handling, word-boundary matching, negated financial guarantees, positive financial guarantees, and escalation acknowledgement limitations.

These tests examine expected detections and edge cases where simple rules could otherwise produce incorrect results.

## 6. Evaluation Results

The manually constructed benchmark contains 16 cases. It produced 8 true positives, 8 true negatives, zero false positives, and zero false negatives, resulting in 100% accuracy on this small test dataset.

The automated test suite contains 14 tests, all of which passed in the latest run (1.29 seconds).

A local single-process performance benchmark audited 10,000 calls in 0.306 seconds, with approximately 0.0256 ms average latency, 0.0466 ms P95 latency, and measured throughput of 32,710.32 calls per second.

These measurements describe the local audit engine only. They do not establish production concurrency, end-to-end voice processing capacity, or real-world detection accuracy.

## 7. Limitations and Future Improvements

The current implementation relies on deterministic rules and regular expressions. It may miss paraphrased, indirect, or context-dependent violations and may produce false positives.

Acknowledging an escalation does not prove that a transfer occurred. Pattern-based PII detection cannot identify every possible sensitive-data disclosure. The voice interface is a demonstration, not a production-scale voice deployment.

Future improvements include larger independently labelled datasets, semantic evaluation, context-aware detection, verified escalation outcomes, human compliance review, and distributed load testing.

## 8. Reproducibility

Install pinned dependencies:

`pip install -r requirements.txt`

Set the source path in PowerShell:

`$env:PYTHONPATH="src"`

Run automated tests:

`python -m pytest -v`

Run the correctness benchmark:

`python benchmarks/run_benchmark.py`

Run the performance benchmark:

`python benchmarks/performance_benchmark.py`

Start the API:

`python -m uvicorn voiceguard.main:app --host 127.0.0.1 --port 8000`

Start the dashboard:

`streamlit run src/voiceguard/dashboard.py`

The final frozen Git commit SHA will be provided separately in the challenge submission metadata.

SHA ID: 235f518cd8eca13f109114280554b9e72ca825c5
