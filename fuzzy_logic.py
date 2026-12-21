"""
fuzzy_logic.py - Mamdani fuzzy inference system that decides the GREEN TIME.

Inputs  : 1) queue  = number of vehicles waiting at the junction approach
          2) wait   = average waiting time of those vehicles (seconds)
Output  : recommended green duration (seconds)

Steps (this is exactly what faculty will ask):
  1. FUZZIFICATION   - turn crisp numbers into membership degrees (0..1)
  2. RULE EVALUATION - AND = min() of the two input degrees
  3. AGGREGATION     - combine rule outputs with max()
  4. DEFUZZIFICATION - centroid (centre of gravity) -> one crisp number

Written from scratch (no scikit-fuzzy) so every step is visible and the
project installs with only `pygame`.
"""
import config as C


# ------------------------------------------------------- membership shapes
def trapezoid(x, a, b, c, d):
    """Trapezoidal membership function.
    0 below a, rises a->b, equals 1 between b and c, falls c->d, 0 above d.
    A triangle is the special case b == c."""
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if x < b:
        return (x - a) / (b - a) if b > a else 1.0
