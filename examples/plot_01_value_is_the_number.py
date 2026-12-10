"""
01 · A Value is the number
==========================

`Value(1.2, "m", …)` returns a `float` subclass: arithmetic, comparisons and `isinstance(x, float)` all see the number,
and the evidence rides along as attributes. Arithmetic returns a plain number, because a derived number is a new claim.
"""

import matplotlib.pyplot as plt

from dataclass_values import Basis, Value, meta

width_m = Value(1.2, "m", low=0.6, high=1.85, basis=Basis.CHOSEN, source="site survey")

print(width_m)                              # the number
print(isinstance(width_m, float))           # it IS a float
print(width_m * 2, type(width_m * 2).__name__)  # a derived number is a plain float
print(width_m.unit, width_m.low, width_m.high, width_m.basis, width_m.source)

# %%
# Ints, strings and tuples carry evidence the same way; a tuple's bounds are checked elementwise.

teeth = Value(20, "teeth", choices=(16, 20, 24))
material = Value("PLA", source="slicer profile")
offset_m = Value((0.0, 0.0, 0.3), "m", low=(-1, -1, 0), high=(1, 1, 2))
for x in (teeth, material, offset_m):
    print(type(x).__name__, repr(x), x.unit)

# %%
# `meta(x)` is the whole evidence dict for a Value, and `None` for a plain number.

print(meta(width_m))
print(meta(1.2))

# %%
# The figure: `width_m` drawn from its own attributes — the number where it sits in `[low, high]`, its unit, and the
# evidence it carries. The title is what Python itself says about it.

INK, MUTED, ACCENT = "#1f2430", "#5c6370", "#3f51b5"

fig, ax = plt.subplots(figsize=(6.4, 4), dpi=100, facecolor="white")
span = width_m.high - width_m.low
ax.set(xlim=(width_m.low - 0.12 * span, width_m.high + 0.12 * span), ylim=(-1.2, 1.0))
ax.axis("off")
ax.plot([width_m.low, width_m.high], [0, 0], color=ACCENT, lw=14, alpha=0.22, solid_capstyle="butt")
for bound, name in ((width_m.low, "low"), (width_m.high, "high")):
    ax.plot([bound, bound], [-0.16, 0.16], color=ACCENT, lw=2.5)
    ax.text(bound, -0.28, f"{name}\n{bound:g} {width_m.unit}", ha="center", va="top", color=MUTED, fontsize=15)
ax.plot([width_m], [0], "o", color=ACCENT, ms=18)
ax.text(width_m, 0.3, f"{width_m:g} {width_m.unit}", ha="center", va="bottom", color=INK, fontsize=28,
        fontweight="bold")
ax.text(0.5, 0.02, f"basis={width_m.basis} · source={width_m.source!r}", transform=ax.transAxes, ha="center",
        va="bottom", color=MUTED, fontsize=14)
ax.set_title(f"isinstance(width_m, float) → {isinstance(width_m, float)}", fontsize=18, color=INK, loc="left",
             family="monospace")
fig.tight_layout()
