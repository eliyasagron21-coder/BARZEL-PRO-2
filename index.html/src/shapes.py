from dataclasses import dataclass, field
from typing import List, Dict, Callable

@dataclass
class RebarShape:
    code: str
    name: str
    params: List[str]  # e.g., ['A', 'B']
    # Function that takes a dict of params (e.g. {'A': 20, 'B': 50}) -> float (cm)
    calc_formula: Callable[[Dict[str, float]], float] 
    description: str = ""

# Calculation Primitives
def sum_params(p: Dict[str, float]) -> float:
    return sum(p.values())

def stirrup_rect(p: Dict[str, float]) -> float:
    # L = 2*(A+B) + Hooks (approx 10-15cm standard add-on or implicit)
    # User spec says: 2*(A+B) + 10-15. We will use a standard hook allowance.
    # Hook length for standard stirrup often ~10*d. 
    # For general estimation without diameter context, we usually add fixed length or let user specify.
    # Based on spec "Formula: 2(A+B) + 10-15", we'll default to +14cm (2x7cm hooks) for now.
    return 2 * (p.get('A', 0) + p.get('B', 0)) + 14.0

def u_bar(p: Dict[str, float]) -> float:
    # A + 2*B usually? Or A+B+C? Spec says 3 sides. Assuming A + 2*B (U shape).
    # Let's support A (Base) + B (Legs).
    return p.get('A', 0) + 2 * p.get('B', 0)

def l_bar(p: Dict[str, float]) -> float:
    return p.get('A', 0) + p.get('B', 0)

# Shape Catalog
SHAPE_LIBRARY: Dict[str, RebarShape] = {
    "00": RebarShape("00", "מוט ישר", ["L"], lambda p: p.get('L', 0)),
    "11": RebarShape("11", "וו אחד", ["A", "B"], l_bar, "מוט עם כיפוף אחד (L)"), # Or Hook? standard L is often used as hook.
    "21": RebarShape("21", "שני ווים", ["A", "B", "C"], sum_params, "מוט 'ח' פתוח או עם שני ווים"),
    "31": RebarShape("31", "ברך (L)", ["A", "B"], l_bar, "כיפוף 90 מעלות"),
    "41": RebarShape("41", "ח (U)", ["A", "B"], u_bar, "צורה U (בסיס A, רגליים B)"),
    "51": RebarShape("51", "חישוק מרובע", ["A", "B"], stirrup_rect, "חישוק סגור (רוחב A, גובה B)"),
    "S":  RebarShape("S", "סוס/כיסא", ["H", "L"], lambda p: p.get('H', 0) + 2*p.get('L',0), "ספייסר להפרדה (גובה H, רגליים L)")
}
