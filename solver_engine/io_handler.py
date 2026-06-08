import json
from .models import StatePoint, SolvedState, BatchResult


def load_state_points(filepath: str) -> list[StatePoint]:
    """
    Read a JSON config file and return a list of StatePoints.

    Expected input format:
    {
        "readings": [
            {"sensor_id": "S1", "T": 25.0, "P": 101325, "RH": 0.60, "mass_flow_rate": 2.5},
            {"sensor_id": "S2", "T": 30.0, "P": 101325, "RH": 0.75}
        ]
    }
    """
    with open(filepath, "r") as f:
        data = json.load(f)

    points = []
    for entry in data["readings"]:
        sp = StatePoint(
            sensor_id=entry["sensor_id"],
            T=entry["T"],
            P=entry["P"],
            RH=entry["RH"],
            timestamp=entry.get("timestamp"),
            mass_flow_rate=entry.get("mass_flow_rate")
        )
        points.append(sp)

    return points


def save_batch_result(result: BatchResult, filepath: str) -> None:
    """
    Write a BatchResult to a JSON output file.
    """
    output = {
        "job_id": result.job_id,
        "total": result.total,
        "processed": result.processed,
        "success_rate": round(result.success_rate, 4),
        "results": [
            {
                "sensor_id": ss.state_point.sensor_id,
                "timestamp": ss.state_point.timestamp,
                "mass_flow_rate": ss.state_point.mass_flow_rate,
                "T":     ss.state_point.T,
                "P":     ss.state_point.P,
                "RH":    ss.state_point.RH,
                "omega": round(ss.omega, 6),
                "h":     round(ss.h, 4),
                "s":     round(ss.s, 6),
                "T_dew": round(ss.T_dew, 2),
                "T_wb":  round(ss.T_wb, 2),
                "v":     round(ss.v, 4),
                "P_v":   round(ss.P_v, 1),
                "mu_saturation": round(ss.mu_saturation, 4),
                "viscosity": round(ss.viscosity, 8),
                "Q":     round(ss.Q, 3) if ss.Q is not None else None,
                "COP":   round(ss.COP, 2) if ss.COP is not None else None,
                "process_type": ss.process_type
            }
            for ss in result.solved_states
        ],
        "errors": result.errors
    }

    with open(filepath, "w") as f:
        json.dump(output, f, indent=2)