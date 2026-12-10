# Add a kind of bound

`Space` knows `[low, high]` (elementwise for tuples), `choices` and per-value distributions. For anything else —
numpy array bounds, a sum over fields, a geometric constraint — subclass it and override two hooks. Where they run:

```mermaid
flowchart TB
  subgraph kinds["Kinds of bound Space knows out of the box"]
    direction LR
    range["low / high<br/>(tuples elementwise,<br/>step snaps)"]
    choices["choices"]
    dist["dist: Uniform · Normal ·<br/>LogUniform · Choice"]
  end
  kinds --> sample["sample(rng)"]
  kinds --> violations["violations(other)"]
  sample --> scalar_draw["redraw every ranged Value<br/>(nested dataclasses, lists, tuples)"]
  scalar_draw --> extra_draw["extra_draw(drawn, rng)<br/>your hook"]
  extra_draw --> drawn(["the same dataclass"])
  violations --> scalar_check["one line per field<br/>out of range or off choices"]
  scalar_check --> extra_violations["+ extra_violations(other)<br/>your hook"]
  extra_violations --> lines(["list of lines;<br/>contains() is 'no lines'"])
  classDef hook stroke-width:3px,stroke-dasharray:4 3
  class extra_draw,extra_violations hook
```

```python
from dataclass_values import Space

class MySpace(Space):
    def extra_draw(self, drawn, rng):
        """Take the instance with its scalars already drawn; redraw or repair what this space adds."""
        return drawn

    def extra_violations(self, other):
        """One line per way `other` breaks a bound this space adds."""
        return []
```

`sample()` calls `extra_draw` after the scalar draw; `violations()` (and so `contains()`) appends `extra_violations`.
robot_msgs uses these for numpy array fields. The [gallery example](../gallery/plot_05_extend_a_space.md) adds a
sum constraint.
