"""Release gate: one test per promise in the contract (docs/explanation/contract.md), called exactly as a user would.

Public imports only. Read top to bottom: Value, Source, meta/plain, Basis, distributions, Space,
then the stdlib-only promise.
"""

from __future__ import annotations

import copy
import pickle
import random
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from dataclass_values import (
    Basis,
    Choice,
    FloatValue,
    IntValue,
    LogUniform,
    Normal,
    Source,
    Space,
    StrValue,
    TupleValue,
    Uniform,
    Value,
    meta,
    plain,
    v,
)

SRC = Path(__file__).resolve().parents[1] / "src"


@dataclass(frozen=True)
class Belt:
    width_m: float = Value(1.2, "m", low=0.6, high=1.85, basis=Basis.CHOSEN, source="site survey")
    speed_mps: float = Value(0.5, "m/s", dist=Normal(0.5, 0.05), low=0.2, high=0.8)
    label: str = "line 1"


@dataclass(frozen=True)
class Cell:
    belt: Belt = field(default_factory=Belt)
    joints_rad: tuple = (Value(0.1, "rad", low=-1.0, high=1.0), Value(0.2, "rad", low=-1.0, high=1.0))


# ── Value ────────────────────────────────────────────────────────────────────


def test_value_is_the_builtin_carrier_for_float_int_str_and_tuple():
    """Value(raw, unit) returns FloatValue/IntValue/StrValue/TupleValue, each still the builtin."""
    for raw, carrier, builtin in (
        (1.2, FloatValue, float),
        (25, IntValue, int),
        ("suction", StrValue, str),
        ((0.0, 0.0, 0.3), TupleValue, tuple),
    ):
        carried = Value(raw, "m")
        assert type(carried) is carrier
        assert isinstance(carried, builtin) and isinstance(carried, Value)
        assert carried == raw and carried.unit == "m"


def test_arithmetic_on_a_value_returns_a_plain_number():
    """A derived number is a new claim: `width * 2` is a bare float with no evidence."""
    doubled = Belt().width_m * 2
    assert doubled == 2.4 and type(doubled) is float and meta(doubled) is None


def test_value_outside_low_high_is_refused_at_construction():
    """Value(..., low, high) raises ValueError outside [low, high]; the bounds are inclusive."""
    assert Value(0.6, low=0.6, high=1.85) == 0.6
    with pytest.raises(ValueError, match="outside"):
        Value(2.0, "m", low=0.6, high=1.85)


def test_tuple_value_is_checked_elementwise():
    """A tuple's low/high are checked per element (a scalar bound applies to each), not lexically."""
    assert Value((0.0, 1.5), low=(-1, 0), high=(1, 2)) == (0.0, 1.5)
    with pytest.raises(ValueError, match="outside"):
        Value((0.0, 3.0), low=(-1, 0), high=(1, 2))
    with pytest.raises(ValueError, match="outside"):
        Value((0.5, 5.0), low=0.0, high=1.0)


def test_value_not_in_choices_is_refused_at_construction():
    """Value(..., choices=) raises ValueError when the raw value is not one of them."""
    assert Value("jaw", choices=("suction", "jaw")) == "jaw"
    with pytest.raises(ValueError, match="not one of"):
        Value("hook", choices=("suction", "jaw"))


@pytest.mark.parametrize("cannot_carry", [True, None, [1.0], {"x": 1}])
def test_bool_none_and_other_types_are_refused(cannot_carry):
    """Only float, int, str and tuple carry evidence; anything else is a TypeError."""
    with pytest.raises(TypeError):
        Value(cannot_carry)


def test_v_is_a_short_alias_for_value():
    """`v` is `Value`."""
    assert v is Value and type(v(1.2, "m")) is FloatValue


def test_value_is_immutable():
    """Evidence cannot be edited after construction; write a new Value instead."""
    width = Belt().width_m
    with pytest.raises(AttributeError, match="immutable"):
        width.unit = "mm"


def test_value_keeps_its_evidence_through_copy_and_pickle():
    """copy, deepcopy and pickle return the same carrier with the same evidence."""
    width = Belt().width_m
    for clone in (copy.copy(width), copy.deepcopy(width), pickle.loads(pickle.dumps(width))):
        assert type(clone) is FloatValue and clone == 1.2 and meta(clone) == meta(width)


# ── Source ───────────────────────────────────────────────────────────────────


def test_source_cites_url_page_and_quote_on_a_value():
    """Value(..., source=Source(url, page=, quote=)) keeps the citation; str(source) is `url p.N`."""
    manual = Source(
        "https://example.com/2f85.pdf", kind="manufacturer", page=125, quote="Stroke 85 mm"
    )
    stroke = Value(85.0, "mm", basis=Basis.DATASHEET, source=manual)
    assert stroke == 85.0
    assert stroke.source is manual and stroke.source.quote == "Stroke 85 mm"
    assert str(manual) == "https://example.com/2f85.pdf p.125"
    assert str(Source("https://example.com/2f85.pdf")) == "https://example.com/2f85.pdf"


def test_a_plain_string_source_still_works():
    """`source=` also takes a plain string, so every pre-Source call keeps working."""
    assert Belt().width_m.source == "site survey"


# ── meta / plain ─────────────────────────────────────────────────────────────


def test_meta_returns_the_evidence_or_none_for_a_plain_value():
    """meta(x) is the evidence dict for a Value and None for a bare builtin."""
    evidence = meta(Belt().width_m)
    assert evidence["unit"] == "m" and evidence["low"] == 0.6 and evidence["high"] == 1.85
    assert evidence["basis"] is Basis.CHOSEN and evidence["source"] == "site survey"
    assert meta(1.2) is None


