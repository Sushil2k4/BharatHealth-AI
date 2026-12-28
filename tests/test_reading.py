from types import SimpleNamespace
from src.dialog import Memory, transform
from src.conversation import converse


def test_order_survives_focus(monkeypatch):
    items = [
        SimpleNamespace(
            id=f"{d}_overview_123456789abc",
            disease=d,
            section="overview",
            source_id="test",
            source_title=d,
            organization="test",
        )
        for d in ("malaria", "dengue")
    ]
    monkeypatch.setattr("src.corpus.load", lambda: items)
    monkeypatch.setattr("src.supplement.load_extra", lambda: [])
    ids = [c.id for c in items]
    m = Memory(ids=ids[:1], comparison=ids)
    assert transform("which of these involves parasites", m, "malaria").topics == ("malaria",)
    assert transform("which one is viral", m, "malaria").topics == ("dengue",)
    p = transform("their prevention in a table", m, "malaria")
    assert (
        p.topics == ("malaria", "dengue") and p.sections == ("prevention",) and p.depth == "table"
    )
    assert transform("how does the second disease spread", m, "malaria").topics == ("dengue",)
    r = converse("what sources did you use for the second disease?", None, memory=m)
    assert [h.chunk.id for h in r.citations] == ids[1:]
    assert not converse("what sources do you generally use?", None, memory=m).citations
    m.ids = ["missing_123456789abc"]
    assert not converse("sources for this?", None, memory=m).citations
    assert transform("their prevention", m, None) == "reference"
