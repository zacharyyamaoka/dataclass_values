"""
00 · At a glance
================

The whole package in one picture, drawn from the real API: a dataclass whose fields are `Value`s (number + unit +
bounds + the datasheet citation), refused at construction and checked by `Space(...).violations()` at the boundary,
sampled by `Space(...).sample()`, and stripped to plain floats by `plain()` for runtime code. Every word and number in
the figure is read back from the objects below; nothing is typed into the plot by hand. This figure is the docs hero.
"""

# WHY the second figure is the gallery card (Zach, /rate bad 2026-12-10): the four-panel hero is unreadable at card size.
# mkdocs_gallery_thumbnail_number = 2

import json
import random
import textwrap
from dataclasses import asdict, dataclass

import matplotlib.pyplot as plt

from dataclass_values import Basis, Normal, Source, Space, Value, plain

manual = Source(
    "https://robotiq.com/2f85-manual.pdf",
    kind="manufacturer",
    page=125,
    quote="Stroke 85 mm",
)


@dataclass(frozen=True)
class Cell:
    stroke_mm: float = Value(85.0, "mm", low=0.0, high=85.0, basis=Basis.DATASHEET, source=manual)
    belt_speed_mps: float = Value(
        0.5, "m/s", dist=Normal(0.5, 0.08), low=0.3, high=0.7, basis=Basis.CHOSEN, source="site survey"
    )


cell = Cell()

# 2 · checked at the boundary: a bad number is refused where it is written, a bad instance is named field by field.
try:
    Value(120.0, "mm", low=0.0, high=85.0, source=manual)
except ValueError as error:
    refused = f"ValueError: {error}"
measured = Cell(85.0, 0.9)
violations = Space(cell).violations(measured)

# 3 · sampled: the same class back, every ranged field redrawn and marked basis=SAMPLED.
draws = [Space(cell).sample(random.Random(seed)) for seed in range(3000)]

# 4 · stripped at the runtime boundary.
runtime = plain(cell)

print(refused)
print(violations)
print(draws[0].belt_speed_mps.basis, draws[0].belt_speed_mps.notes)
print(type(cell.stroke_mm).__name__, "->", type(runtime.stroke_mm).__name__)
print(json.dumps(asdict(runtime)))

# %%
# The figure: four panels, read like a page (1 2 / 3 4), the life of one dataclass.

INK, MUTED, OK, BAD, ACCENT = "#1f2430", "#5c6370", "#2e7d32", "#c62828", "#3f51b5"
MONO = {"family": "monospace", "size": 9.6}
BOX_BAD = {"boxstyle": "round,pad=0.4", "fc": "#fdecea", "ec": BAD, "lw": 0.8}


def wrap(text, width=44):
    return "\n".join(textwrap.wrap(text, width, break_long_words=True, break_on_hyphens=False))


def number_line(ax, value, label):
    low, high = value.low, value.high
    ax.plot([low, high], [0, 0], color=ACCENT, lw=7, solid_capstyle="butt", alpha=0.25)
    for bound in (low, high):
        ax.plot([bound, bound], [-0.08, 0.08], color=ACCENT, lw=1.5)
        ax.text(bound, -0.16, f"{bound:g}", ha="center", va="top", color=MUTED, fontsize=9)
    ax.plot([value], [0], "o", color=ACCENT, ms=9)
    ax.text(low, 0.18, f"{label} = {value:g} {value.unit}", ha="left", va="bottom", color=INK, fontsize=11.5,
            fontweight="bold")


def write(ax, y, text, color, **extra):
    ax.text(0.0, y, text, transform=ax.transAxes, va="top", color=color, **MONO, **extra)


def title(ax, text):
    ax.set_title(text, loc="left", fontsize=14, fontweight="bold", color=INK, pad=10)


fig = plt.figure(figsize=(9.2, 6.6), dpi=100, facecolor="white")
grid = fig.add_gridspec(4, 2, width_ratios=[1, 1.08], hspace=0.6, wspace=0.12, left=0.03, right=0.98, top=0.93,
                        bottom=0.08)

# 1 · the authored fields, each on its own scale, with its evidence under it.
for row, name in enumerate(("stroke_mm", "belt_speed_mps")):
    value = getattr(cell, name)
    ax = fig.add_subplot(grid[row, 0])
    span = value.high - value.low
    ax.set(xlim=(value.low - 0.06 * span, value.high + 0.25 * span), ylim=(-1.0, 0.6))
    ax.axis("off")
    if row == 0:
        title(ax, "1 · author a dataclass of Values")
    number_line(ax, value, name)
    evidence = f"{value.basis} · {value.source}"
    if isinstance(value.source, Source) and value.source.quote:
        evidence += f' · "{value.source.quote}"'
    ax.text(value.low, -0.45, wrap(evidence, 44), ha="left", va="top", color=MUTED, **MONO)

