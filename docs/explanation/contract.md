# Contract

What goes in, what comes out, and what it refuses. Anything a caller may rely on is written here; anything not
written here may change.

```mermaid
flowchart LR
  given([Value raw + unit, bounds, dist, basis, Source]) --> value[Value: FloatValue / IntValue / StrValue / TupleValue]
  value --> space[Space instance]
  space --> sample([sample: same class, basis SAMPLED])
  space --> viol([violations: one line per field])
  value --> plain([plain: the builtin])
  value -.-> refused{{ValueError outside range or choices, TypeError for bool and None}}
```

## In

- `Value(raw, unit=None, *, low, high, step, choices, dist, basis, source, measured_by, notes, date_accessed)`.
  `raw` is a `float`, `int`, `str` or `tuple`; the value is first and unnamed, the unit optionally second, everything
  else keyword-only.
- `source` is a `Source(url, *, kind, page, quote, raw, applies_to)` or a plain `str`.
- `basis` is a `Basis`: `CHOSEN DATASHEET MARKET ASSUMED MEASURED SAMPLED` (a `StrEnum`).
- `dist` is one of `Uniform(low, high)`, `Normal(mean, std)`, `LogUniform(low, high)`, `Choice(options, weights)`;
  each has `.draw(rng)`.
- `Space(instance)` takes any dataclass instance (nested dataclasses, lists and tuples are walked).

## Out

- `Value(...)` returns `FloatValue | IntValue | StrValue | TupleValue`, each a subclass of both `Value` and the builtin,
  so `isinstance(x, float)` and `isinstance(x, Value)` are both true. Its evidence is read as attributes
  (`x.unit`, `x.source`, …), `x.meta()` / `meta(x)` (a dict; `None` for a plain value), or `x.value` (the builtin).
- Arithmetic on a Value returns a plain builtin.
- A Value is immutable and survives `copy`, `deepcopy`, `dataclasses.asdict` and `pickle` with its evidence.
- `str(source)` is `url p.N` (or `url` without a page).
- `plain(obj)` returns the same structure with every Value replaced by its builtin.
- `Space(obj).sample(rng=None)` returns the same class; every Value with a `dist`, `choices` or both `low` and `high`
  is redrawn (from `dist`, else `choices`, else uniform in `[low, high]`), clipped to `[low, high]`, rounded for ints,
  snapped to `step`, and marked `basis=SAMPLED` with `notes="sampled from <original>"`. A `TupleValue` is one claim:
  redrawn only through its own `choices` or `dist`.
- `Space(obj).violations(other)` returns one line per field out of range, by dotted path, with list/tuple elements
  indexed: `position.x=0.7 outside [0.4, 0.6]`, `joints[1]=…`, `gripper='vacuum' not one of ('2f85', 'suction')`.
  `contains(other)` is `not violations(other)`.
- Subclasses add bounds through `extra_draw(drawn, rng)` and `extra_violations(other)`.
- Importing it pulls in the standard library only.

Each promise here has one test: see the [release gate](release-gate.md).

## Refuses (and says why)

- A value outside `[low, high]` (tuples elementwise) or not in `choices`: `ValueError` at construction, naming the
  value, the range and the source.
- A tuple whose bounds have the wrong length: `ValueError`.
- `bool` or `None`: `TypeError` (Python forbids subclassing them; leave them plain). Any other type: `TypeError`.
- Setting an attribute on a Value: `AttributeError` (write a new `Value(...)` in the source).
- `violations()` on an instance of a different class: `TypeError`.