def test_plain_strips_every_value_through_dataclasses_lists_and_tuples():
    """plain(obj) returns the same structure with bare builtins only."""
    stripped = plain(Cell())
    assert type(stripped) is Cell
    assert type(stripped.belt.width_m) is float and type(stripped.belt.speed_mps) is float
    assert [type(joint) for joint in stripped.joints_rad] == [float, float]
    assert type(plain(Value((0.0, 0.3), "m"))) is tuple
    assert plain([Value(1, "count"), 2]) == [1, 2] and type(plain([Value(1)])[0]) is int


# ── Basis and distributions ─────────────────────────────────────────────────


def test_basis_is_a_string_enum_of_six_kinds():
    """Basis has CHOSEN DATASHEET MARKET ASSUMED MEASURED SAMPLED and each is a str."""
    assert [kind.name for kind in Basis] == [
        "CHOSEN", "DATASHEET", "MARKET", "ASSUMED", "MEASURED", "SAMPLED",
    ]  # fmt: skip
    assert Basis.MEASURED == "measured" and isinstance(Basis.SAMPLED, str)


def test_distributions_draw_from_an_rng():
    """Uniform, Normal, LogUniform and Choice each `.draw(rng)` a value from their shape."""
    rng = random.Random(0)
    for _ in range(100):
        assert 1.0 <= Uniform(1.0, 2.0).draw(rng) <= 2.0
        assert 0.01 <= LogUniform(0.01, 10.0).draw(rng) <= 10.0
        assert Choice(("jaw", "suction"), (0.5, 0.5)).draw(rng) in ("jaw", "suction")
    normal_draws = [Normal(5.0, 0.1).draw(rng) for _ in range(500)]
    assert abs(sum(normal_draws) / len(normal_draws) - 5.0) < 0.05


# ── Space ────────────────────────────────────────────────────────────────────


def test_space_sample_returns_the_same_class_with_ranged_fields_redrawn_as_sampled():
    """Space(obj).sample() is the same class, every ranged Value drawn in range, basis=SAMPLED."""
    cell = Cell()
    for seed in range(50):
        drawn = Space(cell).sample(random.Random(seed))
        assert type(drawn) is Cell and drawn.belt.label == "line 1"
        for ranged in (drawn.belt.width_m, drawn.belt.speed_mps, *drawn.joints_rad):
            assert meta(ranged)["basis"] is Basis.SAMPLED
            assert meta(ranged)["low"] <= ranged <= meta(ranged)["high"]
        assert drawn.belt.width_m.unit == "m" and drawn.belt.width_m.source == "site survey"


def test_space_sample_is_reproducible_and_leaves_the_authored_instance_untouched():
    """The same seeded rng draws the same instance; the instance sampled from is unchanged."""
    cell = Cell()
    first = Space(cell).sample(random.Random(7))
    second = Space(cell).sample(random.Random(7))
    assert plain(first) == plain(second)
    assert cell == Cell() and meta(cell.belt.width_m)["basis"] is Basis.CHOSEN
    assert isinstance(Space(cell).sample(), Cell)  # no rng is fine too


def test_space_violations_name_every_broken_field_by_dotted_path():
    """violations(other) is one line per out-of-range field, `belt.width_m=9.0 outside [...]`."""
    broken = Cell(belt=Belt(width_m=9.0, speed_mps=0.1), joints_rad=(0.0, 5.0))
    assert Space(Cell()).violations(broken) == [
        "belt.width_m=9.0 outside [0.6, 1.85]",
        "belt.speed_mps=0.1 outside [0.2, 0.8]",
        "joints_rad[1]=5.0 outside [-1.0, 1.0]",
    ]
    assert Space(Cell()).violations(Cell()) == []


def test_space_violations_report_choices():
    """A field with choices is reported when `other` holds something else."""

    @dataclass(frozen=True)
    class Gripper:
        kind: str = Value("jaw", choices=("jaw", "suction"))

    assert Space(Gripper()).violations(Gripper("hook")) == [
        "kind='hook' not one of ('jaw', 'suction')"
    ]


def test_space_contains_every_sample_and_refuses_another_type():
    """contains(other) is True for every sample, False when out of range, TypeError across types."""
    space = Space(Cell())
    assert all(space.contains(space.sample(random.Random(seed))) for seed in range(50))
    assert not space.contains(Cell(belt=Belt(width_m=9.0)))
    with pytest.raises(TypeError):
        space.contains(Belt())


def test_space_subclass_hooks_add_draws_and_violations():
    """Overriding extra_draw(drawn, rng) and extra_violations(other) extends a Space."""

    class LabelledSpace(Space):
        def extra_draw(self, drawn, rng):
            return Belt(drawn.width_m, drawn.speed_mps, label=rng.choice(("line 1", "line 2")))

        def extra_violations(self, other):
            return [] if other.label.startswith("line") else [f"label={other.label!r}"]

    space = LabelledSpace(Belt())
    labels = {space.sample(random.Random(seed)).label for seed in range(30)}
    assert labels == {"line 1", "line 2"}
    assert space.violations(Belt(label="dock")) == ["label='dock'"]
    assert Space(Belt()).extra_violations(Belt()) == []


# ── stdlib only ──────────────────────────────────────────────────────────────


def test_import_pulls_in_only_the_standard_library():
    """Importing dataclass_values in an isolated interpreter loads no third-party module."""
    check = (
        "import sys\n"
        f"sys.path.insert(0, {str(SRC)!r})\n"
        "before = set(sys.modules)\n"
        "import dataclass_values\n"
        "loaded = {name.split('.')[0] for name in set(sys.modules) - before}\n"
        "print(sorted(loaded - set(sys.stdlib_module_names) - {'dataclass_values'}))\n"
    )
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-c", check], capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "[]"
