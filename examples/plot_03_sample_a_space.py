"""
03 · Sample a Space
===================

`Space(instance).sample(rng)` returns the same dataclass with every ranged field redrawn from its distribution (or
uniformly from `[low, high]`), clipped to its bounds and marked `basis=SAMPLED`. No second "BeltSpace" class to drift.
"""

import random
from dataclasses import dataclass

import matplotlib.pyplot as plt

from dataclass_values import Basis, Normal, Space, Value


@dataclass(frozen=True)
class Belt:
    width_m: float = Value(1.2, "m", low=0.6, high=1.85, basis=Basis.CHOSEN, source="site survey")
    speed_mps: float = Value(0.5, "m/s", dist=Normal(0.5, 0.08), low=0.3, high=0.7)
    lanes: int = Value(2, choices=(1, 2, 3))


space = Space(Belt())
rng = random.Random(0)
draws = [space.sample(rng) for _ in range(4000)]

print(draws[0])
print(draws[0].speed_mps.basis, "|", draws[0].speed_mps.notes)
print("every draw inside the space:", all(space.contains(d) for d in draws))

# %%
# The speed is drawn from `Normal(0.5, 0.08)` and clipped to `[0.3, 0.7]` (the spikes at the edges); the width has no
# distribution, so it is drawn uniformly from its range.

fig, (ax_speed, ax_width) = plt.subplots(1, 2, figsize=(9, 3.2))
ax_speed.hist([d.speed_mps for d in draws], bins=50, color="#3f7fbf")
ax_speed.axvline(0.3, color="0.3", ls="--")
ax_speed.axvline(0.7, color="0.3", ls="--")
ax_speed.set(title="speed_mps: Normal(0.5, 0.08), clipped", xlabel="m/s", ylabel="draws")
ax_width.hist([d.width_m for d in draws], bins=50, color="#bf7f3f")
ax_width.set(title="width_m: uniform in [0.6, 1.85]", xlabel="m")
fig.tight_layout()
