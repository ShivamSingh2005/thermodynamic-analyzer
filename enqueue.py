from redis import Redis
from rq import Queue
import uuid
import random

# Connect to Redis
redis_conn = Redis(host='localhost', port=6379)

# Create a queue called 'sensor-jobs'
q = Queue('sensor-jobs', connection=redis_conn)

def make_fake_sensor_reading():
    """Generate one fake sensor reading."""
    return {
        "job_id": str(uuid.uuid4()),
        "sensor_id": f"SENSOR_{random.randint(1, 10):02d}",
        "T": round(random.uniform(15, 45), 2),    # 15°C to 45°C
        "P": round(random.uniform(95000, 105000)), # pressure in Pa
        "RH": round(random.uniform(0.3, 0.9), 2), # 30% to 90%
        "mass_flow_rate": round(random.uniform(0.5, 5.0), 2)
    }

# Push 10 jobs into the queue
print("Pushing jobs into Redis queue...")

for i in range(3):
    payload = make_fake_sensor_reading()
    job = q.enqueue('worker.solve_job', payload)
    print(f"  Job {i+1} queued → sensor: {payload['sensor_id']}, T: {payload['T']}°C, id: {job.id[:8]}...")

print(f"\nDone. {q.count} jobs waiting in queue.")