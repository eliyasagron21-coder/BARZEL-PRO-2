import math
import pandas as pd
from typing import Tuple, Dict
from src.constants import REBAR_WEIGHTS, STANDARD_BAR_LENGTH_CM, TOLERANCE_MIN_PERCENT, TOLERANCE_MAX_PERCENT

def get_nominal_weight_per_meter(diameter: int) -> float:
    """Returns the ISO 4466 nominal weight for a given diameter."""
    return REBAR_WEIGHTS.get(diameter, 0.0)

def calculate_overlap_add_on(length_cm: float, diameter: int, lap_factor: int = 50) -> float:
    """
    Calculates the detailed ADD-ON length required for lap splices if the bar exceeds standard length.
    
    Args:
        length_cm: The geometric length of the continuous element (cm).
        diameter: Bar diameter (mm).
        lap_factor: Multiplier for lap length (e.g. 50*d).
        
    Returns:
        float: The TOTAL additional length (cm) needed for overlaps.
    """
    if length_cm <= STANDARD_BAR_LENGTH_CM:
        return 0.0
    
    # Number of full 12m bars needed
    # Example: 20m bar. 
    # Requires 1 full 12m bar, and then 8m remainder. 
    # Wait, actually it's about connections.
    # 0-12m: 0 laps
    # 12.01-24m: 1 lap
    # 24.01-36m: 2 laps
    
    num_laps = math.floor((length_cm - 0.1) / STANDARD_BAR_LENGTH_CM)
    
    # Lap length in cm = factor * diameter(mm) / 10
    # Because diameter is mm, factor*d gives mm. We need cm.
    lap_length_cm = (lap_factor * diameter) / 10.0
    
    return num_laps * lap_length_cm

def calculate_item_weights(df: pd.DataFrame) -> pd.DataFrame:
    """
    Vectorized calculation of weights for the DataFrame.
    Expects columns: ['diameter', 'length_cm', 'quantity', 'shape_type']
    Returns DataFrame with added columns: ['nominal_weight_kg', 'waste_kg', 'total_weight_kg']
    """
    if df.empty:
        return df

    # Map diameters to weights
    # We use map to apply dictionary to the series
    df['weight_per_m'] = df['diameter'].map(REBAR_WEIGHTS).fillna(0.0)
    
    # 1. Total Geometric Length (Meters)
    # len_cm * qty / 100
    df['total_geo_len_m'] = (df['length_cm'] * df['quantity']) / 100.0
    
    # 2. Overlap Adjustment
    # This acts on the geometric length. If geometric length > 12m, we add laps.
    # Note: Vectorizing the lap function might be tricky with math.floor if not using numpy.
    # We'll use apply for simplicity on the lap logic as it's cleaner to read. 
    # Ideally for performance we use numpy, but for <10k rows apply is instant.
    
    def calc_overlap_row(row):
        return calculate_overlap_add_on(row['length_cm'], row['diameter']) * row['quantity']

    df['overlap_add_on_cm'] = df.apply(calc_overlap_row, axis=1)
    df['overlap_add_on_m'] = df['overlap_add_on_cm'] / 100.0
    
    # 3. Effective Ordered Length
    df['effective_len_m'] = df['total_geo_len_m'] + df['overlap_add_on_m']
    
    # 4. Nominal Weight (Theoretical)
    df['nominal_weight_kg'] = df['effective_len_m'] * df['weight_per_m']
    
    return df

def calculate_waste_totals(df: pd.DataFrame, waste_settings: Dict[str, float]) -> pd.DataFrame:
    """
    Applies waste factors to the dataframe based on shape type.
    """
    if df.empty:
         df['waste_kg'] = 0.0
         return df
         
    # We define a map function for factors
    def get_factor(shape):
        return waste_settings.get_factor(shape)
        
    df['waste_factor'] = df['shape_type'].apply(get_factor)
    df['waste_kg'] = df['nominal_weight_kg'] * df['waste_factor']
    df['total_weight_kg'] = df['nominal_weight_kg'] + df['waste_kg']
    
    return df

def calculate_tolerance_range(nominal_weight: float) -> Tuple[float, float]:
    """
    Returns (min_weight, max_weight) for verification based on manufacturing tolerance.
    """
    min_w = nominal_weight * (1 + (TOLERANCE_MIN_PERCENT / 100.0))
    max_w = nominal_weight * (1 + (TOLERANCE_MAX_PERCENT / 100.0))
    return min_w, max_w
