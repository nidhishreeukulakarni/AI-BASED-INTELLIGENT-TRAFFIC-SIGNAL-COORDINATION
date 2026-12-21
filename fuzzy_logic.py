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
    return (d - x) / (d - c) if d > c else 1.0


# ----------------------------------------------- fuzzy sets (a, b, c, d)
QUEUE_SETS = {                   # universe 0..30 vehicles
    "Low":    (0, 0, 4, 10),
    "Medium": (6, 14, 14, 22),
    "High":   (18, 24, 30, 30),
}
WAIT_SETS = {                    # universe 0..60 seconds
    "Short":  (0, 0, 10, 25),
    "Medium": (15, 30, 30, 45),
    "Long":   (35, 50, 60, 60),
}
OUT_SETS = {                     # universe 10..60 seconds of green
    "Short":    (10, 10, 15, 25),
    "Medium":   (18, 28, 28, 38),
    "Long":     (30, 40, 40, 50),
    "VeryLong": (44, 52, 60, 60),
}
QUEUE_MAX, WAIT_MAX = 30.0, 60.0

# ------------------------------------------------------------ rule base
# (queue is ..., wait is ..., THEN green is ...)  -> 3 x 3 = 9 rules
RULES = [
    ("Low",    "Short",  "Short"),
    ("Low",    "Medium", "Short"),
    ("Low",    "Long",   "Medium"),
    ("Medium", "Short",  "Medium"),
    ("Medium", "Medium", "Long"),
    ("Medium", "Long",   "Long"),
    ("High",   "Short",  "Long"),
    ("High",   "Medium", "VeryLong"),
    ("High",   "Long",   "VeryLong"),
]


class FuzzyGreenTimeController:
    def __init__(self, step=0.5):
        n = int((C.MAX_GREEN - C.MIN_GREEN) / step) + 1
        # discretised output universe: 10.0, 10.5, ... 60.0
        self.universe = [C.MIN_GREEN + i * step for i in range(n)]

    @staticmethod
    def fuzzify(value, sets):
        """Degree of membership of `value` in every fuzzy set of a variable."""
        return {name: trapezoid(value, *p) for name, p in sets.items()}

    def compute(self, queue, wait):
        """Return (green_seconds, info). `info` holds every intermediate step
        so the dashboard / viva can show the reasoning."""
        queue = max(0.0, min(float(queue), QUEUE_MAX))
        wait = max(0.0, min(float(wait), WAIT_MAX))

        # 1. fuzzification
        mu_q = self.fuzzify(queue, QUEUE_SETS)
        mu_w = self.fuzzify(wait, WAIT_SETS)

        # 2. rule evaluation (AND = min) and 3. aggregation per output set (max)
        strength = {name: 0.0 for name in OUT_SETS}
        fired = []
        for q_name, w_name, out_name in RULES:
            s = min(mu_q[q_name], mu_w[w_name])
            if s > 0:
                fired.append((f"IF queue={q_name} AND wait={w_name} THEN green={out_name}", s))
                strength[out_name] = max(strength[out_name], s)
        fired.sort(key=lambda r: -r[1])

        # 4. defuzzification - centroid of the clipped, aggregated output shape
        num = den = 0.0
        for z in self.universe:
            mu = 0.0
            for name, s in strength.items():
                if s > 0:
                    mu = max(mu, min(s, trapezoid(z, *OUT_SETS[name])))
            num += z * mu
            den += mu
        green = num / den if den > 0 else C.FIXED_GREEN
        green = max(C.MIN_GREEN, min(C.MAX_GREEN, green))

        info = {"queue": queue, "wait": wait, "mu_queue": mu_q, "mu_wait": mu_w,
                "fired": fired, "strength": strength, "green": green}
        return green, info


if __name__ == "__main__":      # quick self-test: python fuzzy_logic.py
    f = FuzzyGreenTimeController()
    for q, w in [(0, 0), (3, 5), (8, 20), (14, 30), (22, 40), (30, 60)]:
        g, _ = f.compute(q, w)
        print(f"queue={q:>2}  wait={w:>2}s  ->  green = {g:5.1f} s")
