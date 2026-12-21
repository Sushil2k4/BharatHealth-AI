from src.understanding import resolve
from src.dialog import social, Memory, transform
from src.conversation import converse
from test_education import Stub


def test_subject_and_direction():
    assert resolve("Machchhar khud infected kaise hua?", "dengue").sections == ("vector_infection",)
    assert not resolve("Machchhar khud infected kaise hua?", "tb")
    assert resolve("Dengue and malaria symptoms and prevention").sections == (
        "symptoms",
        "prevention",
    )
    assert social("achha samajh gaya, thanks bhai.") == "thanks"


def test_progression_polarity():
    r = converse("Can latent TB turn into active TB?", Stub)
    assert r.text.startswith("Yes.") and r.warning
    assert converse("Can latent TB spread?", Stub).text.startswith("Generally no.")
    assert resolve("Symptoms nahi hain toh bhi diabetes?").intent == "asymptomatic"


def test_order_and_summary(monkeypatch):
    from types import SimpleNamespace

    chunks = [
        SimpleNamespace(id=str(i), disease=d, section=s, source_id="test")
        for i, (d, s) in enumerate(
            [
                ("malaria", "overview"),
                ("dengue", "overview"),
                ("dengue", "symptoms"),
                ("malaria", "symptoms"),
            ]
        )
    ]
    monkeypatch.setattr("src.corpus.load", lambda: chunks)
    monkeypatch.setattr("src.supplement.load_extra", lambda: [])
    m = Memory.model_construct(ids=[c.id for c in chunks])
    assert transform("doosri wali ka bachav", m, None).topics == ("dengue",)
    assert transform("pehli wali bimari", m, None).topics == ("malaria",)
    assert transform("summarize", m, None).sections == ("overview",)
