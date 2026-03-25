from dataclasses import dataclass
from typing import Dict


@dataclass
class FarmInput:
    land_acres: float
    water_units: float
    budget: float
    risk_tolerance: float

    @classmethod
    def from_payload(cls, payload: Dict) -> "FarmInput":
        return cls(
            land_acres=float(payload.get("land_acres", 0)),
            water_units=float(payload.get("water_units", 0)),
            budget=float(payload.get("budget", 0)),
            risk_tolerance=float(payload.get("risk_tolerance", 0.5)),
        )
