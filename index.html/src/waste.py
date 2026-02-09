from typing import List, Dict, Any
from src.constants import STANDARD_BAR_LENGTH_CM

def optimize_cuts(required_lengths_cm: List[float], standard_length_cm: float = STANDARD_BAR_LENGTH_CM) -> Dict[str, Any]:
    """
    Implements a First Fit Decreasing (FFD) algorithm for 1D Bin Packing.
    
    Args:
        required_lengths_cm: List of lengths needed (e.g. [340, 340, 420]).
        standard_length_cm: The source bar length (typically 1200 cm).
        
    Returns:
        Dict containing:
        - 'bins': List of lists, where each inner list represents a standard bar and its cuts.
        - 'num_bars': Total standard bars needed.
        - 'waste_cm': Total offcuts length.
        - 'waste_percent': Percentage of material wasted.
    """
    if not required_lengths_cm:
        return {
            'bins': [],
            'num_bars': 0,
            'waste_cm': 0.0,
            'waste_percent': 0.0
        }
        
    # Sort lengths in descending order (Crucial for FFD)
    items = sorted(required_lengths_cm, reverse=True)
    
    bins = []  # List of lists containing items in each bin
    bin_space = [] # Remaining space in each bin
    
    for item in items:
        # Sanity check: if item > standard, it's logically impossible (or needs overlapping which is handled upstream)
        # We assume upstream logic split >12m bars already, but robustness check:
        if item > standard_length_cm:
            # In a real app we might raise error or split it. 
            # For now we treat it as requiring a dedicated bar + overflow (simplified)
            # But strictly speaking, the overlap logic should describe discrete PHYSICAL pieces.
            pass

        placed = False
        for i, space in enumerate(bin_space):
            if space >= item:
                bins[i].append(item)
                bin_space[i] -= item
                placed = True
                break
        
        if not placed:
            # Open new bin
            bins.append([item])
            bin_space.append(standard_length_cm - item)
            
    total_used_length = sum(required_lengths_cm)
    total_source_length = len(bins) * standard_length_cm
    total_waste = total_source_length - total_used_length
    waste_pct = (total_waste / total_source_length) * 100 if total_source_length > 0 else 0
    
    return {
        'bins': bins,
        'num_bars': len(bins),
        'waste_cm': total_waste,
        'waste_percent': waste_pct
    }
