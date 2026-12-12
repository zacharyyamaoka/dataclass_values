# Why a Value is the builtin

```mermaid
flowchart LR
  authored["Value(1.2, 'm', low, high, source)"] --> number[is a float: belt.width_m * 2 = 2.4]
  authored --> space[Space.sample: same class, basis SAMPLED]
  authored --> plain[plain: strips evidence at a boundary]
```


The syntax applies to any domain, so it is its own package: robot_msgs is one vocabulary built on it,
py_dataclass_viewer is one app built on it (Zach, 2026-11-10: "the pydataclass syntax can technically apply to any
domain! robot_msgs is just a particular domain.").

Zach's rule (2026-10-05, do not re-litigate; recorded as [PEP 0001](../peps/0001-value-is-the-builtin.md)):

- **`Value(1.2, "m", low=0.6, high=1.85, basis=Basis.CHOSEN, source="...")` IS the builtin**: a float/int/str/tuple
  subclass. "I definitely don't want to have to do `width_m.value`." A dataclass keeps `width_m: float`;
  `belt.width_m * 2` is a plain 2.4; ROS and numpy see a float.
- **Spaces are derived**: `Space(obj).sample()` returns the same class, every ranged value marked `basis=SAMPLED`.
  No second `PoseSpace` class to drift from the one it shadows.
- **`plain()` strips the notes at a runtime boundary.** "We can use Value wherever we use a raw value normally and we
  can always strip it back to the plain value."

Two consequences worth knowing:

- **Arithmetic returns a plain number.** A derived number is a new claim and must not inherit the original's source.
- **`bool` and `None` cannot carry evidence**: Python forbids subclassing them, so they stay plain.
