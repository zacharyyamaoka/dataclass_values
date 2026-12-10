# Tutorial

Learn it by doing, from the simplest use to the most complex. Each step is one example in the
[gallery](../gallery/index.md), in order. The examples are the `examples/plot_NN_*.py` files and run on every docs
build, so what you see here is what the code printed and drew. [Example 00](../gallery/plot_00_at_a_glance.md) is the
whole package in one figure; start there to see where the steps lead.

1. **[A Value is the number](../gallery/plot_01_value_is_the_number.md)** — a float (int, str, tuple) that carries its unit, range, basis and source; arithmetic returns a plain number.
2. **[Cite where a number was read](../gallery/plot_02_cite_a_source.md)** — `Source(url, page=, quote=)`, and what happens when a value is out of its range.
3. **[Sample a Space](../gallery/plot_03_sample_a_space.md)** — the same dataclass, every ranged field redrawn, with the distributions drawn.
4. **[Check a measurement, strip at a boundary](../gallery/plot_04_check_and_strip.md)** — `violations()` by dotted path, drawn as the box a measurement falls outside; `plain()` for JSON.
5. **[Add a kind of bound](../gallery/plot_05_extend_a_space.md)** — subclass `Space` with the two hooks, as robot_msgs does for arrays.

Next: the [how-to guides](../how-to/index.md) for one goal each.
