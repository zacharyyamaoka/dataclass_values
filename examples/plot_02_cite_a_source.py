"""
02 · Cite where a number was read
=================================

`Source(url, kind=, page=, quote=, raw=)` is a citation precise enough to find the words again (PEP 0002). Pass it as
`source=`; a plain string still works.
"""

import textwrap

import matplotlib.pyplot as plt

from dataclass_values import Basis, Source, Value

manual = Source(
    "https://robotiq.com/2f85-manual.pdf",
    kind="manufacturer",
    page=125,
    quote="Stroke 85 mm",
    raw="Stroke 85 mm 3.35 in",
)
stroke_mm = Value(85.0, "mm", basis=Basis.DATASHEET, source=manual)

print(stroke_mm, stroke_mm.unit)
print(str(stroke_mm.source))            # reads as its citation: url p.N
print(stroke_mm.source.quote)           # the exact words, for a highlighter to find

# %%
# A value outside its range is refused at construction, and the error names the citation.

try:
    Value(120.0, "mm", low=0.0, high=85.0, source=manual)
except ValueError as error:
    refused = str(error)
    print("refused:", error)

# %%
# The figure: the citation card as the Value carries it (`stroke_mm.source`), and the refusal exactly as raised.

INK, MUTED, BAD = "#1f2430", "#5c6370", "#c62828"
source = stroke_mm.source

fig, ax = plt.subplots(figsize=(6.4, 4), dpi=100, facecolor="white")
ax.axis("off")
ax.text(0.0, 0.98, f"stroke_mm = {stroke_mm:g} {stroke_mm.unit}", transform=ax.transAxes, va="top", color=INK,
        fontsize=24, fontweight="bold")
ax.text(0.0, 0.80, f"{source.url}\n{source.kind} · page {source.page}", transform=ax.transAxes, va="top",
        color=MUTED, fontsize=14, family="monospace", linespacing=1.5)
ax.text(0.0, 0.56, f"\u201c{source.quote}\u201d", transform=ax.transAxes, va="top", color=INK, fontsize=20,
        style="italic", bbox={"boxstyle": "round,pad=0.4", "fc": "#fff59d", "ec": "none"})
ax.text(0.0, 0.30, "Value(120.0, low=0, high=85) →", transform=ax.transAxes, va="top", color=INK, fontsize=14,
        family="monospace")
ax.text(0.0, 0.17, "ValueError: " + "\n".join(textwrap.wrap(refused, 38)), transform=ax.transAxes, va="top",
        color=BAD, fontsize=13, family="monospace", linespacing=1.4,
        bbox={"boxstyle": "round,pad=0.4", "fc": "#fdecea", "ec": BAD, "lw": 1})
fig.tight_layout()
