"""Space: a dataclass of Values seen as a space you can sample and check against."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

import pytest

from dataclass_values import (
    Basis,
    Choice,
    LogUniform,
    Normal,
    Space,
    TupleValue,
    Uniform,
    Value,
    meta,
)


@dataclass(frozen=True)
class Point:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0


@dataclass(frozen=True)
class Pose:
    position: Point = field(default_factory=Point)
    label: str = ""


def ranged_pose() -> Pose:
    return Pose(
        position=Point(
            x=Value(0.5, "m", low=0.4, high=0.6, source="bin centre ± 10 cm"),
            y=0.0,
            z=Value(0.3, "m", dist=Normal(0.3, 0.01), low=0.25, high=0.35),
        ),
    )


# ── sampling ─────────────────────────────────────────────────────────────────


def test_sample_returns_the_same_class_drawn_inside_every_range():
    space = Space(ranged_pose())
    for seed in range(200):
        drawn = space.sample(random.Random(seed))
        assert type(drawn) is Pose and type(drawn.position) is Point
        assert 0.4 <= drawn.position.x <= 0.6
        assert 0.25 <= drawn.position.z <= 0.35
        assert drawn.position.y == 0.0  # no range, unchanged
        assert meta(drawn.position.x)["basis"] is Basis.SAMPLED
    assert space.sample(random.Random(7)) == space.sample(random.Random(7))
    assert len({space.sample(random.Random(s)).position.x for s in range(20)}) > 10


def test_a_sampled_value_keeps_its_unit_source_and_range_and_notes_where_it_came_from():
    drawn = Space(ranged_pose()).sample(random.Random(1)).position.x
    m = meta(drawn)
    assert (m["unit"], m["low"], m["high"], m["source"]) == ("m", 0.4, 0.6, "bin centre ± 10 cm")
    assert m["notes"].startswith("sampled from 0.5")


def test_the_authored_instance_is_untouched():
    pose = ranged_pose()
    Space(pose).sample(random.Random(0))
    assert meta(pose.position.x)["basis"] is None and pose.position.x == 0.5


def test_sample_without_an_rng_still_works():
    assert 0.4 <= Space(ranged_pose()).sample().position.x <= 0.6


def test_distributions_draw_inside_their_clamps():
    @dataclass(frozen=True)
    class Scene:
        gauss: float
        log: float
        uni: float

    scene = Scene(
        Value(1.0, dist=Normal(1.0, 5.0), low=0.0, high=2.0),
        Value(1.0, dist=LogUniform(0.1, 10.0), low=0.1, high=10.0),
        Value(1.0, dist=Uniform(0.0, 3.0), low=0.0, high=2.0),
    )
    for seed in range(100):
        drawn = Space(scene).sample(random.Random(seed))
        assert 0.0 <= drawn.gauss <= 2.0 and 0.1 <= drawn.log <= 10.0 and 0.0 <= drawn.uni <= 2.0


def test_step_snaps_and_ints_stay_ints():
    @dataclass(frozen=True)
    class Rack:
        pitch_mm: float
        slots: int

    rack = Rack(Value(5.0, low=0.0, high=10.0, step=2.5), Value(4, low=1, high=9, step=2))
    for seed in range(50):
        drawn = Space(rack).sample(random.Random(seed))
        assert drawn.pitch_mm % 2.5 == 0
        assert type(drawn.slots.value) is int and (drawn.slots - 1) % 2 == 0


def test_plain_and_sample_on_a_dataclass_with_a_tuple_of_values():
    @dataclass(frozen=True)
    class Belt:
        width_m: float
        items: tuple = ()

    belt = Belt(Value(1.2, "m", low=0.6, high=1.85), (Value(1, low=0, high=3), 2))
    drawn = Space(belt).sample(random.Random(1))
    assert meta(drawn.width_m)["basis"] is Basis.SAMPLED and 0.6 <= drawn.width_m <= 1.85
    assert drawn.items[1] == 2 and meta(drawn.items[0])["basis"] is Basis.SAMPLED


def test_a_string_choice_is_sampled():
    @dataclass(frozen=True)
    class Gripper:
        kind: str

    seen = {
        Space(Gripper(Value("suction", choices=("suction", "jaw", "hook"))))
        .sample(random.Random(s))
        .kind
        for s in range(40)
    }
    assert seen == {"suction", "jaw", "hook"}


def test_a_tuple_without_choices_or_dist_is_one_claim_and_is_left_unchanged():
    @dataclass(frozen=True)
    class Rig:
        position_m: tuple
        width_m: float

    position = Value((0.0, 0.0, 0.3), "m", low=(-1, -1, 0), high=(1, 1, 2))
    rig = Rig(position, Value(1.0, "m", low=0.5, high=1.5))
    for seed in range(5):
        drawn = Space(rig).sample(random.Random(seed))
        assert drawn.position_m is position
        assert meta(drawn.width_m)["basis"] is Basis.SAMPLED


def test_a_tuple_is_drawn_from_choices_or_a_choice_dist():
    options = ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0))
    by_choices = Value(options[0], "m", choices=options)
    by_dist = Value(options[0], "m", choices=options, dist=Choice(options, (0.2, 0.3, 0.5)))
    for x in (by_choices, by_dist):
        seen = set()
        for seed in range(30):
            drawn = Space(x).sample(random.Random(seed))
            assert type(drawn) is TupleValue and tuple(drawn) in options
            assert meta(drawn)["basis"] is Basis.SAMPLED and drawn.unit == "m"
            seen.add(tuple(drawn))
        assert len(seen) > 1


# ── contains / violations ────────────────────────────────────────────────────


def test_sampled_instances_are_inside_their_space():
    space = Space(ranged_pose())
    assert all(space.contains(space.sample(random.Random(s))) for s in range(50))


def test_violations_name_every_broken_field_by_dotted_path():
    space = Space(ranged_pose())
    good = Pose(position=Point(x=0.45, y=9.0, z=0.3))
    bad = Pose(position=Point(x=0.7, y=0.0, z=0.2))
    assert space.contains(good) and space.violations(good) == []
    assert not space.contains(bad)
    broken = space.violations(bad)
    assert [line.split(" ")[0] for line in broken] == ["position.x=0.7", "position.z=0.2"]
    assert broken[0] == "position.x=0.7 outside [0.4, 0.6]"


def test_violations_report_choices():
    @dataclass(frozen=True)
    class Gripper:
        kind: str

    space = Space(Gripper(Value("jaw", choices=("jaw", "hook"))))
    assert space.contains(Gripper("hook"))
    assert space.violations(Gripper("magnet")) == ["kind='magnet' not one of ('jaw', 'hook')"]


def test_contains_checks_tuples_elementwise():
    @dataclass(frozen=True)
    class Rig:
        position_m: tuple

    space = Space(Rig(Value((0.5, 0.5), low=(0.0, 0.0), high=(1.0, 1.0))))
    assert space.contains(Rig((0.9, 0.1)))
    assert not space.contains(Rig((0.5, 9.0)))


def test_contains_refuses_a_different_type():
    with pytest.raises(TypeError, match="cannot hold"):
        Space(ranged_pose()).contains(Point())


# ── extension hooks: a subclass adds bounds the base knows nothing about ─────


class Capped(Space):
    """A subclass bounding a plain `count` attribute, the way robot_msgs bounds array fields."""

    def __init__(self, instance, *, cap: int) -> None:
        super().__init__(instance)
        self.cap = cap

    def extra_draw(self, drawn, rng):
        from dataclasses import replace

        return replace(drawn, count=rng.randint(0, self.cap))

    def extra_violations(self, other):
        return [f"count={other.count} above cap {self.cap}"] if other.count > self.cap else []


@dataclass(frozen=True)
class Counted:
    width_m: float = 1.0
    count: int = 0


def test_a_subclass_can_add_draws_and_checks_through_the_hooks():
    space = Capped(Counted(Value(1.0, low=0.5, high=1.5)), cap=3)
    drawn = space.sample(random.Random(2))
    assert type(drawn) is Counted and 0 <= drawn.count <= 3
    assert meta(drawn.width_m)["basis"] is Basis.SAMPLED
    assert space.contains(drawn)
    assert space.violations(Counted(1.0, 9)) == ["count=9 above cap 3"]
    # the scalar ranges are still checked alongside the extra ones
    assert len(space.violations(Counted(2.0, 9))) == 2


def test_the_base_hooks_add_nothing():
    pose = ranged_pose()
    assert Space(pose).extra_draw(pose, random.Random(0)) is pose
    assert Space(pose).extra_violations(pose) == []
