# Cite a datasheet value

Give the value a `Source` instead of a free string, so the page and the exact words travel with the number:

```python
from dataclass_values import Basis, Source, Value

manual = Source("https://robotiq.com/2f85-manual.pdf", kind="manufacturer", page=125, quote="Stroke 85 mm")
stroke_mm = Value(85.0, "mm", basis=Basis.DATASHEET, source=manual)

str(stroke_mm.source)   # "https://robotiq.com/2f85-manual.pdf p.125"
```

- `kind` says who published it (manufacturer, distributor, retailer, private, derived, …); `raw` is the value as the
  source wrote it (`"Stroke 85 mm 3.35 in"`); `applies_to` names the model the document is for when it is not this one.
- A quote plus a page is a location [source-highlighter](https://github.com/zacharyyamaoka/source-highlighter) can draw.
- robotparts' `Spec.to_value()` emits exactly this, so a catalog number keeps its citation inside a config
  ([PEP 0002](../peps/0002-source-citation-type.md)).
- A plain string (`source="site survey"`) still works for evidence that is not a document.
