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
print("every draw inside the space:", all(space.contains(draw) for draw in draws))

# %%
# The speed is drawn from `Normal(0.5, 0.08)` and clipped to `[0.3, 0.7]` (the spikes at the edges); the width has no
# distribution, so it is drawn uniformly from its range.

fig, (ax_speed, ax_width) = plt.subplots(2, 1, figsize=(6.4, 4))  # 16:10, so the gallery card shows it whole
ax_speed.hist([draw.speed_mps for draw in draws], bins=50, color="#3f7fbf")
ax_speed.axvline(0.3, color="0.3", ls="--")
ax_speed.axvline(0.7, color="0.3", ls="--")
ax_speed.set_title("speed_mps: Normal(0.5, 0.08), clipped", loc="left", fontsize=14)
ax_speed.set_xlabel("m/s", fontsize=12)
ax_width.hist([draw.width_m for draw in draws], bins=50, color="#bf7f3f")
ax_width.set_title("width_m: uniform in [0.6, 1.85]", loc="left", fontsize=14)
ax_width.set_xlabel("m", fontsize=12)
for ax in (ax_speed, ax_width):
    ax.set_yticks([])
    ax.tick_params(labelsize=11)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
fig.tight_layout()
