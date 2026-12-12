# Release gate

```mermaid
flowchart LR
  contract[contract.md promise] --> test[one test in tests/test_api.py]
  test --> imports[public imports only]
  imports --> result{{pass / fail}}
```


Every promise in the [contract](contract.md) has one test in
[`tests/test_api.py`](https://github.com/zacharyyamaoka/dataclass_values/blob/main/tests/test_api.py), called with
public imports only, exactly as a user would. (README `## API` moved here and to the contract with the package
standard, [the adoption record](../peps/0001-adopt-the-package-standard.md).)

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

Full suite: 72 passed, 1 skipped (the pyright check skips when pyright is absent; `tests/test_readme.py`, added with
the package standard, runs the README quick start). Rerun from a checkout:

```bash
env -u VIRTUAL_ENV uv run --isolated --extra test python -m pytest -q
```
