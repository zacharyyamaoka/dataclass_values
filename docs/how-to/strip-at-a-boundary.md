# Strip the evidence at a runtime boundary

A `Value` already *is* the builtin, so most code never needs to strip it. Do it where a consumer checks exact types or
serializes: a ROS message, `json.dumps`, a numpy array of objects.

```python
from dataclasses import asdict
import json
from dataclass_values import plain

json.dumps(asdict(plain(config)))
```

`plain(obj)` walks dataclasses (init fields), lists and tuples and returns the same structure with every `Value`
replaced by its `float` / `int` / `str` / `tuple`. The authored instance is untouched. For one value, `x.value` is the
plain builtin too.
