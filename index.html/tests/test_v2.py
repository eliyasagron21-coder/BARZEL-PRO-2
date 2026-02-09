import unittest
from src.parser import InputParser
from src.shapes import SHAPE_LIBRARY

class TestIronCalc2(unittest.TestCase):
    
    def test_shape_51(self):
        """Test Stirrup (51) calculation."""
        shape = SHAPE_LIBRARY["51"]
        # A=20, B=50
        # Formula: 2(A+B) + 14
        length = shape.calc_formula({"A": 20, "B": 50})
        expected = 2 * (20 + 50) + 14
        self.assertEqual(length, expected)

    def test_parser_explicit_qty(self):
        """Scenario A: 4Φ16 L=850"""
        res = InputParser.parse("4Φ16 L=850")
        self.assertEqual(res["quantity"], 4)
        self.assertEqual(res["diameter"], 16)
        self.assertEqual(res["length_cm"], 850.0)
        self.assertFalse(res.get("quantity_calculated_from_spacing", False))

    def test_parser_spacing(self):
        """Scenario B: Φ10@15 L=300"""
        res = InputParser.parse("Φ10@15 L=300")
        self.assertEqual(res["diameter"], 10)
        self.assertEqual(res["spacing_cm"], 15)
        # Qty = ceil(300/15) + 1 = 20 + 1 = 21
        self.assertEqual(res["quantity"], 21)
        self.assertTrue(res["quantity_calculated_from_spacing"])

    def test_parser_multiplier(self):
        """Test 2X..."""
        res = InputParser.parse("2X Φ12 L=100")
        self.assertEqual(res["quantity"], 2)
        self.assertEqual(res["diameter"], 12)

if __name__ == "__main__":
    unittest.main()