# 2 · refusals, exactly as raised and as returned.
ax = fig.add_subplot(grid[0:2, 1])
ax.axis("off")
title(ax, "2 · check at the boundary")
write(ax, 1.0, "Value(120.0, 'mm', low=0, high=85, source=manual)", INK)
write(ax, 0.86, wrap(refused, 44), BAD, bbox=BOX_BAD)
write(ax, 0.5, "Space(cell).violations(Cell(85.0, 0.9))", INK)
write(ax, 0.36, wrap(repr(violations), 44), BAD, bbox=BOX_BAD)
write(ax, 0.12, f"Space(cell).contains(cell) → {Space(cell).contains(cell)}", OK)

# 3 · the drawn speeds: Normal(0.5, 0.08) clipped to [low, high].
ax = fig.add_subplot(grid[2:4, 0])
title(ax, "3 · sample the space")
speed = cell.belt_speed_mps
ax.hist([draw.belt_speed_mps for draw in draws], bins=40, color=ACCENT, alpha=0.8)
for bound in (speed.low, speed.high):
    ax.axvline(bound, color=MUTED, ls="--", lw=1)
ax.set_xlabel(f"belt_speed_mps ({speed.unit}) · {len(draws)} draws", color=INK, fontsize=10)
ax.text(0.02, 0.98, f"{speed.dist}\nclipped to [{speed.low:g}, {speed.high:g}]\nbasis={draws[0].belt_speed_mps.basis}",
        transform=ax.transAxes, va="top", color=MUTED, **MONO)
ax.set_ylim(0, ax.get_ylim()[1] * 1.5)
ax.set_yticks([])
ax.tick_params(labelsize=9, colors=MUTED)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)

# 4 · what runtime code sees.
ax = fig.add_subplot(grid[2:4, 1])
ax.axis("off")
title(ax, "4 · strip to plain floats at runtime")
lines = [
    (f"type(cell.stroke_mm) → {type(cell.stroke_mm).__name__}", MUTED),
    ("", INK),
    ("plain(cell)", INK),
    (f"type(…stroke_mm) → {type(runtime.stroke_mm).__name__}", OK),
    (wrap(repr(runtime), 46), OK),
    ("", INK),
    ("json.dumps(asdict(plain(cell)))", INK),
    (wrap(json.dumps(asdict(runtime)), 46), OK),
]
y = 0.98
for text, color in lines:
    write(ax, y, text, color)
    y -= 0.11 * (text.count("\n") + 1) if text else 0.05

# %%
# The same life in one picture, for the gallery card: one field authored, sampled, and a measurement checked against it.

speed = cell.belt_speed_mps
fig, ax = plt.subplots(figsize=(6.4, 4), dpi=100, facecolor="white")
ax.hist([draw.belt_speed_mps for draw in draws], bins=40, color=ACCENT, alpha=0.35)
for bound in (speed.low, speed.high):
    ax.axvline(bound, color=MUTED, ls="--", lw=1.5)
top = ax.get_ylim()[1]
ax.plot([speed], [top * 0.08], "o", color=OK, ms=16)
ax.text(speed, top * 0.16, f"authored {speed:g}", ha="center", color=OK, fontsize=14, fontweight="bold")
ax.plot([measured.belt_speed_mps], [top * 0.08], "X", color=BAD, ms=18)
ax.text(measured.belt_speed_mps, top * 0.16, "measured\nrefused", ha="center", color=BAD, fontsize=14, fontweight="bold")
ax.text(0.98, 0.97, f"{len(draws)} draws from\n{speed.dist}", transform=ax.transAxes, ha="right", va="top", color=ACCENT,
        fontsize=13)
ax.set_xlim(speed.low - 0.08, measured.belt_speed_mps + 0.08)
ax.set_ylim(0, top * 1.15)
ax.set_yticks([])
ax.set_xlabel(f"belt_speed_mps ({speed.unit}) · bounds [{speed.low:g}, {speed.high:g}]", fontsize=14, color=INK)
ax.tick_params(labelsize=12, colors=MUTED)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.set_title("author · sample · check", loc="left", fontsize=18, fontweight="bold", color=INK)
fig.tight_layout()
