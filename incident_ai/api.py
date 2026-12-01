"""FastAPI application for incident prediction and optional ServiceNow access."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from incident_ai.data import generate_tickets
from incident_ai.model import IncidentModel
from incident_ai.servicenow import ServiceNowClient

app = FastAPI(title="AI Incident Prediction & Auto-Resolution Demo", description="Predict incident category and priority, suggest routing and human-reviewed remediation hints.", version="1.0.0")
model = IncidentModel()


class IncidentInput(BaseModel):
    short_description: str = Field(min_length=3, max_length=500)
    description: str = Field(min_length=3, max_length=10_000)


class CreateIncidentInput(IncidentInput):
    priority: str = Field(pattern=r"^P[1-4]$")


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "training_metrics": model.metrics}


@app.get("/metrics")
def metrics() -> dict[str, Any]:
    return {"dataset": "synthetic demo data unless INCIDENT_DATA_CSV is configured", **model.metrics}


@app.post("/predict")
def predict(incident: IncidentInput) -> dict[str, Any]:
    return {"input": incident.model_dump(), "prediction": model.predict(incident.model_dump())}


@app.get("/clusters")
def clusters() -> list[dict[str, Any]]:
    return model.clusters()


@app.get("/synthetic/tickets")
def synthetic_tickets(count: int = 5) -> list[dict[str, str]]:
    if count < 1 or count > 100:
        raise HTTPException(status_code=400, detail="count must be between 1 and 100")
    return generate_tickets(count)


@app.post("/servicenow/sync")
def sync_servicenow(limit: int = 25) -> dict[str, Any]:
    try:
        records = ServiceNowClient().fetch_incidents(limit)
        results = []
        for row in records:
            incident = {"short_description": row.get("short_description") or "Incident without a short description", "description": row.get("description") or row.get("short_description") or "No description provided"}
            results.append({"number": row.get("number"), "prediction": model.predict(incident)})
        return {"count": len(results), "read_only": True, "results": results}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"ServiceNow request failed: {exc}") from exc


@app.post("/servicenow/incidents", status_code=201)
def create_servicenow_incident(incident: CreateIncidentInput) -> dict[str, Any]:
    try:
        result = ServiceNowClient().create_incident(incident.short_description, incident.description, incident.priority)
        return {"created": True, "result": result}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"ServiceNow request failed: {exc}") from exc
