# dataclass-values

A number that remembers where it came from, and still is the number. Stdlib only.

```python
from dataclasses import dataclass
from dataclass_values import Basis, Normal, Space, Value, plain

@dataclass(frozen=True)
class Belt:
    width_m: float = Value(1.2, "m", low=0.6, high=1.85, basis=Basis.CHOSEN, source="site survey")
    speed_mps: float = Value(0.5, "m/s", dist=Normal(0.5, 0.05), low=0.2, high=0.8)

belt = Belt()
belt.width_m * 2                       # 2.4, a plain float
Space(belt).sample()                   # a Belt, every ranged field redrawn, basis=SAMPLED
Space(belt).violations(Belt(9.0, 0.5)) # ["width_m=9.0 outside [0.6, 1.85]"]
plain(belt)                            # the same Belt with bare floats, for ROS / JSON
```

## Why

The syntax applies to any domain, so it is its own package: robot_msgs is one vocabulary built on it,
py_dataclass_viewer is one app built on it (Zach, 2026-11-10: "the pydataclass syntax can technically
apply to any domain! robot_msgs is just a particular domain.").

Zach's rule (Oct 5 2026, do not re-litigate; decisions live in [`docs/peps/`](docs/peps/README.md)):

- `Value(1.2, "m", low=0.6, high=1.85, basis=Basis.CHOSEN, source="...")` IS the builtin: a
  float/int/str/tuple subclass. "I definitely don't want to have to do `width_m.value`."
- Spaces are derived: `Space(obj).sample()` returns the same class, every ranged value marked
  `basis=SAMPLED`. No second `PoseSpace` class to drift from the one it shadows.
- `plain()` strips the notes at a runtime boundary. "We can use Value wherever we use a raw value
  normally and we can always strip it back to the plain value."

## API

- `Value(raw, unit=None, *, low, high, step, choices, dist, basis, source, measured_by, notes, date_accessed)`
  returns `FloatValue | IntValue | StrValue | TupleValue` (also exported). Refused at construction when
  outside `[low, high]` (tuples elementwise) or not in `choices`. `v` is a short alias.
- `Source(url, *, kind, page, quote, raw, applies_to)`: where in a document a value was read; pass it
  as `source=` (a plain string still works). `str(source)` is `url p.N`. robotparts' `Spec.to_value()`
  emits it, so a catalog number keeps its page and quote inside a config.
- `meta(x)` the evidence dict or `None`; `plain(obj)` strips every `Value`, through dataclasses,
  lists and tuples.
- `Basis`: `CHOSEN DATASHEET MARKET ASSUMED MEASURED SAMPLED` (a `StrEnum`).
- `Uniform`, `Normal`, `LogUniform`, `Choice`: per-value distributions with `.draw(rng)`.
- `Space(instance)`: `.sample(rng=None)` the same class, every ranged `Value` redrawn with
  `basis=SAMPLED`; `.contains(other)` bool; `.violations(other)` one line per broken field, by dotted
  path (`belt.width_m`, `joints[1]`). Subclasses add bounds by overriding the hooks
  `extra_draw(drawn, rng)` and `extra_violations(other)`; robot_msgs uses them for numpy array bounds.
- Imports the standard library only.

## Release gate

Each promise above has one test in [`tests/test_api.py`](tests/test_api.py) (public imports only).

| Promise | Test (`tests/test_api.py::…`) |
|---|---|
| `Value` is the builtin carrier (float/int/str/tuple), `v` its alias | `test_value_is_the_builtin_carrier_for_float_int_str_and_tuple`, `test_v_is_a_short_alias_for_value` |
| Arithmetic returns a plain number | `test_arithmetic_on_a_value_returns_a_plain_number` |
| Refused outside `[low, high]` (tuples elementwise) or not in `choices` | `test_value_outside_low_high_is_refused_at_construction`, `test_tuple_value_is_checked_elementwise`, `test_value_not_in_choices_is_refused_at_construction` |
| bool, None and other types refused | `test_bool_none_and_other_types_are_refused` |
| Immutable; evidence survives copy and pickle | `test_value_is_immutable`, `test_value_keeps_its_evidence_through_copy_and_pickle` |
| `Source` cites url, page, quote; a str still works | `test_source_cites_url_page_and_quote_on_a_value`, `test_a_plain_string_source_still_works` |
| `meta` / `plain` | `test_meta_returns_the_evidence_or_none_for_a_plain_value`, `test_plain_strips_every_value_through_dataclasses_lists_and_tuples` |
| `Basis`, distributions | `test_basis_is_a_string_enum_of_six_kinds`, `test_distributions_draw_from_an_rng` |
| `Space.sample` | `test_space_sample_returns_the_same_class_with_ranged_fields_redrawn_as_sampled`, `test_space_sample_is_reproducible_and_leaves_the_authored_instance_untouched` |
| `Space.violations` / `.contains` | `test_space_violations_name_every_broken_field_by_dotted_path`, `test_space_violations_report_choices`, `test_space_contains_every_sample_and_refuses_another_type` |
| Subclass hooks | `test_space_subclass_hooks_add_draws_and_violations` |
| Stdlib only (isolated interpreter) | `test_import_pulls_in_only_the_standard_library` |

Full suite: 71 passed, 1 skipped (pyright check skips when pyright is absent). Rerun:

```bash
env -u VIRTUAL_ENV uv run --isolated --directory /home/bam/dataclass_values --extra test python -m pytest -q
```
