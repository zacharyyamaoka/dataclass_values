"""
05 · Add a kind of bound
========================

The scalar core knows `[low, high]`, `choices` and distributions. A package that needs another kind of bound subclasses
`Space` and overrides two hooks: `extra_draw(drawn, rng)` and `extra_violations(other)`. robot_msgs uses them for numpy
array fields; here, a sum constraint on two ranged fields.
"""

import random
from dataclasses import dataclass, replace

from dataclass_values import Space, Value


@dataclass(frozen=True)
class Split:
    left_m: float = Value(0.4, "m", low=0.0, high=1.0)
    right_m: float = Value(0.4, "m", low=0.0, high=1.0)


class FitsTheBelt(Space):
    """Both lanes together must fit on a 1.0 m belt (to 1 nm: rescaling can land a hair over in floating point)."""

    def extra_draw(self, drawn, rng):
        total = drawn.left_m + drawn.right_m
        if total <= 1.0:
            return drawn
        scale = 1.0 / total
        return replace(
            drawn,
            left_m=Value(drawn.left_m * scale, "m", low=0.0, high=1.0, basis=drawn.left_m.basis),
            right_m=Value(drawn.right_m * scale, "m", low=0.0, high=1.0, basis=drawn.right_m.basis),
        )

    def extra_violations(self, other):
        total = other.left_m + other.right_m
        return [] if total <= 1.0 + 1e-9 else [f"left_m+right_m={total:.2f} over 1.0"]


space = FitsTheBelt(Split())
rng = random.Random(1)
draws = [space.sample(rng) for _ in range(1000)]
print("all draws fit:", all(space.contains(d) for d in draws))
print(space.violations(Split(0.7, 0.6)))
