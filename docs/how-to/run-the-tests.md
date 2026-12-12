# Run the tests and build the docs

```mermaid
flowchart LR
  checkout[checkout] --> pytest[uv run --isolated pytest: stdlib only]
  pytest --> readme[test_readme: quick start runs]
  pytest --> gate[test_api: release gate]
  checkout --> mkdocs[mkdocs serve or build --strict]
```


From a checkout:

```bash
env -u VIRTUAL_ENV uv run --isolated --extra test python -m pytest -q
```

`--isolated` proves the package needs nothing beyond the standard library. `tests/test_readme.py` runs the README's
quick start, so it cannot rot; `tests/test_api.py` is the [release gate](../explanation/release-gate.md).

The docs (Python 3.13, set by `.python-version`; mkdocs-gallery does not run on 3.14 yet):

```bash
uv run --group docs mkdocs serve
```

CI: `test.yml` runs the suite on 3.11–3.13; `docs.yml` checks the package graph, runs the tests and deploys these docs
with `mkdocs build --strict`; `publish.yml` publishes to PyPI on a `v*` tag.
