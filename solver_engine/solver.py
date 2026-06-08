from .equations import (
    saturation_pressure, humidity_ratio, enthalpy, entropy,
    dew_point, wet_bulb, specific_volume, degree_of_saturation, dynamic_viscosity
)
from .models import StatePoint, SolvedState, BatchResult
import uuid

class PropertySolver:

    def solve(self, sp: StatePoint) -> SolvedState:
        """Solve thermodynamic properties for a single StatePoint."""
        sp.validate()
        omega = humidity_ratio(sp.T, sp.P, sp.RH)
        h     = enthalpy(sp.T, omega)
        s     = entropy(sp.T, sp.P, omega)
        
        # Calculate new critical and volumetric properties
        t_dew = dew_point(sp.T, sp.RH)
        t_wb  = wet_bulb(sp.T, sp.P, sp.RH)
        vol   = specific_volume(sp.T, sp.P, omega)
        p_v   = sp.RH * saturation_pressure(sp.T)
        mu_s  = degree_of_saturation(sp.T, sp.P, omega)
        visc  = dynamic_viscosity(sp.T, omega)
        
        return SolvedState(
            state_point=sp,
            omega=omega,
            h=h,
            s=s,
            T_dew=t_dew,
            T_wb=t_wb,
            v=vol,
            P_v=p_v,
            mu_saturation=mu_s,
            viscosity=visc
        )

    def solve_batch(self, points: list[StatePoint]) -> BatchResult:
        """
        Solve a list of StatePoints.
        Errors on individual points are caught and logged,
        processing continues for the rest.
        """
        result = BatchResult(
            job_id=str(uuid.uuid4()),
            total=len(points)
        )

        for sp in points:
            try:
                solved = self.solve(sp)
                result.solved_states.append(solved)
                result.processed += 1
            except Exception as e:
                result.errors.append({
                    "sensor_id": sp.sensor_id,
                    "error": str(e)
                })

        return result