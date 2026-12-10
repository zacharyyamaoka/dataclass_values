---
type: decision
id: "0003"
title: "Adopt the package standard"
package: dataclass_values
status: accepted
date: 2026-12-10
decided_by: Zach
supersedes:
superseded_by:
related: ["[[0001-value-is-the-builtin]]"]
tags: [decision]
---

# 0003 · Adopt the package standard

## Context

Zach, 2026-12-10: "all of my packages it would be nice if I get a standard format for them". The standard is the
public copier template [package_template](https://github.com/zacharyyamaoka/package_template); source-highlighter
was the first package moved onto it (its commit `36d8940`). This README had grown an API section and a "Why" section
that repeated PEP 0001, and the repo had no docs site, no examples and no machine-readable Built on / Used by.

## Options

- **Keep the README-only repo.** Cheapest, but every package would keep its own shape, and robot_msgs,
  py_dataclass_viewer and robotparts (which build on this one) could not link to it from a generated graph.
- **Adopt the standard (chosen).** One shape for every package: a light README, Diátaxis docs on MkDocs Material
  with a gallery, docs/peps records, package.toml.

## Decision

Follow package_template, single-language form (src/ tests/ examples/ at the root, no python/ folder):

- `README.md` keeps only the standard headings; its marked sections are included in the docs home.
- The old "API" section became `docs/explanation/contract.md` (what goes in, out, and what is refused) plus
  `docs/reference/index.md` (generated from docstrings); the old "Why" section is PEP 0001 and the explanation page.
- `examples/plot_0N_*.py` (offline, stdlib + matplotlib for one plot) feed the gallery and tutorial, simple → complex.
- `package.toml` (schema package/1) has no `ours` entries in `built_on`: this is the stdlib-only bottom layer
  (PEP 0001). `tools/package_graph.py` writes Built on, Used by and Decisions into the README.
- `.github/workflows/docs.yml` builds the docs with `--strict` on Python 3.13 and deploys GitHub Pages; the
  existing `test.yml` (3.11–3.13 matrix) and `publish.yml` (PyPI on a `v*` tag) stay as they were.

No Python module moved or was renamed; the public API is unchanged.

## Consequences

- The distribution name stays `dataclass-values` (PyPI trusted publishing is set up for it); package.toml uses the
  family name `dataclass_values` so the graph links up.
- `tests/test_readme.py` runs the README quick start, so the first thing anyone copies cannot rot.
- The docs dependency group needs Python ≤ 3.13 (mkdocs-gallery 0.10.4 uses `ast.Str`); `.python-version` is 3.13.
