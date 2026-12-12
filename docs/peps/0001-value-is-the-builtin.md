---
type: decision
id: "0001"
title: "Value is the builtin, Space is derived, plain() strips"
package: dataclass_values
status: accepted
date: 2026-10-05
decided_by: Zach
tags: [decision]
---

# PEP 0001: Value is the builtin, Space is derived, plain() strips

- **Status:** accepted 2026-10-05 (Zach); own package 2026-11-10. Written down 2026-12-10 from the README's rule,
  which said "do not re-litigate".
- **Why:** Zach, 2026-10-05: "I definitely don't want to have to do `width_m.value`." and "We can use Value wherever
  we use a raw value normally and we can always strip it back to the plain value." 2026-11-10: "the pydataclass
  syntax can technically apply to any domain! robot_msgs is just a particular domain."

## Context

Zach, 2026-10-05: "I definitely don't want to have to do `width_m.value`." The rule was written down 2026-12-10 from the README, which said "do not re-litigate".

## Options

- **A wrapper (`x.value`):** every use site changes; ROS and numpy stop seeing a float.
- **A parallel Space class per type:** two definitions of every bound, drifting apart.
- **Value is the builtin** (chosen).

## Decision

1. `Value(1.2, "m", …)` returns a float/int/str/tuple subclass: it IS the number, the evidence rides along, and
   arithmetic returns a plain number (a derived number is a new claim).
2. Spaces are derived: `Space(obj).sample()` returns the same class with ranged values marked `basis=SAMPLED`; no
   second `PoseSpace` class to drift from the one it shadows.
3. `plain()` strips every Value at a runtime boundary (ROS, JSON).
4. Domain-free and stdlib-only, its own package; robot_msgs and py_dataclass_viewer build on it.

