import math

# --- Thermodynamic Constants ---
# Specific heat capacity of dry air at constant pressure [kJ/kg·K]
CP_DRY_AIR = 1.006

# Specific heat capacity of water vapor at constant pressure [kJ/kg·K]
CP_VAPOR = 1.86

# Latent heat of vaporization of water at 0°C [kJ/kg]
H_FG_0C = 2501.0

# Gas constant for dry air [kJ/kg·K]
R_DRY_AIR = 0.287

# Gas constant for dry air in J/kg·K (used for specific volume)
R_DRY_AIR_J = 287.055

# Gas constant for water vapor [kJ/kg·K]
R_VAPOR = 0.4615

# Standard reference conditions
T_REF_C = 0.0          # Reference temperature in Celsius [°C]
P_REF_PA = 101325.0     # Reference atmospheric pressure [Pa]
MOLAR_MASS_RATIO = 0.622 # Ratio of molecular weight of water to dry air

# Coefficients for Hyland-Wexler formulation for saturation pressure of water vapor over liquid water
# Valid for temperatures from 0 to 200 °C
C1 = -2.8365744e3
C2 = -6.028076559e3
C3 = 1.954263612e1
C4 = -2.737830188e-2
C5 = 1.6261698e-5
C6 = 7.0229056e-10
C7 = -1.8680009e-13
C8 = 2.7150305
KELVIN_OFFSET = 273.15


def saturation_pressure(T_celsius: float) -> float:
    """Saturation pressure of water vapor in Pascals using Hyland-Wexler formulation."""
    T = T_celsius + KELVIN_OFFSET
    ln_psat = (
        C1 / T**2
        + C2 / T
        + C3
        + C4 * T
        + C5 * T**2
        + C6 * T**3
        + C7 * T**4
        + C8 * math.log(T)
    )
    return math.exp(ln_psat)


def humidity_ratio(T_celsius: float, P_total: float, RH: float) -> float:
    """Humidity ratio ω in kg_water/kg_dry_air."""
    P_sat = saturation_pressure(T_celsius)
    P_vapor = RH * P_sat
    # Guard against division by zero or negative ratio if P_vapor >= P_total
    if P_vapor >= P_total:
        raise ValueError(
            f"Vapor pressure ({P_vapor:.1f} Pa) meets or exceeds total pressure ({P_total:.1f} Pa). "
            "Moist air cannot exist under these conditions (boiling/superheated steam state)."
        )
    return MOLAR_MASS_RATIO * P_vapor / (P_total - P_vapor)


def enthalpy(T_celsius: float, omega: float) -> float:
    """Specific enthalpy h in kJ/kg_dry_air."""
    return CP_DRY_AIR * T_celsius + omega * (H_FG_0C + CP_VAPOR * T_celsius)


def entropy(T_celsius: float, P_total: float, omega: float,
            T_ref: float = T_REF_C, P_ref: float = P_REF_PA) -> float:
    """Specific entropy s in kJ/kg·K."""
    T  = T_celsius + KELVIN_OFFSET
    T0 = T_ref + KELVIN_OFFSET
    s_dry   = CP_DRY_AIR * math.log(T / T0) - R_DRY_AIR * math.log(P_total / P_ref)
    s_vapor = omega * (CP_VAPOR * math.log(T / T0)  - R_VAPOR * math.log(P_total / P_ref))
    return s_dry + s_vapor


def dew_point(T_celsius: float, RH: float) -> float:
    """Dew point temperature in Celsius calculated iteratively via bisection."""
    P_sat_T = saturation_pressure(T_celsius)
    P_v = RH * P_sat_T
    
    # Guard boundaries
    if RH >= 0.999:
        return T_celsius
    if P_v <= saturation_pressure(-50.0):
        return -50.0
    
    # Bisection search for P_sat(T_dew) = P_v
    a = -50.0
    b = T_celsius
    for _ in range(30):
        mid = (a + b) / 2.0
        P_sat_mid = saturation_pressure(mid)
        if abs(P_sat_mid - P_v) < 0.1:  # 0.1 Pascal tolerance
            return mid
        if P_sat_mid < P_v:
            a = mid
        else:
            b = mid
    return (a + b) / 2.0


def wet_bulb(T_celsius: float, P_total: float, RH: float) -> float:
    """Wet bulb temperature in Celsius using ASHRAE adiabatic saturation energy balance."""
    if RH >= 0.999:
        return T_celsius
    
    omega = humidity_ratio(T_celsius, P_total, RH)
    T_d = dew_point(T_celsius, RH)
    
    # Bisection bounds: T_dew <= T_wb <= T
    a = T_d
    b = T_celsius
    
    def f(twb: float) -> float:
        omega_s_twb = humidity_ratio(twb, P_total, 1.0)
        h_liquid = 4.186 * twb  # Liquid water enthalpy: ~4.186 kJ/kg·K
        h_current = CP_DRY_AIR * T_celsius + omega * (H_FG_0C + CP_VAPOR * T_celsius)
        h_sat_twb = CP_DRY_AIR * twb + omega_s_twb * (H_FG_0C + CP_VAPOR * twb)
        # ASHRAE adiabatic saturation energy balance equation
        return h_current + (omega_s_twb - omega) * h_liquid - h_sat_twb

    # Guard boundaries
    fa = f(a)
    fb = f(b)
    if abs(fa) < 1e-4:
        return a
    if abs(fb) < 1e-4:
        return b
    
    # Bisection iteration
    for _ in range(30):
        mid = (a + b) / 2.0
        f_mid = f(mid)
        if abs(f_mid) < 1e-4:
            return mid
        if f_mid > 0:
            a = mid
        else:
            b = mid
    return (a + b) / 2.0


def specific_volume(T_celsius: float, P_total: float, omega: float) -> float:
    """Specific volume v in m3/kg of dry air."""
    T_k = T_celsius + KELVIN_OFFSET
    return (R_DRY_AIR_J * T_k * (1.0 + 1.6078 * omega)) / P_total


def degree_of_saturation(T_celsius: float, P_total: float, omega: float) -> float:
    """Degree of saturation (ratio of humidity ratio to saturation humidity ratio)."""
    omega_sat = humidity_ratio(T_celsius, P_total, 1.0)
    if omega_sat <= 0:
        return 0.0
    return min(1.0, max(0.0, omega / omega_sat))


def dynamic_viscosity(T_celsius: float, omega: float) -> float:
    """Dynamic viscosity of moist air in Pa·s using Herning and Zipperer mixture rule."""
    T_k = T_celsius + KELVIN_OFFSET
    
    # Dry air dynamic viscosity (power-law)
    mu_da = 1.716e-5 * (T_k / 273.15) ** 0.666
    
    # Water vapor dynamic viscosity (power-law)
    mu_wv = 1.12e-5 * (T_k / 350.0) ** 1.15
    
    # Mole fractions
    x_wv = omega / (omega + MOLAR_MASS_RATIO)
    x_da = 1.0 - x_wv
    
    # Sqrt of molecular weights: sqrt(M_da=28.97), sqrt(M_wv=18.015)
    sqrt_m_da = 5.3824
    sqrt_m_wv = 4.2444
    
    num = x_da * mu_da * sqrt_m_da + x_wv * mu_wv * sqrt_m_wv
    den = x_da * sqrt_m_da + x_wv * sqrt_m_wv
    
    return num / den