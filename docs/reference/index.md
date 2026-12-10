# Reference

Generated from the code's docstrings. Everything here is importable from `dataclass_values`.

## `Value` and its carriers

`Value(raw, unit=None, *, low, high, step, choices, dist, basis, source, measured_by, notes, date_accessed)` returns a
`FloatValue`, `IntValue`, `StrValue` or `TupleValue`. `v` is a short alias.

::: dataclass_values.values.Value
    options:
      members: [value, meta]

::: dataclass_values.values.TupleValue

## `Source` and `Basis`

::: dataclass_values.values.Source

::: dataclass_values.values.Basis

## Distributions

::: dataclass_values.values.Uniform

::: dataclass_values.values.Normal

::: dataclass_values.values.LogUniform

::: dataclass_values.values.Choice

## Helpers

::: dataclass_values.values.meta

::: dataclass_values.values.plain

## `Space`

::: dataclass_values.space.Space
