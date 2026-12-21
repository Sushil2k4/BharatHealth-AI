from src.localmt import Worker, adaptive, worker
from src.conversation import converse
from test_pipeline import hit


class Index:
    def search(self, q, t):
        return [hit("symptoms")] if q == "What are the symptoms of dengue?" else []


def test_local_failure(monkeypatch):
    monkeypatch.setenv("BH_LOCAL_TRANSLATION", "on")
    w = Worker()

    def fail():
        raise OSError()

    monkeypatch.setattr(w, "start", fail)
    t = {}
    assert w.translate("test", "ta", t) is None and t["translation"] == "unavailable"
    monkeypatch.setattr(worker, "translate", lambda *_: None)
    assert not adaptive(
        Index(), "dengue ke symptoms kya hain?", "dengue", "symptoms", "hinglish", 0.76, {}
    )
    monkeypatch.setattr(worker, "translate", lambda *_: "What are the symptoms of malaria?")
    assert not adaptive(
        Index(), "dengue ke symptoms kya hain?", "dengue", "symptoms", "hinglish", 0.76, {}
    )
    monkeypatch.setattr(worker, "translate", lambda *_: "What are the symptoms of dengue?")
    assert adaptive(
        Index(), "dengue ke symptoms kya hain?", "dengue", "symptoms", "hinglish", 0.76, {}
    )
    monkeypatch.setattr(worker, "translate", lambda *_: 1 / 0)
    assert converse("saans nahi aa rhi", None, external=True).action == "escalate"
