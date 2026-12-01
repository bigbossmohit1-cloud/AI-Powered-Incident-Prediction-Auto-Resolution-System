# AI-Powered Incident Prediction & Auto-Resolution

A runnable prototype for NLP incident classification, priority prediction, assignment routing, root-cause hints, recurring-incident clustering, and an optional read/write ServiceNow connector.

> The generated tickets are synthetic. The demo metrics are not evidence of real-world accuracy or resolution-time savings. All remediation advice requires human review and no ticket is automatically resolved or modified.

## Features

- Synthetic dataset of 10,000 tickets by default
- TF-IDF + logistic regression models for category and priority
- KMeans recurring incident clustering
- FastAPI prediction and metrics endpoints
- Streamlit dashboard
- CSV training support
- Optional ServiceNow Table API synchronization and explicit incident creation
- Docker and Docker Compose support
- Unit tests

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m incident_ai.train
uvicorn incident_ai.api:app --host 0.0.0.0 --port 8000
```

Open `http://127.0.0.1:8000/docs` for the API or run the dashboard:

```bash
streamlit run dashboard/app.py
```

## API

- `GET /health` — service and training status
- `GET /metrics` — holdout metrics
- `POST /predict` — classify, prioritize, and route an incident
- `GET /clusters` — recurring incident patterns
- `GET /synthetic/tickets?count=5` — example synthetic records
- `POST /servicenow/sync` — read-only ServiceNow synchronization
- `POST /servicenow/incidents` — explicitly create a new ServiceNow incident

Example:

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{"short_description":"VPN connection unavailable","description":"Several remote users cannot connect to the corporate VPN."}'
```

## Training Data

The default training data is generated deterministically. Set `SYNTHETIC_TICKET_COUNT` and `RANDOM_SEED` to tune it.

To train with authorized incident data, set `INCIDENT_DATA_CSV` to a sanitized CSV containing:

- `short_description`
- `description`
- `category`
- `priority`

Optional columns are `assignment_group`, `root_cause`, and `resolution_hint`.

## ServiceNow

Copy `.env.example` to `.env` and configure an HTTPS instance URL plus credentials. `/servicenow/sync` is read-only. Incident creation is disabled unless `SERVICENOW_WRITE_ENABLED=true` and is always explicit.

Never commit credentials or production ticket exports.

## Docker

```bash
docker compose up --build
```

The API will be available on port `8000` and the dashboard on port `8501`.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Project Structure

```text
incident_ai/       API, data generation, ML models, and ServiceNow client
dashboard/         Streamlit dashboard
tests/             Unit tests
Dockerfile         API container
dashboard/Dockerfile  Dashboard container
docker-compose.yml Docker orchestration
```

## License

MIT. See `LICENSE`.
