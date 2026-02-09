import re
import math
from typing import Dict, Any
from src.constants import REBAR_WEIGHTS, MESH_CATALOG

class InputParser:
    """
    Advanced 'Fuzzy' Parser for IronCAL Commander.
    Handles:
    - Multipliers: 2Φ12...
    - Noise: w inside symbols (Φw8)
    - Deformed (Φ) vs Plain (d/φ)
    - Spacing Math: L/S + 1
    - Mesh: #8, w8, etc.
    """
    
    # Regex Patterns
    # 1. Bar/Spacing Pattern: (Multiplier)? (Symbol) (Noise)? (Diameter) (@Spacing)? (L=Length)?
    # Captures: 1=Mult, 2=Symbol, 3=Dia, 4=SpacingVal, 5=LengthVal
    # Updated: Allow optional X. Group 1 captures digits. Optional non-capturing group for X.
    RE_BAR_FUZZY = r'(?:(\d+)\s*(?:[xX*]\s*)?)?' \
                   r'([ΦφdD])' \
                   r'(?:w)?' \
                   r'(\d+)' \
                   r'(?:@(\d+))?' \
                   r'(?:\s*[lL][=:]?\s*(\d+))?'

    # 2. Mesh Pattern: w8, #8@20
    RE_MESH = r'(?:[wW#])(\d+)'

    @staticmethod
    def parse(text: str) -> Dict[str, Any]:
        """
        Parses a single line of input.
        Returns a dictionary with:
        - type: 'bar' or 'mesh'
        - diameter: int
        - quantity: int
        - length: float (cm)
        - weight: float (kg)
        - description: str
        """
        text = text.strip()
        if not text:
            return {}

        # --- Try Mesh First ---
        mesh_match = re.search(InputParser.RE_MESH, text)
        if mesh_match:
            dia_indic = mesh_match.group(1)
            mesh_type = "Q257" if dia_indic == '8' else f"Q{dia_indic}00?" 
            
            MESH_WEIGHTS_LOCAL = {'Q131': 33.5, 'Q188': 48.0, 'Q257': 65.5, 'Q335': 85.5, 'Q503': 128.0}
            w = MESH_WEIGHTS_LOCAL.get(mesh_type, 65.5) # Default to Q257 if unknown but matched '8'
            
            return {
                "type": "mesh",
                "description": f"Mesh {mesh_type}",
                "quantity": 1,
                "weight": w,
                "raw": text,
                "length_cm": 0,
                "bar_type": "Mesh"
            }

        # --- Try Bar Pattern ---
        match = re.search(InputParser.RE_BAR_FUZZY, text)
        if match:
            mult_str, symbol, dia_str, spacing_str, len_str = match.groups()
            
            # If no match groups found properly (e.g. only diameter), regex might be too strict?
            # The regex expects [ΦφdD].
            
            if not dia_str: return {}

            multiplier = int(mult_str) if mult_str else 1
            diameter = int(dia_str)
            length_cm = float(len_str) if len_str else 0.0
            
            is_plain = symbol in ['φ', 'd', 'D']
            bar_type = "S-240 (Plain)" if is_plain else "S-500 (Deformed)"
            
            qty = 0
            if spacing_str:
                spacing = float(spacing_str)
                if spacing > 0 and length_cm > 0:
                     base_qty = math.ceil(length_cm / spacing) + 1
                     qty = base_qty * multiplier
            else:
                qty = multiplier
            
            # Weight Calculation
            # Qty * (L/100) * Kg/m
            # Note: length_cm is usually "Element Length". If no spacing, it parses as Cutting Length?
            # "2Φ16 L=600" -> 2 bars of 6m.
            # "Φ10@20 L=300" -> L=300 is length of element to distribute over. Bar length unknown?
            # Assumption: In simple Spacing notation, Bar Length is usually Element Length (e.g. Slab Rebar) or User didn't specify.
            # Let's assume Bar Length = Element Length for weight calc if not specified otherwise.
            
            weight_per_m = REBAR_WEIGHTS.get(diameter, 0)
            total_weight = qty * (length_cm / 100.0) * weight_per_m
            
            return {
                "type": "bar",
                "bar_type": bar_type,
                "diameter": diameter,
                "spacing": int(spacing_str) if spacing_str else None,
                "length_cm": length_cm,
                "quantity": qty,
                "weight": total_weight,
                "description": f"{qty} {'φ' if is_plain else 'Φ'}{diameter}",
                "raw": text
            }

        return {}
