"""Value, the four carriers, meta and plain: a number that remembers where it came from."""

from __future__ import annotations

import copy
import pickle
import shutil
import subprocess
import sys
import tempfile
import typing
from dataclasses import dataclass
from pathlib import Path

import pytest

import dataclass_values
from dataclass_values import Basis, Source, TupleValue, Value, meta, plain
from dataclass_values.values import FloatValue, IntValue, StrValue

SRC = Path(__file__).resolve().parents[1] / "src"


def test_the_package_is_stdlib_only():
    code = "import sys, dataclass_values; print(sorted(m for m in sys.modules if m == 'numpy'))"
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, env={"PYTHONPATH": str(SRC)}
    )
    assert out.stdout.strip() == "[]", out.stderr


def test_public_names():
    assert set(dataclass_values.__all__) == {
        "Basis", "Choice", "FloatValue", "IntValue", "LogUniform", "Normal", "Source", "Space",
        "StrValue", "TupleValue", "Uniform", "Value", "meta", "plain", "v",
    }  # fmt: skip
    assert dataclass_values.v is Value


# ── scalars ──────────────────────────────────────────────────────────────────


def test_carriers_are_their_builtins():
    assert type(Value(1.2, "m")) is FloatValue
    assert type(Value(25)) is IntValue
    assert type(Value("x")) is StrValue
    assert isinstance(Value(1.2), float) and isinstance(Value(1.2), Value)
    assert isinstance(Value(25), int)
    assert isinstance(Value("x"), str)


def test_arithmetic_returns_a_plain_number():
    assert Value(1.2, "m") * 2 == 2.4
    assert type(Value(1.2, "m") * 2) is float


def test_range_and_choices_are_checked_at_construction():
    with pytest.raises(ValueError, match="outside"):
        Value(2.0, low=0.6, high=1.85)
    with pytest.raises(ValueError, match="not one of"):
        Value(3, choices=(1, 2))
    assert Value(1.85, low=0.6, high=1.85) == 1.85


@pytest.mark.parametrize("bad", [True, None, [1, 2], {"a": 1}])
def test_bool_none_and_other_types_are_refused(bad):
    with pytest.raises(TypeError):
        Value(bad)


def test_immutable_and_meta():
    x = Value(1.2, "m", basis=Basis.CHOSEN, source="s")
    with pytest.raises(AttributeError):
        x.unit = "cm"
    assert meta(x)["basis"] is Basis.CHOSEN
    assert meta(x)["unit"] == "m" and meta(x)["source"] == "s"
    assert meta(1.2) is None


def test_basis_is_a_string():
    assert Basis.CHOSEN == "chosen" and str(Basis.SAMPLED) == "sampled"


def test_value_property_is_the_builtin():
    assert type(Value(1.2).value) is float
    assert type(Value(2).value) is int
    assert type(Value("x").value) is str
    assert type(Value((1, 2)).value) is tuple


def test_equality_and_hash_are_on_the_number():
    assert Value(1.2, "m", source="a") == Value(1.2, "cm", source="b") == 1.2
    assert hash(Value(1.2, "m")) == hash(1.2)


def test_copy_and_pickle_keep_the_evidence():
    x = Value(1.2, "m", low=0.6, high=1.85, basis=Basis.CHOSEN, source="s")
    for y in (copy.copy(x), copy.deepcopy(x), pickle.loads(pickle.dumps(x))):
        assert y.meta() == x.meta()
        assert type(y) is FloatValue


def test_plain_and_nested_containers():
    @dataclass(frozen=True)
    class Belt:
        width_m: float
        items: tuple = ()
        tags: list | None = None

    belt = Belt(Value(1.2, "m"), (Value(1, low=0, high=3), 2), [Value("a"), "b"])
    bare = plain(belt)
    assert type(bare.width_m) is float
    assert type(bare.items[0]) is int
    assert type(bare.tags[0]) is str and isinstance(bare.tags, list)
    assert bare == belt  # equal on the numbers
    assert plain(1.5) == 1.5


# ── typing.overload ──────────────────────────────────────────────────────────


def test_four_overloads_are_registered_in_order():
    ns = {
        "IntValue": IntValue, "FloatValue": FloatValue, "StrValue": StrValue,
        "TupleValue": TupleValue, "Distribution": typing.Any, "Basis": Basis, "Source": Source,
    }  # fmt: skip
    returns = [typing.get_type_hints(o, ns)["return"] for o in typing.get_overloads(Value.__new__)]
    assert returns == [IntValue, FloatValue, StrValue, TupleValue]


