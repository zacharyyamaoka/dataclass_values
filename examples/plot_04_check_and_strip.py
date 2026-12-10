"""
04 · Check a measurement, strip at a boundary
=============================================

The same `Space` that samples also checks: `violations(other)` names every field out of range by its dotted path, so a
test can say what was wrong. `plain(obj)` returns the same object with bare builtins, for ROS, JSON and the like.
"""

import json
from dataclasses import asdict, dataclass, field

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from dataclass_values import Space, Value, plain


@dataclass(frozen=True)
class Point:
    x: float = Value(0.5, "m", low=0.4, high=0.6)
    y: float = 0.0
    z: float = Value(0.3, "m", low=0.25, high=0.35)


@dataclass(frozen=True)
class Pick:
    position: Point = field(default_factory=Point)
    gripper: str = Value("2f85", choices=("2f85", "suction"))


planned = Pick()
measured = Pick(Point(0.7, 0.0, 0.31), "vacuum")

print(Space(planned).contains(measured))
for line in Space(planned).violations(measured):
    print(line)

# %%
# The same check, drawn: the box is the space `Space(planned)` derives from the `low`/`high` on `x` and `z`; the
# measured pick lands outside it, and each refusal is written beside it exactly as `violations()` returned it.

x, z = planned.position.x, planned.position.z
fig, ax = plt.subplots(figsize=(6.4, 4))  # 16:10, so the gallery card shows it whole
ax.add_patch(Rectangle((x.low, z.low), x.high - x.low, z.high - z.low, fc="#3f51b5", alpha=0.15, ec="#3f51b5"))
ax.plot([x], [z], "o", color="#2e7d32", ms=12, label=f"planned: contains → {Space(planned).contains(planned)}")
ax.plot([measured.position.x], [measured.position.z], "X", color="#c62828", ms=15,
        label=f"measured: contains → {Space(planned).contains(measured)}")
ax.text(0.98, 0.04, "\n".join(Space(planned).violations(measured)), transform=ax.transAxes, ha="right", va="bottom",
        family="monospace", fontsize=11, color="#c62828")
ax.set(xlim=(0.35, 0.75), ylim=(0.2, 0.39))
ax.set_xlabel(f"position.x ({x.unit})", fontsize=12)
ax.set_ylabel(f"position.z ({z.unit})", fontsize=12)
ax.set_title(f"x in [{x.low}, {x.high}], z in [{z.low}, {z.high}]\ngripper in {planned.gripper.choices}", fontsize=13)
ax.legend(loc="upper left", fontsize=11, frameon=False)
fig.tight_layout()

# %%
# At a runtime boundary, strip the evidence: the result is the same dataclass with plain floats and strings.

print(type(planned.position.x).__name__, "->", type(plain(planned).position.x).__name__)
print(json.dumps(asdict(plain(planned))))
