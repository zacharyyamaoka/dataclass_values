"""
05 · Add a kind of bound
========================

The scalar core knows `[low, high]`, `choices` and distributions. A package that needs another kind of bound subclasses
`Space` and overrides two hooks: `extra_draw(drawn, rng)` and `extra_violations(other)`. robot_msgs uses them for numpy
array fields; here, a sum constraint on two ranged fields.
"""

import random
from dataclasses import dataclass, replace

import matplotlib.pyplot as plt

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
print("all draws fit:", all(space.contains(draw) for draw in draws))
print(space.violations(Split(0.7, 0.6)))

# %%
# The figure: every draw as a point (left_m, right_m). The scalar core alone fills the whole 1 x 1 square;
# `extra_draw` folds each draw under the line left_m + right_m = 1.0, and `extra_violations` refuses a split above it.

INK, MUTED, OK, BAD, ACCENT = "#1f2430", "#5c6370", "#2e7d32", "#c62828", "#3f51b5"
over = Split(0.7, 0.6)

fig, ax = plt.subplots(figsize=(6.4, 4), dpi=100, facecolor="white")
ax.fill([0, 1, 0], [0, 0, 1], color=ACCENT, alpha=0.10)
ax.plot([0, 1], [1, 0], color=MUTED, ls="--", lw=1.5)
ax.scatter([draw.left_m for draw in draws], [draw.right_m for draw in draws], s=7, color=ACCENT, alpha=0.6)
ax.plot([over.left_m], [over.right_m], "X", color=BAD, ms=18)
ax.text(over.left_m, over.right_m + 0.07, f"Split{over.left_m, over.right_m} refused:\n{space.violations(over)[0]}",
        ha="center", va="bottom", fontsize=13, color=BAD, family="monospace")
ax.set(xlim=(0, 1.02), ylim=(0, 1.02))
ax.set_xlabel("left_m (m)", fontsize=14, color=INK)
ax.set_ylabel("right_m (m)", fontsize=14, color=INK)
ax.tick_params(labelsize=12, colors=MUTED)
ax.set_title("left_m + right_m ≤ 1.0", fontsize=18, color=INK, loc="left")
ax.set_title(f"{len(draws)} draws · all fit: {all(space.contains(draw) for draw in draws)}", fontsize=14, color=OK, loc="right")
fig.tight_layout()
