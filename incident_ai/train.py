"""Train model and print holdout metrics."""

import json

from incident_ai.model import IncidentModel

if __name__ == "__main__":
    trained = IncidentModel()
    print(json.dumps({"note": "Holdout metrics are not a real-world performance guarantee.", **trained.metrics}, indent=2))
