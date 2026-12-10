# dataclass_values

<!-- WHY this README is light (Zach, 2026-12-10, package standard): it is the repo's map of content — what it is, how
to start, where everything else lives. Its links go to the published docs pages, so they work on GitHub and on the
docs home alike. The depth lives in docs/ (single source of truth); the docs home includes the marked sections
below verbatim (pymdownx.snippets), so they are written once. Headings are the package standard: keep them. -->

<!-- --8<-- [start:overview] -->
**A number + its evidence in → still the number out, plus a Space to sample and check it.**

`Value(1.2, "m", low=0.6, high=1.85, source="site survey")` *is* a `float` (or `int`, `str`, `tuple`): arithmetic,
ROS and JSON see the number, and its unit, range, basis and citation ride along. `Space(obj)` turns any dataclass of
them into something you can sample and check, and `plain(obj)` strips the notes at a runtime boundary. Domain-free
and stdlib-only: robot_msgs and py_dataclass_viewer are built on it.

📖 **[Docs](https://zacharyyamaoka.github.io/dataclass_values/)** · [Gallery](https://zacharyyamaoka.github.io/dataclass_values/gallery/) · [Contract](https://zacharyyamaoka.github.io/dataclass_values/explanation/contract/) · [Decisions](https://zacharyyamaoka.github.io/dataclass_values/peps/)
<!-- --8<-- [end:overview] -->

## Install

<!-- --8<-- [start:install] -->
```bash
pip install "dataclass-values @ git+https://github.com/zacharyyamaoka/dataclass_values"
```

Python ≥ 3.11, no runtime dependencies.
<!-- --8<-- [end:install] -->

## Quick start

<!-- --8<-- [start:quickstart] -->
```python
import random
from dataclasses import dataclass
from dataclass_values import Basis, Normal, Space, Value, plain

@dataclass(frozen=True)
class Belt:
    width_m: float = Value(1.2, "m", low=0.6, high=1.85, basis=Basis.CHOSEN, source="site survey")
    speed_mps: float = Value(0.5, "m/s", dist=Normal(0.5, 0.05), low=0.2, high=0.8)

belt = Belt()
print(belt.width_m * 2)                          # a plain float
print(belt.width_m.unit, belt.width_m.source)    # the evidence rides along
print(Space(belt).sample(random.Random(0)))      # a Belt, every ranged field redrawn
print(Space(belt).violations(Belt(9.0, 0.5)))    # what is out of range, by field
print(plain(belt))                               # bare floats, for ROS / JSON
```

```text
2.4
m site survey
Belt(width_m=1.65552731440631, speed_mps=0.5026095994141304)
['width_m=9.0 outside [0.6, 1.85]']
Belt(width_m=1.2, speed_mps=0.5)
```
<!-- --8<-- [end:quickstart] -->

## Scope

<!-- --8<-- [start:scope] -->
**In scope:**

- A scalar, string or vector that carries its evidence (unit, range, step, choices, distribution, basis, `Source`
  citation, who measured it) and still behaves as the builtin.
- A `Space` derived from any dataclass of them: sample it, check another instance against it, extend it by subclass.

**Out of scope, and where to look instead:**

- Unit conversion and dimensional analysis — [pint](https://pint.readthedocs.io/); `unit` here is a label.
- Array bounds and robot types (`Pose`, joint limits) —
  [robot_msgs](https://github.com/zacharyyamaoka/robot_msgs), which subclasses `Space`.
- Editing a config in a GUI — [py_dataclass_viewer](https://github.com/zacharyyamaoka/py_dataclass_viewer).
- Finding and highlighting the quote a `Source` cites — [source-highlighter](https://github.com/zacharyyamaoka/source-highlighter).
<!-- --8<-- [end:scope] -->

## Docs

<!-- --8<-- [start:docs-map] -->
| | |
|---|---|
| [Tutorial](https://zacharyyamaoka.github.io/dataclass_values/tutorial/) | learn it by doing, simple → complex (the gallery, in order) |
| [How-to](https://zacharyyamaoka.github.io/dataclass_values/how-to/) | cite a datasheet, strip at a boundary, add a kind of bound, run the tests |
| [Reference](https://zacharyyamaoka.github.io/dataclass_values/reference/) | the API, generated from the code |
| [Explanation](https://zacharyyamaoka.github.io/dataclass_values/explanation/) | why: the [contract](https://zacharyyamaoka.github.io/dataclass_values/explanation/contract/), the [decisions](https://zacharyyamaoka.github.io/dataclass_values/peps/) |
<!-- --8<-- [end:docs-map] -->

## Decisions

One record per real decision, in [`docs/peps/`](docs/peps/) (newest first; all of them on the
[docs site](https://zacharyyamaoka.github.io/dataclass_values/peps/)).

<!-- package-graph:decisions — generated from docs/peps frontmatter by tools/package_graph.py -->
- [0003 · Adopt the package standard](docs/peps/0003-adopt-the-package-standard.md) — accepted, 2026-12-10
- [0002 · Source, one citation type shared with robotparts' Spec](docs/peps/0002-source-citation-type.md) — accepted, 2026-12-10
- [0001 · Value is the builtin, Space is derived, plain() strips](docs/peps/0001-value-is-the-builtin.md) — accepted, 2026-10-05
<!-- /package-graph:decisions -->

## Built on

<!-- --8<-- [start:built-on] -->
<!-- package-graph:built-on — generated from package.toml by tools/package_graph.py; edit package.toml -->
| Part | Kind | Used for |
|---|---|---|
| [Python standard library (dataclasses, enum, random)](https://docs.python.org/3/library/dataclasses.html) | stock | the builtin subclasses, frozen dataclasses walked by Space and plain(), sampling (PSF) |
| [pytest (dev only)](https://docs.pytest.org/) | stock | the tests (MIT) |
| [MkDocs Material + mkdocs-gallery + mkdocstrings + matplotlib (docs only)](https://squidfunk.github.io/mkdocs-material/) | stock | this docs site, its gallery and the sampling plot |
<!-- /package-graph:built-on -->
<!-- --8<-- [end:built-on] -->

## Used by

<!-- --8<-- [start:used-by] -->
<!-- package-graph:used-by — generated from the other packages' built_on by tools/package_graph.py; never hand-edit -->
_No package under the scanned roots lists this one in its `built_on` yet._
<!-- /package-graph:used-by -->
<!-- --8<-- [end:used-by] -->

## License

MIT
