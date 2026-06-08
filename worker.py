from redis import Redis
from rq import SimpleWorker, Queue
from solver_engine import StatePoint, PropertySolver
import uuid

# Connect to Redis
redis_conn = Redis(host='localhost', port=6379)

def solve_job(payload: dict) -> dict:
    """
    This function is called automatically by the worker
    every time a job arrives from the queue.
    """
    print(f"\n→ Worker picked up job for {payload['sensor_id']}")

    # Step 1: turn the payload into a StatePoint
    sp = StatePoint(
        sensor_id=payload['sensor_id'],
        T=payload['T'],
        P=payload['P'],
        RH=payload['RH'],
        mass_flow_rate=payload.get('mass_flow_rate')
    )

    # Step 2: run your solver on it
    solver = PropertySolver()
    result = solver.solve(sp)

    # Step 3: package the result
    output = {
        "job_id":      payload['job_id'],
        "sensor_id":   result.state_point.sensor_id,
        "T":           result.state_point.T,
        "P":           result.state_point.P,
        "RH":          result.state_point.RH,
        "omega":       round(result.omega, 6),
        "h":           round(result.h, 4),
        "s":           round(result.s, 6),
        "T_dew":       round(result.T_dew, 4),
        "T_wb":        round(result.T_wb, 4),
        "v":           round(result.v, 6),
        "P_v":         round(result.P_v, 4),
        "viscosity":   round(result.viscosity, 8),
        "status":      "completed"
    }

    print(f"✓ Solved → h={output['h']} kJ/kg, T_dew={output['T_dew']}°C")

    # Step 4: store result in Redis
    redis_conn.hset(
        f"results:{payload['job_id']}",
        mapping={k: str(v) for k, v in output.items()}
    )

    return output


# This runs when you start the worker from the terminal
if __name__ == '__main__':
    queue = Queue('sensor-jobs', connection=redis_conn)
    worker = SimpleWorker([queue], connection=redis_conn)

    print("Worker is running. Waiting for jobs...")
    print("Press Ctrl+C to stop.\n")

    worker.work()