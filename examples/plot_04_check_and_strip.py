"""
04 · Check a measurement, strip at a boundary
=============================================

The same `Space` that samples also checks: `violations(other)` names every field out of range by its dotted path, so a
test can say what was wrong. `plain(obj)` returns the same object with bare builtins, for ROS, JSON and the like.
"""

import json
from dataclasses import asdict, dataclass, field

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
# At a runtime boundary, strip the evidence: the result is the same dataclass with plain floats and strings.

print(type(planned.position.x).__name__, "->", type(plain(planned).position.x).__name__)
print(json.dumps(asdict(plain(planned))))
