# factcheck-mas

Production-quality Python 3.11+ scaffold for a claim-first, evidence-centered, conflict-triggered multi-agent fact-checking system using OpenAI Responses API.

## Features
- Strict Pydantic v2 models and strict JSON Schema generation (`additionalProperties=false`, all properties required).
- Multi-agent flow: ClaimRefiner → EvidenceRetriever → VerifierA/B → ConflictAnalyzer → DebateEngine (triggered) → Judge.
- Evidence-weighted judge (not majority voting).
- CLI commands:
  - `factcheck-mas run "<claim>"`
  - `factcheck-mas eval path/to/data.jsonl`
  - `factcheck-mas dump-schema --model FinalVerdict`
- OpenAI client wrapper using Responses API + retries with exponential backoff and jitter.
- Pytest coverage for schema strictness, conflict triggers, judge logic, debate rules, and CLI smoke tests.

## Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

Set API key:
```bash
export OPENAI_API_KEY=...
```

## Run
```bash
factcheck-mas run "The Eiffel Tower is in Paris."
```

## Eval
Expected JSONL with fields:
```json
{"claim": "...", "label": "SUPPORTS|REFUTES|NOT_ENOUGH_INFO"}
```

```bash
factcheck-mas eval data.jsonl
```

## Development checks
```bash
pytest
ruff check .
mypy src
```

## Notes
- Prompt templates live in `src/factcheck_mas/prompts/*.txt`.
- `src/factcheck_mas/openai_client.py` uses official `openai` library Responses API with strict schema mode.
- Current retrieval/debate/verifier behavior is deterministic baseline logic to keep tests reproducible and can be replaced by actual model-backed agents.
