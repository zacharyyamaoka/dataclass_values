# Scope

What this package does, and what it leaves to others. Moved here from the README (Zach, 2026-12-11: "really slim it
down... most of the stuff should be in the documentation"); the docs home includes the marked section.

## What it is

`Value(1.2, "m", low=0.6, high=1.85, source="site survey")` *is* a `float` (or `int`, `str`, `tuple`): arithmetic,
ROS and JSON see the number, and its unit, range, basis and citation ride along. `Space(obj)` turns any dataclass of
them into something you can sample and check, and `plain(obj)` strips the notes at a runtime boundary. Domain-free
and stdlib-only: robot_msgs and py_dataclass_viewer are built on it.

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
