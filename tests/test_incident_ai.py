"""Basic behavior and safety tests."""

import unittest

from fastapi.testclient import TestClient

from incident_ai.api import app
from incident_ai.data import generate_tickets
from incident_ai.model import IncidentModel


class IncidentModelTests(unittest.TestCase):
    def test_synthetic_generation_is_reproducible(self):
        self.assertEqual(generate_tickets(5, 12), generate_tickets(5, 12))

    def test_model_returns_routing_and_review_fields(self):
        model = IncidentModel(generate_tickets(300, 11), seed=11)
        output = model.predict({"short_description": "VPN connection unavailable", "description": "Several users cannot connect to the corporate VPN; work is blocked for a team."})
        self.assertEqual(output["category"], "network")
        self.assertIn(output["priority"], {"P1", "P2", "P3", "P4"})
        self.assertTrue(output["human_review_required"])
        self.assertTrue(output["assignment_group"])


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    def test_predict(self):
        response = self.client.post("/predict", json={"short_description": "VPN connection unavailable", "description": "Remote users cannot connect to the VPN."})
        self.assertEqual(response.status_code, 200)
        self.assertIn("prediction", response.json())

    def test_synthetic_count_validation(self):
        self.assertEqual(self.client.get("/synthetic/tickets?count=0").status_code, 400)


if __name__ == "__main__":
    unittest.main()
