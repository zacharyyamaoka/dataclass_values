"""
02 · Cite where a number was read
=================================

`Source(url, kind=, page=, quote=, raw=)` is a citation precise enough to find the words again (PEP 0002). Pass it as
`source=`; a plain string still works.
"""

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
    print("refused:", error)
