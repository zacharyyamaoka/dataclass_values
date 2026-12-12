# dataclass_values

<!-- WHY a hero (Zach, 2026-12-10: "a hero video/image/diagram on each home page that really at a glance tells you what
you want to see"). This one is real output: examples/plot_00_at_a_glance.py draws it from the package's own API on every
docs build, so it cannot drift. The system diagram follows the overview. -->
<figure class="hero" markdown>
![A dataclass of Values: authored with unit, bounds and a datasheet citation; a bad number refused and a bad instance named field by field; the space sampled; plain floats at runtime](gallery/images/mkd_glr_plot_00_at_a_glance_001.png)
<figcaption markdown>A dataclass whose fields are Values (number + unit + bounds + the datasheet citation), checked at the
boundary, sampled, and stripped to plain floats at runtime. Drawn by [example 00](gallery/plot_00_at_a_glance.md)
from the real API.</figcaption>
</figure>

--8<-- "README.md:overview"

## How it fits together

--8<-- "docs/explanation/system.md:diagram"

The parts, one by one: [System](explanation/system.md). The types, drawn from the code: [Domain model](explanation/domain-model.md).

## Quick start

--8<-- "README.md:quickstart"

## Scope

--8<-- "docs/explanation/scope.md:scope"

[More on scope](explanation/scope.md) · [the contract](explanation/contract.md)

## Built on

--8<-- "README.md:built-on"

## Used by

--8<-- "README.md:used-by"

## Where to go next

<!-- WHY here, not in the README (Zach, 2026-12-11: "really slim it down... most of the stuff should be in the
documentation"): the docs map is for someone already on the docs site. -->
| | |
|---|---|
| [Tutorial](tutorial/index.md) | learn it by doing, simple → complex (the [gallery](gallery/index.md), in order) |
| [How-to](how-to/index.md) | cite a datasheet, strip at a boundary, add a kind of bound, run the tests |
| [Reference](reference/index.md) | the API, generated from the code |
| [Explanation](explanation/index.md) | why: the [scope](explanation/scope.md), the [contract](explanation/contract.md), the [decisions](peps/index.md) |
| [Changelog](changelog.md) | what changed in each version; how versions are numbered: [versioning](explanation/versioning.md) |
