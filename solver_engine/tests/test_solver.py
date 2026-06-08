import pytest
from solver_engine import StatePoint, PropertySolver
from solver_engine.equations import saturation_pressure, humidity_ratio, enthalpy

# --- equations tests ---

def test_psat_at_0C():
    assert abs(saturation_pressure(0) - 611.0) < 5

def test_psat_at_20C():
    assert abs(saturation_pressure(20) - 2338.0) < 20

def test_psat_at_100C():
    assert abs(saturation_pressure(100) - 101325.0) < 500

def test_dry_air_zero_omega():
    assert humidity_ratio(25, 101325, 0.0) == 0.0

def test_humidity_ratio_typical():
    omega = humidity_ratio(25, 101325, 0.60)
    assert abs(omega - 0.0119) < 0.001

# --- ASHRAE reference value tests ---

def test_enthalpy_ashrae_reference():
    # ASHRAE: at 25°C, 60% RH → h ≈ 55.4 kJ/kg
    omega = humidity_ratio(25, 101325, 0.60)
    h = enthalpy(25, omega)
    assert abs(h - 55.4) < 0.5

def test_enthalpy_dry_air():
    # pure dry air: h = 1.006 * T
    h = enthalpy(25, 0.0)
    assert abs(h - 25.15) < 0.05

# --- StatePoint validation tests ---

def test_invalid_temperature():
    with pytest.raises(ValueError):
        StatePoint(sensor_id="S1", T=999, P=101325, RH=0.5)

def test_invalid_rh():
    with pytest.raises(ValueError):
        StatePoint(sensor_id="S1", T=25, P=101325, RH=1.5)

def test_vapor_pressure_exceeds_total_pressure():
    # At T=100C, P_sat ≈ 101325 Pa. If RH=1.0 and P is low (e.g. 50000 Pa), it's invalid.
    with pytest.raises(ValueError):
        StatePoint(sensor_id="S1", T=100, P=50000, RH=1.0)

# --- full solve test ---

def test_full_solve():
    sp = StatePoint(sensor_id="S1", T=25, P=101325, RH=0.60)
    result = PropertySolver().solve(sp)
    assert result.h > 0
    assert result.s > 0
    assert result.omega > 0

def test_batch_solve_with_bad_point():
    points = [
        StatePoint("S1", T=25,  P=101325, RH=0.60),
        StatePoint("S2", T=999, P=101325, RH=0.60, validate_on_init=False),  # invalid
        StatePoint("S3", T=30,  P=101325, RH=0.50),
    ]
    result = PropertySolver().solve_batch(points)
    assert result.processed == 2
    assert len(result.errors) == 1
    assert result.errors[0]["sensor_id"] == "S2"


# --- Extended features and thermal process tests ---

from solver_engine import ProcessAnalyzer
from solver_engine.equations import dew_point, wet_bulb, specific_volume, dynamic_viscosity

def test_dew_point_typical():
    # At 25C, 60% RH, 101325 Pa -> T_dew should be around 16.5 C
    tdew = dew_point(25.0, 0.60)
    assert abs(tdew - 16.5) < 0.5

def test_wet_bulb_typical():
    # At 25C, 60% RH, 101325 Pa -> T_wb should be around 19.5 C
    twb = wet_bulb(25.0, 101325.0, 0.60)
    assert abs(twb - 19.5) < 0.5

def test_specific_volume():
    # At 25C, 60% RH, 101325 Pa -> specific volume should be ~ 0.86 m3/kg
    omega = 0.0119
    vol = specific_volume(25.0, 101325.0, omega)
    assert abs(vol - 0.86) < 0.02

def test_dynamic_viscosity():
    # Dynamic viscosity of air is around 1.84 x 10^-5 Pa.s
    visc = dynamic_viscosity(25.0, 0.0119)
    assert abs(visc - 1.84e-5) < 0.1e-5

def test_process_analyzer_sensible():
    # Sensible heating process
    # 2 kg/s dry air heated from 20C, 50% RH to 35C, same omega (RH=0.2077 at 35C matches omega_inlet)
    solver = PropertySolver()
    sp1 = StatePoint("Inlet", T=20, P=101325, RH=0.50, mass_flow_rate=2.0)
    sp2 = StatePoint("Outlet", T=35, P=101325, RH=0.2077, mass_flow_rate=2.0)
    
    inlet = solver.solve(sp1)
    outlet = solver.solve(sp2)
    
    solved_process = ProcessAnalyzer.analyze_process(inlet, outlet, work_input=5.0)
    
    assert solved_process.Q > 0.0  # Heating has Q > 0
    assert solved_process.COP is not None
    assert solved_process.COP > 1.0
    assert solved_process.process_type == "Sensible Heating"

def test_stream_mixing():
    # Stream 1: 1 kg/s at 20C, 50% RH
    # Stream 2: 2 kg/s at 35C, 40% RH
    solver = PropertySolver()
    sp1 = StatePoint("Stream1", T=20, P=101325, RH=0.50, mass_flow_rate=1.0)
    sp2 = StatePoint("Stream2", T=35, P=101325, RH=0.40, mass_flow_rate=2.0)
    
    s1 = solver.solve(sp1)
    s2 = solver.solve(sp2)
    
    mixed = ProcessAnalyzer.mix_streams(s1, s2)
    
    assert mixed.state_point.mass_flow_rate == 3.0
    # Mixed temperature should be between 20C and 35C (closer to 35C since mass flow rate is double)
    assert 20.0 < mixed.state_point.T < 35.0
    assert abs(mixed.state_point.T - 30.0) < 2.0  # approximate mix temperature
    assert mixed.process_type == "Adiabatic Mixing"
    assert mixed.Q == 0.0