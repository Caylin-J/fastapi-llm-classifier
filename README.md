# FastAPI LLM Classifier (Config-Driven)

A high-performance, scalable **Python** microservice exposing a configurable **LLM-based text classifier**. Built with **FastAPI** (async) and shipped with Docker. Uses a **config file** to define tasks (e.g., IMDB sentiment, Amazon categories) and prompt templates.

> ⚠️ No API keys are included. Use environment variables for providers.

## Features
- FastAPI + Uvicorn (async)
- Configurable tasks & prompts via `config/config.yaml`
- Provider abstraction: `MockProvider` (deterministic, offline) and `OpenAIProvider` (optional)
- Resilient behavior: input validation, graceful 4xx/5xx, idempotent-ish service (stateless)
- JSON logs, health endpoints; Prometheus-ready (hooks can be added)
- **Explanation + confidence** included in responses (heuristic; provider-agnostic)
- Tests with `pytest` (no network required via MockProvider)
- **Postman collection** for quick API checks
- **GitHub Actions CI**: run `pytest` + build Docker on every push/PR

## Quickstart (local)
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export APP_CONFIG_PATH=config/config.yaml
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs

### Classify example
```bash
curl -X POST http://localhost:8000/classify   -H 'Content-Type: application/json'   -d '{"task":"imdb_sentiment","text":"I loved this movie!"}'
```

### Run tests
```bash
pytest -q
```

## Docker
```bash
docker build -t llm-classifier:local .
docker run -p 8000:8000 -e APP_CONFIG_PATH=/app/config/config.yaml llm-classifier:local
```

## GitHub Actions CI
- Workflow: `.github/workflows/ci.yml`
- Runs Python 3.11, installs deps, executes tests, and performs a Docker build.
- To enable: push this repo to GitHub. The workflow triggers on push/PR to `main`.

## Postman Collection
Import `postman/fastapi-llm-classifier.postman_collection.json`. Two requests included:
- `GET /health`
- `POST /classify` (with body examples)

## Config file
See `config/config.yaml` for task definitions, labels, and prompt templates. You can add tasks without code changes.

## Provider configuration
- **MockProvider** (default): deterministic label mapping + heuristic confidence.
- **OpenAIProvider** (optional): set `PROVIDER=openai` and `OPENAI_API_KEY`. See `app/services/providers/openai_provider.py`.

## Non-functional notes
- **Performance:** async HTTP client, non-blocking path; service is CPU-light and I/O bound.
- **Scalability:** stateless; scale horizontally behind a load balancer.
- **Observability:** logs + health endpoints; Prometheus and tracing stubs can be added quickly.
- **Security:** no secrets in repo; use environment variables.

## Project Layout
```
├── app/
│   ├── api/                 # FastAPI routes
│   ├── config/              # Settings + config loader
│   ├── services/            # Classifier + providers
│   └── utils/               # (placeholders for logging/retry wiring)
├── config/config.yaml       # tasks + prompts
├── tests/                   # pytest suites
├── Dockerfile               # image build
├── docker-compose.yml       # local run
├── postman/                 # Postman collection
└── .github/workflows/ci.yml # GitHub Actions
```
