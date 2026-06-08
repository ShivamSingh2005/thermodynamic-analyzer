"""
Job payload schema — the contract between producer and consumer.
Defines the exact structure of data that flows through the Redis queue.
"""
from dataclasses import dataclass
import uuid
from datetime import datetime, timezone


@dataclass
class JobPayload:
    """
    Schema for a single job pushed into the Redis queue.

    The producer creates this, serializes it to a dict, and enqueues it.
    The worker deserializes it, processes the readings, and stores results.
    """
    job_id: str
    sensor_id: str
    readings: list[dict]       # Each dict: {"T": 25.0, "P": 101325, "RH": 0.60}
    submitted_at: str
    status: str = "pending"    # pending -> processing -> completed / failed

    @staticmethod
    def create(sensor_id: str, readings: list[dict]) -> "JobPayload":
        """Factory method to create a new job with auto-generated ID and timestamp."""
        return JobPayload(
            job_id=str(uuid.uuid4()),
            sensor_id=sensor_id,
            readings=readings,
            submitted_at=datetime.now(timezone.utc).isoformat()
        )
