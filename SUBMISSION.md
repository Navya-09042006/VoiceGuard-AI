# VoiceGuard AI — Technical Submission

## 1. Problem Statement

AI voice agents can create safety and compliance risks during customer conversations. These include operating without confirmed consent, exposing personal information, making unauthorized financial promises, using inappropriate language, and failing to acknowledge escalation requests.

VoiceGuard AI aims to identify these risks through automated conversation auditing.

## 2. Proposed Solution

VoiceGuard AI is a Python-based auditing system that accepts structured conversation records and checks them against defined safety rules. It produces a structured audit result containing the call ID, compliance status, risk score, and detected violations.

The system also exposes an HTTP API using FastAPI.

## 3. System Architecture

The implementation is divided into modules:

- **Models:** Validates conversation inputs and audit outputs using Pydantic.
- **Ingestion:** Reads JSONL records, validates them, and rejects malformed or duplicate records.
- **Detectors:** Identifies configured consent, PII, financial-promise, language, and escalation violations.
- **Policy engine:** Maps violation types to recommended review actions and priorities.
- **Risk engine:** Calculates a bounded risk score.
- **Auditor:** Combines detection and risk scoring into an audit result.
- **API:** Exposes the auditing functionality through FastAPI.

## 4. Safety Invariants

The system implements the following checks:

1. Missing or false consent must be flagged.
2. Potential PII exposure in agent messages must be detected for supported patterns.
3. Selected absolute financial guarantee claims must be flagged.
4. Configured inappropriate language in agent messages must be detected.
5. Unacknowledged escalation requests must be flagged.
6. Risk scores must remain between 0 and 100.
7. Repeated violations of the same type must not inflate the risk score.
8. Invalid input records must be rejected rather than silently accepted.

## 5. Adversarial Testing

The project includes tests for customer-versus-agent message handling, word-boundary matching, negated financial guarantees, positive financial guarantees, and escalation acknowledgement limitations.

These cases help test both expected detections and situations where a simple rule could produce an incorrect result.

## 6. Evaluation Results

The manually constructed benchmark contains 16 cases covering safe and unsafe conversation examples. The reported benchmark accuracy is 100% on this dataset.

The automated test suite contains 14 tests, all of which passed in the latest run. The recorded execution time was approximately 1.36 seconds.

These results describe only the current test cases. They do not establish real-world or production accuracy.

## 7. Limitations and Future Improvements

The current implementation relies on deterministic rules and regular expressions. It may miss paraphrased, indirect, or context-dependent violations and may produce false positives.

Acknowledging an escalation does not prove that a transfer occurred. Similarly, pattern-based PII detection cannot identify every possible sensitive-data disclosure.

Future improvements include larger independently labelled datasets, semantic evaluation, stronger context-aware detection, verified escalation outcomes, and human compliance review.

## 8. Reproducibility

Install dependencies using:

`pip install -r requirements.txt`

Set the source path in PowerShell:

`$env:PYTHONPATH="src"`

Run the tests:

`python -m pytest -v`

Run the benchmark:

`python benchmarks/run_benchmark.py`

Start the API:

`python -m uvicorn voiceguard.main:app --host 127.0.0.1 --port 8000`

The final frozen Git commit SHA will be recorded here after the project is finalized.
