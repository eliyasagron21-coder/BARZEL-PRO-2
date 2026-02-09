import sys
import os
import pandas as pd
import unittest

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.logic import calculate_item_weights, calculate_waste_totals, calculate_overlap_add_on
from src.constants import REBAR_WEIGHTS

class TestIronCalcLogic(unittest.TestCase):
    
    def test_basic_weight(self):
        """Test that 1000m of Diameter 10 is 617kg (approx)."""
        # Dia 10 is 0.617 kg/m
        # 1000m = 617kg
        df = pd.DataFrame([{
            "diameter": 10,
            "length_cm": 100.0, # 1m
            "quantity": 1000,   # 1000 items of 1m = 1000m total
            "shape_type": "Straight"
        }])
        
        res = calculate_item_weights(df)
        self.assertAlmostEqual(res['nominal_weight_kg'].iloc[0], 617.0, places=1)

    def test_overlap_logic(self):
        """Test overlap addition for long bars (>12m)."""
        # Case 1: 12m bar. Should be 0 overlap.
        add_on_12m = calculate_overlap_add_on(1200.0, 20)
        self.assertEqual(add_on_12m, 0.0)
        
        # Case 2: 20m bar, Dia 20.
        # Should have 1 lap. Lap length = 50 * 20mm = 1000mm = 100cm.
        add_on_20m = calculate_overlap_add_on(2000.0, 20)
        self.assertEqual(add_on_20m, 100.0) # 1 meter added
        
    def test_waste_logic(self):
        """Test waste factors."""
        df = pd.DataFrame([
            {"diameter": 10, "length_cm": 100, "quantity": 100, "shape_type": "Straight"}, # 100m => 61.7kg
            {"diameter": 10, "length_cm": 100, "quantity": 100, "shape_type": "Bent"},     # 100m => 61.7kg
        ])
        
        df = calculate_item_weights(df)
        waste_settings = {"Straight": 0.03, "Bent": 0.05}
        
        res = calculate_waste_totals(df, waste_settings)
        
        # Straight: 61.7 * 0.03 = 1.851
        self.assertAlmostEqual(res['waste_kg'].iloc[0], 1.851, places=2)
        
        # Bent: 61.7 * 0.05 = 3.085
        self.assertAlmostEqual(res['waste_kg'].iloc[1], 3.085, places=2)

if __name__ == '__main__':
    unittest.main()
