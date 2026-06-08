from solver_engine import StatePoint, PropertySolver, ProcessAnalyzer
from solver_engine import load_state_points, save_batch_result

# --- Manual quick test (no pytest needed) ---

# Test 1: single point
sp = StatePoint(sensor_id="TEST_01", T=25.0, P=101325, RH=0.60, mass_flow_rate=1.5)
solver = PropertySolver()
result = solver.solve(sp)

print("=== Single Point Test ===")
print(f"Temperature         : {result.state_point.T} C")
print(f"Humidity ratio omega: {result.omega:.6f} kg/kg")
print(f"Enthalpy h          : {result.h:.4f} kJ/kg")
print(f"Entropy s           : {result.s:.6f} kJ/kg.K")
print(f"Dew Point Temp T_dew: {result.T_dew:.2f} C")
print(f"Wet Bulb Temp T_wb  : {result.T_wb:.2f} C")
print(f"Specific Volume v   : {result.v:.4f} m3/kg")
print(f"Vapor Pressure P_v  : {result.P_v:.1f} Pa")
print(f"Saturation Degree mu: {result.mu_saturation:.4f}")
print(f"Dynamic Viscosity   : {result.viscosity:.4e} Pa.s")

# Test 2: batch
print("\n=== Batch Test ===")
points = [
    StatePoint("S1", T=25, P=101325, RH=0.60, mass_flow_rate=1.2),
    StatePoint("S2", T=35, P=101325, RH=0.80, mass_flow_rate=2.0),
    StatePoint("S3", T=15, P=95000,  RH=0.45, mass_flow_rate=0.8),
    StatePoint("S4", T=999, P=101325, RH=0.60, validate_on_init=False),  # intentionally invalid
]
batch = solver.solve_batch(points)
print(f"Total submitted : {batch.total}")
print(f"Successfully solved : {batch.processed}")
print(f"Errors : {len(batch.errors)}")
print(f"Failed sensor : {batch.errors[0]['sensor_id']} — {batch.errors[0]['error']}")

# Test 3: JSON round-trip
print("\n=== JSON Round-trip Test ===")
points_from_file = load_state_points("input.json")
file_batch = solver.solve_batch(points_from_file)
save_batch_result(file_batch, "output.json")
print(f"Read {len(points_from_file)} points from input.json")
print(f"Wrote results to output.json")
print(f"Success rate: {file_batch.success_rate * 100:.1f}%")

# Test 4: Thermal Process Analysis
print("\n=== Thermal Process Analysis Test ===")
sp_inlet = StatePoint("AHU_Inlet", T=20.0, P=101325, RH=0.50, mass_flow_rate=2.5)
sp_outlet = StatePoint("AHU_Outlet", T=35.0, P=101325, RH=0.2077, mass_flow_rate=2.5)

inlet_state = solver.solve(sp_inlet)
outlet_state = solver.solve(sp_outlet)

# Process analysis with a compressor/heater drawing 6.0 kW of electrical work
heating_process = ProcessAnalyzer.analyze_process(inlet_state, outlet_state, work_input=6.0)

print(f"Process Classification : {heating_process.process_type}")
print(f"Mass Flow Rate         : {heating_process.state_point.mass_flow_rate} kg/s")
print(f"Thermal Capacity (Q)   : {heating_process.Q:.3f} kW")
print(f"Electrical Work Input  : 6.0 kW")
print(f"Efficiency Metric (COP): {heating_process.COP:.2f}")

# Test 5: Multi-stream Adiabatic Mixing
print("\n=== Stream Adiabatic Mixing Test ===")
sp_fresh = StatePoint("Fresh_Air", T=35.0, P=101325, RH=0.60, mass_flow_rate=1.0)
sp_return = StatePoint("Return_Air", T=22.0, P=101325, RH=0.50, mass_flow_rate=3.0)

fresh_solved = solver.solve(sp_fresh)
return_solved = solver.solve(sp_return)

mixed_solved = ProcessAnalyzer.mix_streams(fresh_solved, return_solved)

print(f"Mixed Stream Name      : {mixed_solved.state_point.sensor_id}")
print(f"Mixed Temperature      : {mixed_solved.state_point.T:.2f} C")
print(f"Mixed Rel Humidity (RH): {mixed_solved.state_point.RH * 100:.1f} %")
print(f"Mixed Humidity Ratio   : {mixed_solved.omega:.6f} kg/kg")
print(f"Total Mixed Mass Flow  : {mixed_solved.state_point.mass_flow_rate:.1f} kg/s")
print(f"Process Classification : {mixed_solved.process_type}")
print(f"Net Heat Loss (Q)      : {mixed_solved.Q} kW (Adiabatic)")