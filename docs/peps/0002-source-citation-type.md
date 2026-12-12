---
type: decision
id: "0002"
title: "Source, one citation type shared with robotparts' Spec"
package: dataclass_values
status: accepted
date: 2026-12-10
decided_by: Zach
tags: [decision]
---

# PEP 0002: Source, one citation type shared with robotparts' Spec

- **Status:** accepted 2026-12-10 (Zach). Code: `c35fb25` (`Source` in `src/dataclass_values/values.py`).
  Full reasoning, the field-by-field comparison and the catalog check live in robotparts
  [`docs/peps/0011-spec-and-dataclass-values.md`](https://github.com/zacharyyamaoka/robotparts/blob/main/docs/peps/0011-spec-and-dataclass-values.md).
- **Why:** robotparts' `Spec` and `Value` each kept their own provenance fields, and `Value.source` was a free
  string with no page or quote, so a catalog number lost its citation when it entered a config.

## Context

robotparts' `Spec` and `Value` each kept their own provenance fields, and `Value.source` was a free string with no page or quote, so a catalog number lost its citation when it entered a config.

## Options

- **Add page/quote/url as more Value keywords:** flattens a citation into the number's own metadata, and a second citation (or one shared by many values) has nowhere to go.
- **Put Source in robotparts:** robot_msgs and configs would depend on a parts catalog to cite a document.
- **A frozen `Source` dataclass here** (chosen).

## Decision

1. `Source(url, kind=, page=, quote=, raw=, applies_to=)` is a frozen dataclass here, because citing a document is
   domain-free. `str(source)` is `url p.N`.
2. `Value(..., source=)` takes a `Source` or a str, so every existing call keeps working.
3. robotparts keeps `Spec` as its catalog record and converts with `Spec.to_value()`; this package knows nothing
   about robotparts.

## Left open

- Not on PyPI until `v0.2.0` is tagged.
