from typing import Optional, Tuple
from .models import StatePoint, SolvedState
from .equations import (
    CP_DRY_AIR, CP_VAPOR, H_FG_0C, MOLAR_MASS_RATIO,
    saturation_pressure, humidity_ratio
)
import uuid

class ProcessAnalyzer:
    """
    Thermal systems process analyzer for psychrometric processes
    including Sensible Heating/Cooling, Cooling & Dehumidification,
    and Multi-stream Adiabatic Mixing.
    """

    @staticmethod
    def analyze_process(inlet: SolvedState, outlet: SolvedState, work_input: Optional[float] = None) -> SolvedState:
        """
        Analyze a standard heating/cooling/dehumidification process between two states.
        Populates and returns a new SolvedState with Q, COP, and process_type.
        """
        # Mass flow rate of dry air (kg/s)
        m_dot = inlet.state_point.mass_flow_rate if inlet.state_point.mass_flow_rate is not None else 0.0

        # Enthalpy difference (kJ/kg)
        dh = outlet.h - inlet.h
        
        # Heat transfer rate (kW = kg/s * kJ/kg)
        Q = m_dot * dh if m_dot > 0.0 else 0.0

        # Calculate COP if work input (kW) is supplied and Q is non-zero
        COP = None
        if work_input is not None and work_input > 0.0:
            COP = abs(Q) / work_input

        # Classify process type based on T and omega changes
        dT = outlet.state_point.T - inlet.state_point.T
        d_omega = outlet.omega - inlet.omega

        if abs(d_omega) < 1e-5:
            if dT > 0.0:
                process_type = "Sensible Heating"
            elif dT < 0.0:
                process_type = "Sensible Cooling"
            else:
                process_type = "Isothermal Process"
        else:
            if dT < 0.0 and d_omega < 0.0:
                process_type = "Cooling and Dehumidification"
            elif dT > 0.0 and d_omega > 0.0:
                process_type = "Heating and Humidification"
            elif dT < 0.0 and d_omega > 0.0:
                process_type = "Evaporative Cooling"
            else:
                process_type = "Chemical Dehumidification"

        # Update and return a new SolvedState with process details
        solved_process = SolvedState(
            state_point=outlet.state_point,
            omega=outlet.omega,
            h=outlet.h,
            s=outlet.s,
            T_dew=outlet.T_dew,
            T_wb=outlet.T_wb,
            v=outlet.v,
            P_v=outlet.P_v,
            mu_saturation=outlet.mu_saturation,
            viscosity=outlet.viscosity,
            Q=Q,
            COP=COP,
            process_type=process_type
        )
        return solved_process

    @staticmethod
    def mix_streams(state1: SolvedState, state2: SolvedState) -> SolvedState:
        """
        Perform an exact conservation-of-mass-and-energy adiabatic mixing calculation
        of two incoming moist air streams.
        
        Returns the mixed SolvedState.
        """
        # Get mass flow rates of dry air (default to equal 1.0 kg/s mix if not provided)
        m1 = state1.state_point.mass_flow_rate if state1.state_point.mass_flow_rate is not None else 1.0
        m2 = state2.state_point.mass_flow_rate if state2.state_point.mass_flow_rate is not None else 1.0
        m_total = m1 + m2

        # Energy and moisture balance
        h_mixed = (m1 * state1.h + m2 * state2.h) / m_total
        omega_mixed = (m1 * state1.omega + m2 * state2.omega) / m_total
        
        # Mass-weighted total pressure
        P_mixed = (m1 * state1.state_point.P + m2 * state2.state_point.P) / m_total

        # Analytical solution for temperature T_mixed from enthalpy:
        # h = CP_DRY_AIR * T + omega * (H_FG_0C + CP_VAPOR * T)
        # h = (CP_DRY_AIR + omega * CP_VAPOR) * T + omega * H_FG_0C
        # T = (h - omega * H_FG_0C) / (CP_DRY_AIR + omega * CP_VAPOR)
        T_mixed = (h_mixed - omega_mixed * H_FG_0C) / (CP_DRY_AIR + omega_mixed * CP_VAPOR)

        # Solve for Relative Humidity (RH) from omega and T
        # omega = 0.622 * Pv / (P - Pv) => Pv = omega * P / (0.622 + omega)
        P_vapor_mixed = (omega_mixed * P_mixed) / (MOLAR_MASS_RATIO + omega_mixed)
        P_sat_mixed = saturation_pressure(T_mixed)
        
        # Relative humidity as fraction (max 1.0)
        RH_mixed = min(1.0, max(0.0, P_vapor_mixed / P_sat_mixed))

        # Import PropertySolver inside the method to avoid circular imports
        from .solver import PropertySolver
        
        # Instantiate a new StatePoint for the mixed stream
        mixed_sp = StatePoint(
            sensor_id="MIXED_OUTPUT",
            T=T_mixed,
            P=P_mixed,
            RH=RH_mixed,
            mass_flow_rate=m_total,
            timestamp=state1.state_point.timestamp
        )
        
        # Solve the full thermodynamic properties of the mixed stream
        solver = PropertySolver()
        mixed_solved = solver.solve(mixed_sp)
        
        # Set mixing process attributes
        mixed_solved.Q = 0.0  # Adiabatic mixing has zero net heat transfer from the surroundings
        mixed_solved.process_type = "Adiabatic Mixing"
        
        return mixed_solved
