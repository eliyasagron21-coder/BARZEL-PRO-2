from dataclasses import dataclass, field
from typing import Optional
import uuid

@dataclass
class RebarItem:
    """Class representing a single line item of Rebar (Bar Bending Schedule Item)."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    element_label: str = ""       # e.g., "Beam 205"
    diameter: int = 0             # e.g., 12
    length_cm: float = 0.0        # e.g., 280.0
    quantity: int = 1             # e.g., 140
    shape_type: str = "ישר"  # "ישר", "כפוף", "מיוחד"
    
    # Optional / Advanced
    location: str = ""            # e.g. "Floor 1"
    
    def __post_init__(self):
        # Basic validation can go here
        if self.quantity < 0:
            self.quantity = 0
            
    @property
    def total_length_m(self) -> float:
        """Total theoretical length in meters (Length * Qty)."""
        return (self.length_cm / 100.0) * self.quantity

@dataclass
class WasteSettings:
    """Settings for waste calculation."""
    straight_factor: float = 0.03
    bent_factor: float = 0.05
    complex_factor: float = 0.10
    
    def get_factor(self, shape_type: str) -> float:
        if shape_type == "ישר":
            return self.straight_factor
        elif shape_type == "כפוף":
            return self.bent_factor
        elif shape_type == "מיוחד":
            return self.complex_factor
        return 0.03 # Default fallback
