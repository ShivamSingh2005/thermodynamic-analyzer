from dataclasses import dataclass, field
from typing import Optional
from .equations import saturation_pressure

@dataclass(frozen=True)
class StatePoint:
    """
    Raw sensor reading for one data point.
    frozen=True means it cannot be modified after creation.
    """
    sensor_id: str
    T: float          # Temperature in Celsius
    P: float          # Pressure in Pascals
    RH: float         # Relative humidity as fraction (0.0 to 1.0)
    timestamp: Optional[str] = None
    mass_flow_rate: Optional[float] = None
    validate_on_init: bool = field(default=True, repr=False, compare=False)

    def __post_init__(self):
        if self.validate_on_init:
            self.validate()

    def validate(self):
        """Raise ValueError if readings are physically impossible."""
        if not (-50 <= self.T <= 200):
            raise ValueError(f"Temperature {self.T} out of range (-50 to 200°C)")
        if not (10000 <= self.P <= 200000):
            raise ValueError(f"Pressure {self.P} out of range (10k to 200k Pa)")
        if not (0.0 <= self.RH <= 1.0):
            raise ValueError(f"RH {self.RH} must be between 0.0 and 1.0")
        if self.mass_flow_rate is not None and self.mass_flow_rate < 0.0:
            raise ValueError(f"Mass flow rate {self.mass_flow_rate} cannot be negative.")
        
        # Guard against vapor pressure exceeding total pressure (boiling singularity)
        p_sat = saturation_pressure(self.T)
        if self.RH * p_sat >= self.P:
            raise ValueError(
                f"Vapor pressure ({self.RH * p_sat:.1f} Pa) cannot exceed total pressure ({self.P:.1f} Pa)."
            )


@dataclass
class SolvedState:
    """
    Computed thermodynamic properties for one StatePoint.
    """
    state_point: StatePoint
    omega: float             # Humidity ratio in kg/kg
    h: float                 # Specific enthalpy in kJ/kg
    s: float                 # Specific entropy in kJ/kg·K
    T_dew: float             # Dew point temperature in Celsius
    T_wb: float              # Wet bulb temperature in Celsius
    v: float                 # Specific volume in m3/kg of dry air
    P_v: float               # Vapor pressure in Pascals
    mu_saturation: float     # Degree of saturation
    viscosity: float         # Dynamic viscosity of moist air in Pa·s
    Q: Optional[float] = None # Heat transfer rate in kW
    COP: Optional[float] = None # Coefficient of performance
    process_type: Optional[str] = None # Process type description


@dataclass
class BatchResult:
    """
    Result of solving an entire batch of StatePoints.
    """
    job_id: str
    solved_states: list[SolvedState] = field(default_factory=list)
    errors: list[dict] = field(default_factory=list)
    total: int = 0
    processed: int = 0

    @property
    def success_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return self.processed / self.total