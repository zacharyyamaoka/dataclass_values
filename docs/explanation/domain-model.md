# Domain model

The types this package speaks, with their fields and functions: first as Python stubs (what you'd type
to use them; bodies are `...`), then as blocks. Both are drawn
from the code on every docs build (`tools/mkdocs_hooks/domain_model.py`), so they can't drift. Arrows: `<|--` the
other type is a kind of this one, `-->` a field holds the other type, `..>` a function or method returns it. Boxes
group the types by module.

- **`Value`** is a number (or string, or tuple) plus its evidence. Calling `Value(raw, …)` returns one of four carriers,
  `FloatValue` / `IntValue` / `StrValue` / `TupleValue`, each of which *is* the builtin, so a dataclass field stays
  `width_m: float`.
- **Bounds** come in three kinds: a range (`low` / `high`, elementwise for a tuple, optionally snapped to `step`), a set
  (`choices`), and a distribution (`dist`: `Uniform`, `Normal`, `LogUniform`, `Choice`). Range and choices are checked
  at construction; all three drive sampling.
- **`Source`** is the citation (url, page, quote, …) and **`Basis`** says what kind of evidence it is; a plain string
  still works as a source.
- **`Space(obj)`** turns a dataclass of Values into a space: `sample()` returns the same class with new Values marked
  `Basis.SAMPLED`, `violations()` returns one line per field out of range. **`plain(obj)`** turns it back into bare
  builtins for runtime code.

<!-- domain-model — generated from the public API (Griffe) at build time -->
