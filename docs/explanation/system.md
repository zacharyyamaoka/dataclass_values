# System

The parts and how a value flows through them, at a glance. Drawn by hand from `src/dataclass_values/`; keep it true
when the code changes.

<!-- --8<-- [start:diagram] -->
```mermaid
flowchart TB
  source[/"Source(url, page=, quote=)<br/>the datasheet citation"/] --> value
  value["Value(85.0, 'mm', low=, high=, dist=,<br/>basis=, source=)<br/>IS a float · int · str · tuple"] --> authored
  value -. "outside [low, high]<br/>or not in choices" .-> refused(["ValueError at construction"])
  authored["a dataclass of Values<br/>(the authored config)"] --> space["Space(obj)"]
  space -- "sample(rng)" --> drawn["the same dataclass,<br/>ranged fields redrawn,<br/>basis=SAMPLED"]
  candidate(["a measured or candidate<br/>instance"]) --> space
  space -- "violations(other)<br/>contains(other)" --> lines(["'position.x=0.7 outside [0.4, 0.6]'"])
  authored -- "plain(obj)" --> runtime["the same dataclass,<br/>bare float · int · str · tuple"]
  drawn -- "plain(obj)" --> runtime
  runtime --> consumers[("runtime code:<br/>ROS · JSON · numpy")]
  robotparts[("robotparts<br/>Spec.to_value()")] -.-> value
  viewer[("py_dataclass_viewer<br/>edits the config")] -.-> authored
  robot_msgs[("robot_msgs<br/>subclasses Space")] -.-> space
```
<!-- --8<-- [end:diagram] -->

Solid arrows are calls into this package; the dotted arrow out of `Value` is a refusal, and the dotted arrows from the
cylinders are the packages that use it (robotparts emits cited Values, py_dataclass_viewer edits a config of them, robot_msgs adds
array bounds to `Space`). The authored instance is never changed: `sample()` and `plain()` return new objects.

## The parts

| Part | Job | Code |
|---|---|---|
| `Value(raw, unit, *, low, high, step, choices, dist, basis, source, …)` | Pick the carrier for `raw` and attach the evidence; refuse an out-of-range or off-choice number where it is written. | `src/dataclass_values/values.py` · `Value.__new__` |
| `FloatValue` · `IntValue` · `StrValue` · `TupleValue` | The carriers: each subclasses `Value` *and* the builtin, so code sees the number; arithmetic returns a plain number. | `src/dataclass_values/values.py` |
| `Source` | A citation precise enough to find the words again (url, kind, page, quote, raw, applies_to). | `src/dataclass_values/values.py` · `Source` |
| `Basis` | Where the number came from: chosen, datasheet, market, assumed, measured, sampled. | `src/dataclass_values/values.py` · `Basis` |
| `Uniform` · `Normal` · `LogUniform` · `Choice` | Per-value distributions, each with `.draw(rng)`. | `src/dataclass_values/values.py` |
| `Space(obj).sample(rng)` | Walk the dataclass (nested, lists, tuples), redraw every ranged Value, clip, round, snap to `step`, mark `SAMPLED`. | `src/dataclass_values/space.py` · `Space._draw` |
| `Space(obj).violations(other)` / `contains(other)` | Check another instance against the ranges, one line per field by dotted path. | `src/dataclass_values/space.py` · `Space._check` |
| `extra_draw` / `extra_violations` | The two hooks a subclass overrides to add a kind of bound (robot_msgs: numpy arrays). | `src/dataclass_values/space.py` |
| `plain(obj)` · `meta(x)` | Strip every Value to its builtin at a runtime boundary; read one value's evidence as a dict. | `src/dataclass_values/values.py` |
