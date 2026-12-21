# Architecture and workflow

## Version 3 domain modules
conversation.py, evaluation.py

Bounded in-memory chat sessions, context truncation, concurrent session conflict handling and simple substring evaluation suites. Dry-run does not count as a passing evaluation.

## Request lifecycle
HTTP input -> Pydantic validation -> route handler -> domain module -> response.
Persistent data, where supported, uses local SQLite. Input validation errors return 422, missing resources 404, and state conflicts 409.

## Example workflow
Set MODEL_API_KEY and DRY_RUN=1 for a no-model demonstration -> create chat session -> send messages -> inspect evaluation results.

Start the server following README, then run `python example_client.py`. It uses the APP_URL environment variable; authenticated services also require their configured API key.

## Verification
`python -m unittest discover -v` executes baseline, extended and advanced tests.
`test_advanced.py` covers the current feature set. No paid services are required for tests.

## Deployment boundaries
This application is designed for local development, not hardened distributed deployment. Use trusted local data and configure authentication, durable storage, backups and operational monitoring before any external deployment.
