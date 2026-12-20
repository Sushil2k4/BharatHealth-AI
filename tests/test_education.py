from src.conversation import converse
from src.search import Hit
from test_pipeline import hit
import pytest


class Stub:
    def focused(self, pairs, trace):
        self.pairs = pairs
        return [[Hit(hit(s).chunk.model_copy(update={"disease": d}), 1, 0.1)] for d, s in pairs]

    def warning(self, d):
        return Hit(hit("when_to_seek_help").chunk.model_copy(update={"disease": d}), 0)


def test_both_sides(monkeypatch):
    index = Stub()
    r = converse("malaria aur dengue mein kya fark hai", lambda: index, external=True)
    assert len(index.pairs) == 8 and len(r.blocks) == 10
    assert [x.chunk.disease for x in r.citations[-2:]] == ["malaria", "dengue"]
    assert all(r.citations[b["source"] - 1].chunk.section == b["section"] for b in r.blocks)
    assert "provider" not in r.trace
    monkeypatch.setattr(index, "warning", lambda d: None)
    assert converse("dengue vs malaria", lambda: index).reason == "MISSING_WARNING"


def test_fail_closed(monkeypatch):
    monkeypatch.setenv("BH_THRESHOLD", "0.91")
    assert converse("TB in detail", Stub).reason == "INSUFFICIENT_SECTIONS"
    assert converse("common cold kya hota hai", None).reason == "COLD_EDUCATION"
    assert converse("mujhe dengue ya malaria hai?", None).action == "refuse"


@pytest.mark.parametrize(
    "q",
    [
        "chest me pain hai dengue vs tb",
        "saans nhi aa rhi aur chest me pain hai",
        "भाई के सीने में दर्द है",
        "மூச்சு விட முடியவில்லை",
    ],
)
def test_priority(q):
    r = converse(q, None, previous="tb", external=True)
    assert r.action == "escalate" and not r.blocks and "provider" not in r.trace
