from redis import Redis
from solver_engine import StatePoint, PropertySolver
import json
import time

import os
redis_conn = Redis(
    host=os.environ.get('REDIS_HOST', 'localhost'),
    port=int(os.environ.get('REDIS_PORT', 6379)),
    socket_timeout=10,
    socket_connect_timeout=10,
    retry_on_timeout=True
)
solver = PropertySolver()

print("Raw worker running. Waiting for jobs...")
print("Press Ctrl+C to stop.\n")

while True:
    try:
        job_data = redis_conn.blpop('sensor-jobs-raw', timeout=30)

        if job_data is None:
            continue

    except Exception as e:
        print(f"Connection timeout, reconnecting... {e}")
        time.sleep(1)
        continue

    _, raw = job_data
    payload = json.loads(raw)

    sensor_id = payload.get('sensor_id', 'UNKNOWN')
    print(f"→ Processing job for {sensor_id}")

    try:
        sp = StatePoint(
            sensor_id=payload.get('sensor_id', 'UNKNOWN'),
            T=payload['T'],
            P=payload['P'],
            RH=payload['RH'],
            mass_flow_rate=payload.get('mass_flow_rate')
        )

        result = solver.solve(sp)

        output = {
            "job_id":    payload['job_id'],
            "batch_id":  payload['batch_id'],
            "sensor_id": payload.get('sensor_id', 'UNKNOWN'),
            "T":         result.state_point.T,
            "RH":        result.state_point.RH,
            "omega":     round(result.omega, 6),
            "h":         round(result.h, 4),
            "s":         round(result.s, 6),
            "T_dew":     round(result.T_dew, 4),
            "T_wb":      round(result.T_wb, 4),
            "v":         round(result.v, 6),
            "P_v":       round(result.P_v, 4),
            "status":    "completed"
        }

        # Store result in Redis
        redis_conn.hset(
            f"results:{payload['job_id']}:{payload['batch_id']}",
            mapping={k: str(v) for k, v in output.items()}
        )

        # Update batch progress counter
        redis_conn.hincrby(f"batch:{payload['batch_id']}", 'processed', 1)

        print(f"✓ Done → h={output['h']} kJ/kg, T_dew={output['T_dew']}°C")

    except Exception as e:
        print(f"✗ Error: {e}")
        redis_conn.hincrby(f"batch:{payload['batch_id']}", 'processed', 1)