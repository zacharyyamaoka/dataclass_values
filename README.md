# dataclass_values

<!-- WHY a card (Zach, 2026-12-11: "really slim it down... most of the stuff should be in the documentation"; picked
proposal "A · Card"): the README is the cover page — hero, what it is, quick start, built on, used by. Everything else
(scope, docs map, decisions) lives in docs/. The hero is the first gallery example's first figure,
copied to docs/assets/hero.png on every docs build (tools/mkdocs_hooks/hero.py). The docs home includes the marked
sections verbatim (pymdownx.snippets), so they are written once. Headings are the package standard: keep them. -->

![dataclass_values at a glance: a dataclass of Values authored with unit, bounds and a citation, checked, sampled and stripped to plain floats](docs/assets/hero.png)

<!-- --8<-- [start:overview] -->
**A number + its evidence in → still the number out, plus a Space to sample and check it.**

📖 **[Docs](https://zacharyyamaoka.github.io/dataclass_values/)** · [Gallery](https://zacharyyamaoka.github.io/dataclass_values/gallery/) · [API](https://zacharyyamaoka.github.io/dataclass_values/reference/) · [Decisions](https://zacharyyamaoka.github.io/dataclass_values/peps/)
<!-- --8<-- [end:overview] -->

## Quick start

<!-- --8<-- [start:quickstart] -->
```bash
pip install "dataclass-values @ git+https://github.com/zacharyyamaoka/dataclass_values"
```

Python ≥ 3.11, no runtime dependencies.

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
<!-- package-graph:used-by — generated from the other packages' built_on and pyproject dependencies by tools/package_graph.py; never hand-edit -->
| Part | Kind | Used for |
|---|---|---|
| [dataclass-coverage](https://github.com/zacharyyamaoka/dataclass_coverage) | ours | dependency |
| [py_dataclass_viewer](https://github.com/zacharyyamaoka/py_dataclass_viewer) | ours | dependency |
| [robot-msgs](https://github.com/zacharyyamaoka/robot_msgs) | ours | dependency |
| [scenario-db](https://github.com/zacharyyamaoka/scenario-db) | ours | dependency |
<!-- /package-graph:used-by -->
<!-- --8<-- [end:used-by] -->

MIT
