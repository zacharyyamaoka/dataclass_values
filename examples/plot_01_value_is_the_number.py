"""
01 · A Value is the number
==========================

`Value(1.2, "m", …)` returns a `float` subclass: arithmetic, comparisons and `isinstance(x, float)` all see the number,
and the evidence rides along as attributes. Arithmetic returns a plain number, because a derived number is a new claim.
"""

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
