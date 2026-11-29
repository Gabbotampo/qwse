```python
from math import gcd


class Frac:
    """Exact fraction, always normalised: denominator > 0 and gcd(num, den) == 1."""

    def __init__(self, num, den=1):
        if den == 0:
            raise ZeroDivisionError("zero denominator")
        g = gcd(num, den)
        if den < 0:
            g = -g
        self.num, self.den = num // g, den // g

    def __add__(self, o):
        return Frac(self.num * o.den + o.num * self.den, self.den * o.den)

    def __sub__(self, o):
        return Frac(self.num * o.den - o.num * self.den, self.den * o.den)

    def __mul__(self, o):
        return Frac(self.num * o.num, self.den * o.den)

    def __truediv__(self, o):
        return Frac(self.num * o.den, self.den * o.num)

    def __eq__(self, o):
        return (self.num, self.den) == (o.num, o.den)

    def __lt__(self, o):
        return self.num * o.den < o.num * self.den

    def __repr__(self):
        return f"{self.num}/{self.den}" if self.den != 1 else str(self.num)
```

Bug 1: `__init__` made the sign adjustment conditional on `num < 0`. That misses a negative denominator (so `Frac(2, -4)` stays unnormalised) and flips the sign when both numerator and denominator are negative. Checking `den < 0` instead fixes both cases.

Bug 2: `__truediv__` multiplied by the reciprocal's numerator and denominator in the wrong order, giving `a*c / b*d` instead of `a*d / b*c`. Swapping `o.num` and `o.den` fixes it.