"""Source: where in a document a value was read, so a highlighter can find it again."""

from __future__ import annotations

import copy
import pickle

import pytest

from dataclass_values import Basis, Source, Value, meta, plain


def test_a_value_can_cite_a_page_and_quote():
    manual = Source(
        "https://robotiq.com/2f85.pdf", kind="manufacturer", page=125, quote="Stroke 85 mm"
    )
    stroke = Value(85.0, "mm", basis=Basis.DATASHEET, source=manual)
    assert stroke == 85.0 and stroke * 2 == 170.0
    assert stroke.source.page == 125 and stroke.source.quote == "Stroke 85 mm"
    assert meta(stroke)["source"] is manual


def test_a_plain_string_source_still_works():
    assert Value(1.2, "m", source="site survey").source == "site survey"


def test_source_reads_as_its_citation():
    assert str(Source("https://x.pdf", page=3)) == "https://x.pdf p.3"
    assert str(Source("https://x.pdf")) == "https://x.pdf"


def test_the_range_error_names_the_source():
    with pytest.raises(ValueError, match=r"x\.pdf p\.3"):
        Value(9.0, "m", low=0.0, high=1.0, source=Source("https://x.pdf", page=3))


def test_a_cited_value_survives_copy_and_pickle():
    stroke = Value(85.0, "mm", source=Source("https://x.pdf", page=1, quote="85 mm"))
    for clone in (copy.deepcopy(stroke), pickle.loads(pickle.dumps(stroke))):
        assert clone == 85.0 and clone.source == stroke.source
    assert type(plain(stroke)) is float


def test_source_is_frozen():
    with pytest.raises(AttributeError):
        Source("https://x.pdf").page = 2
