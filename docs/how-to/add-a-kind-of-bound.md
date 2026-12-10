# Add a kind of bound

`Space` knows `[low, high]` (elementwise for tuples), `choices` and per-value distributions. For anything else —
numpy array bounds, a sum over fields, a geometric constraint — subclass it and override two hooks:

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