@pytest.mark.skipif(not shutil.which("pyright"), reason="pyright is not installed")
def test_type_checker_infers_the_carrier():
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "t.py").write_text(
            "from dataclass_values import Value\n"
            "reveal_type(Value(1.2))\nreveal_type(Value(25))\n"
            "reveal_type(Value('x'))\nreveal_type(Value((1, 2)))\n"
        )
        Path(tmp, "pyrightconfig.json").write_text(
            f'{{"extraPaths": ["{SRC}"], "pythonVersion": "3.11"}}'
        )
        out = subprocess.run(
            ["pyright", "t.py"], cwd=tmp, capture_output=True, text=True, timeout=120
        ).stdout
    for expected in ('"FloatValue"', '"IntValue"', '"StrValue"', '"TupleValue"'):
        assert expected in out


# ── tuples ───────────────────────────────────────────────────────────────────


def test_a_tuple_carrier_that_is_still_a_tuple():
    xyz = Value((0.0, 0.0, 0.3), "m", basis=Basis.MEASURED, source="rig")
    assert type(xyz) is TupleValue and isinstance(xyz, tuple) and isinstance(xyz, Value)
    assert xyz == (0.0, 0.0, 0.3) and xyz[2] == 0.3 and len(xyz) == 3
    x, y, z = xyz
    assert (x, y, z) == (0.0, 0.0, 0.3)
    assert (xyz.unit, xyz.basis, xyz.source) == ("m", Basis.MEASURED, "rig")
    assert type(xyz.value) is tuple


def test_tuple_limits_are_checked_elementwise():
    Value((0.0, 0.5, 1.0), low=(-1.0, 0.0, 0.0), high=(1.0, 1.0, 2.0))
    with pytest.raises(ValueError):
        Value((0.0, 0.5, 2.5), low=(-1.0, 0.0, 0.0), high=(1.0, 1.0, 2.0))  # only the last is out
    with pytest.raises(ValueError):
        Value((-0.5, 0.5, 1.0), low=(0.0, 0.0, 0.0), high=(1.0, 1.0, 2.0))  # only the first is out


def test_tuple_range_is_not_lexicographic():
    # (0.5, 9.0) <= (1.0, 1.0) is True as a tuple comparison; elementwise it is out of range
    with pytest.raises(ValueError):
        Value((0.5, 9.0), low=(0.0, 0.0), high=(1.0, 1.0))


def test_scalar_limits_apply_to_every_element_and_a_wrong_length_is_refused():
    Value((0.1, 0.9), low=0.0, high=1.0)
    with pytest.raises(ValueError):
        Value((0.1, 1.9), low=0.0, high=1.0)
    with pytest.raises(ValueError, match="elements"):
        Value((0.1, 0.9), low=(0.0, 0.0, 0.0), high=(1.0, 1.0, 1.0))


def test_choices_work_on_tuples():
    Value((1, 2), choices=((1, 2), (3, 4)))
    with pytest.raises(ValueError):
        Value((5, 6), choices=((1, 2), (3, 4)))


def test_tuple_is_immutable_and_survives_copy_and_pickle():
    xyz = Value((1.0, 2.0, 3.0), "m", low=(0, 0, 0), high=(5, 5, 5), source="s")
    with pytest.raises(AttributeError):
        xyz.unit = "cm"
    for y in (copy.copy(xyz), copy.deepcopy(xyz), pickle.loads(pickle.dumps(xyz))):
        assert type(y) is TupleValue and y == (1.0, 2.0, 3.0) and y.meta() == xyz.meta()


def test_plain_returns_a_bare_tuple_inside_a_dataclass():
    @dataclass(frozen=True)
    class Rig:
        position_m: tuple
        gains: tuple = (1.0, 0.1)

    rig = Rig(Value((0.0, 0.0, 0.3), "m"))
    assert type(plain(rig).position_m) is tuple
    assert type(plain(rig.position_m)) is tuple
    assert plain(rig).position_m == (0.0, 0.0, 0.3)


def test_range_error_keeps_its_closing_paren_around_the_citation():
    """The refusal names its citation in balanced parentheses, and drops them when there is nothing to name.

    WHY: the message was built then `.rstrip(" ()")`-ed, which also ate the closing paren of a real citation
    (gallery 02 printed `... (https://robotiq.com/2f85-manual.pdf p.125`)."""
    manual = Source("https://robotiq.com/2f85-manual.pdf", page=125)
    with pytest.raises(ValueError) as cited:
        Value(120.0, "mm", low=0.0, high=85.0, source=manual)
    assert str(cited.value) == "120.0 outside [0.0, 85.0] (https://robotiq.com/2f85-manual.pdf p.125)"
    with pytest.raises(ValueError) as unit_only:
        Value(9.0, "m", low=0.6, high=1.85)
    assert str(unit_only.value) == "9.0 outside [0.6, 1.85] (m)"
    with pytest.raises(ValueError) as bare:
        Value(9.0, low=0.6, high=1.85)
    assert str(bare.value) == "9.0 outside [0.6, 1.85]"
