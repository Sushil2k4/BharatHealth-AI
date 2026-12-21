from src.conversation import converse
from test_education import Stub


def test_scope():
    r = converse("Common cold aur cancer ke baare mein batao.", None, previous="tb")
    assert r.action == "abstain" and "common cold" in r.text and "cancer" in r.text
    assert "bukhar" not in r.text and "takleef" not in r.text
    assert converse("Type 1 diabetes and cancer", None).action == "abstain"


def test_mixed():
    r = converse("Explain dengue symptoms and asthma and cancer", Stub, external=True)
    assert r.action == "answer" and r.warning
    assert "asthma" in r.trace["introduction"] and "cancer" in r.text
    assert r.blocks[0]["section"] == "symptoms" and "provider" not in r.trace
