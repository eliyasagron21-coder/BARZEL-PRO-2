# ISO 4466 Part 3 - Standard Weights and Data
# Author: IronCalc Team

# Rebar Standard Weights (Bar Diameter (mm) -> Nominal Weight (kg/m))
REBAR_WEIGHTS = {
    6: 0.222,
    8: 0.395,
    10: 0.617,
    12: 0.888,
    14: 1.210,
    16: 1.580,
    18: 2.000,
    20: 2.470,
    22: 2.980,  # Less common availability
    25: 3.850,
    28: 4.831,
    32: 6.310
}

# Supported Diameters List
VALID_DIAMETERS = list(REBAR_WEIGHTS.keys())

# Standard Bar Length (meters) - Usually 12m in Israel
STANDARD_BAR_LENGTH_M = 12.0
STANDARD_BAR_LENGTH_CM = 1200.0

# Initial Default Waste Factors (User can override in UI)
WASTE_FACTORS = {
    "ישר": 0.03,    # 3% for straight bars
    "כפוף": 0.05,        # 5% for bent bars/stirrups
    "מיוחד": 0.10      # 10% for complex shapes
}

# רשתות תקניות (לפי ת"י 4466 חלק 4): שם מסחרי -> משקל רשת (פלטה 6x2.4)
# המרה: 8@20 זה אומר קוטר 8 כל 20 ס"מ -> מתאים לרשת Q257
MESH_CATALOG = {
    "Q131 (6@20/20)": 33.5,  # קוטר 6 כל 20
    "Q188 (6@15/15)": 48.0,  # קוטר 6 כל 15
    "Q257 (8@20/20)": 65.5,  # קוטר 8 כל 20
    "Q335 (8@15/15)": 85.5,  # קוטר 8 כל 15
    "Q503 (8@10/10)": 128.0, # קוטר 8 כל 10
    "Q335 (10@20/20)": 102.0,# קוטר 10 כל 20
}

# Lap Splice Defaults (Multipliers of diameter)
LAP_SPLICE_FACTOR_DEFAULT = 50  # 50 * d
LAP_SPLICE_FACTOR_STRICT = 60   # 60 * d

# Production Tolerance Range (Israel Standard)
TOLERANCE_MIN_PERCENT = -4.5
TOLERANCE_MAX_PERCENT = +2.5
