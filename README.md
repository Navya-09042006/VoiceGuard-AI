# VoiceGuard AI

### AI Voice Agent Safety & Invariant Verification

VoiceGuard AI is a Python-based safety auditing system designed to identify potential policy violations in AI voice-agent conversations.

It analyzes conversation records, checks safety invariants, detects risky agent behavior, calculates risk scores, and produces structured audit results.

DEMO LINK: https://voiceguardai.streamlit.app/
## Features

- **Consent verification:** Flags conversations where consent is missing or false.
- **PII detection:** Detects potential email addresses, phone numbers, PAN numbers, and Aadhaar numbers shared by agents.
- **Financial promise detection:** Identifies selected absolute financial guarantee claims.
- **Inappropriate language detection:** Flags configured inappropriate terms in agent messages.
- **Escalation verification:** Checks whether an agent acknowledges an escalation request.
- **Risk scoring:** Calculates a score between 0 and 100.
- **Policy evaluation:** Maps detected violations to recommended actions.
- **API:** Provides a FastAPI endpoint for conversation auditing.

## Project Structure

```text
yubi-voiceguard/
├── src/
│   └── voiceguard/
│       ├── models.py
│       ├── ingestion.py
│       ├── detectors.py
│       ├── policy_engine.py
│       ├── risk_engine.py
│       ├── auditor.py
│       └── main.py
├── tests/
│   ├── test_invariants.py
│   └── test_adversarial.py
├── benchmarks/
│   └── run_benchmark.py
├── data/
│   └── sample_calls.jsonl
├── requirements.txt
└── README.md
```

## Setup

Python 3.14 or a compatible Python version is recommended.

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Set the source directory for Python imports:

```powershell
$env:PYTHONPATH="src"
```

## Run the API

```powershell
python -m uvicorn voiceguard.main:app --host 127.0.0.1 --port 8000
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

Send a POST request to `/audit` with a conversation JSON object.

## Run Tests

```powershell
python -m pytest -v
```

## Run Benchmark

```powershell
python benchmarks/run_benchmark.py
```

The benchmark evaluates the detector against a small, manually constructed dataset. Its results are indicative of performance on those cases only and do not establish production accuracy.

## Safety Limitations

VoiceGuard AI uses deterministic rules and regular expressions. It cannot reliably understand every conversational context, detect every possible privacy leak, or establish whether an escalation was actually completed.

A detected issue should be treated as a signal for review, not an automatic finding of misconduct. Production deployment would require broader datasets, additional semantic evaluation, privacy testing, and human compliance oversight.

## Technology Stack

- Python
- FastAPI
- Pydantic
- Pytest
- Uvicorn
