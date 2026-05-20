from __future__ import annotations

import random
from datetime import UTC, datetime, timedelta

from locust import HttpUser, between, task


class MeasurementsUser(HttpUser):
    wait_time = between(0.1, 1.0)

    def on_start(self) -> None:
        email = f"locust-{random.randint(1, 10_000_000)}@example.com"
        user_response = self.client.post(
            "/api/v1/users",
            json={"name": "Locust User", "email": email},
        )
        user_response.raise_for_status()
        self.user_id = user_response.json()["id"]

        device_response = self.client.post(
            f"/api/v1/users/{self.user_id}/devices",
            json={"name": f"sensor-{random.randint(1, 1000)}"},
        )
        device_response.raise_for_status()
        self.device_id = device_response.json()["id"]

    @task(20)
    def ingest_batch(self) -> None:
        now = datetime.now(UTC)
        measurements = [
            {
                "ts": (now + timedelta(microseconds=index)).isoformat(),
                "x": random.uniform(-10, 10),
                "y": random.uniform(-10, 10),
                "z": random.uniform(-10, 10),
            }
            for index in range(20)
        ]
        self.client.post(
            f"/api/v1/devices/{self.device_id}/measurements/batch",
            json={"measurements": measurements},
        )

    @task(1)
    def request_device_analytics(self) -> None:
        response = self.client.post(
            f"/api/v1/devices/{self.device_id}/analytics",
            json={},
        )
        if response.status_code == 202:
            task_id = response.json()["task_id"]
            self.client.get(f"/api/v1/analytics/{task_id}", name="/api/v1/analytics/{task_id}")
