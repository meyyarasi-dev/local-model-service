# Local Model Service

A private-by-design API adapter for a local language model with model configuration and request validation.

## Features
- Local-only configured Ollama adapter
- Prompt validation and bounded output settings
- Model availability check and error mapping
- Explicit dry-run mode for testing without a model

## Version 2 features

Authenticated reusable prompt templates, bounded concurrent batch inference, per-item errors, workflow metrics. Templates and counters are in memory; real inference requires a separately installed local model.

## Architecture

- `app.py`: HTTP routing, input models, application lifecycle.
- `workflows.py`: domain logic and extended features.
- `test_app.py` and `test_extended.py`: regression and feature integration tests.
- `Dockerfile`: reproducible container setup.

## Version 3 features

Bounded in-memory chat sessions, context truncation, concurrent session conflict handling and simple substring evaluation suites. Dry-run does not count as a passing evaluation.

New modules: `conversation.py`, `evaluation.py`. See [architecture and API workflow](ARCHITECTURE.md). Run `python example_client.py` against a running local application.

## Run locally

Requires Python 3.11+.

```bash
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for the API reference. Install and run an Ollama model separately for real inference. Set MODEL_NAME, LOCAL_MODEL_URL and MODEL_API_KEY (choose a private password-like value). Send the key using the X-API-Key HTTP header. Set DRY_RUN=1 for clearly labeled demonstration output. No model is bundled.

## Tests

```bash
python -m unittest discover -v
```

## Scope

This application is intended for local development and demonstration. It is not production-ready. Dependencies have their own licenses.
