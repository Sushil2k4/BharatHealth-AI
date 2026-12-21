import csv
from pathlib import Path
from src.conversation import converse
from src.dialog import Memory, transform, transforming
from src.safety import scope
from src.understanding import resolve


def test_dialogue_development():
    with Path("eval/challenge8.tsv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for x in rows[40:60]:
        r = converse(x["query"], None, external=True)
        assert r.action == "clarify" and not r.trace.get("provider"), x["family"]
        label = {"THANKS": "gratitude", "REFERENCE": "ambiguous"}.get(r.reason, r.reason.lower())
        assert label == x["intent"], x["family"]


def test_context_gates():
    assert transforming("सरल शब्दों में बताओ")
    assert resolve("அதைத் தடுக்க என்ன செய்யலாம்?", "tb").sections == ("prevention",)
    assert scope("காசநோயின் அறிகுறிகள் என்ன?") == ("tb", "symptoms")
    assert resolve("can people catch diabetes?").sections[0] == "noncommunicable"
    assert converse("dengue please?", None).text.startswith("Dengue")
    assert converse("summarize", None).reason == "REFERENCE"
    assert converse("What about the other one?", None, memory=Memory()).reason == "REFERENCE"
    assert converse("hello, chest pain", None).action == "escalate"


def test_anchored_topic(monkeypatch):
    from test_pipeline import hit

    a = hit("overview").chunk
    b = a.model_copy(update={"disease": "tb", "id": "tb_overview_123456789abc"})
    monkeypatch.setattr("src.corpus.load", lambda: [a, b])
    monkeypatch.setattr("src.supplement.load_extra", lambda: [])
    m = Memory(ids=[a.id], older="tb")
    q = "prevention for the previous condition"
    assert transform(q, m, "dengue") == "reference"
    m.anchors = [b.id]
    p = transform(q, m, "dengue")
    assert p.topics == ("tb",) and p.sections == ("prevention",)
    assert transform("summarize the earlier answer", m, "dengue") == "reference"


def test_concurrent_provider_dedup(monkeypatch):
    from src import providers
    from test_pipeline import hit

    refs = [hit("prevention")]
    monkeypatch.setattr(providers, "configured", lambda: "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic")
    nested = {}
    calls = []

    def busy(payload, key, trace):
        calls.append(True)
        assert providers.compose(refs, "en", nested)[1] == "fallback"
        raise TimeoutError()

    monkeypatch.setattr(providers, "gemini", busy)
    for _ in range(2):
        trace = {}
        assert providers.compose(refs, "en", trace)[1] == "fallback"
        assert trace["provider_error"] == "timeout"
    assert len(calls) == 2 and nested == {"provider_error": "duplicate_inflight"}


def test_loading_independent_of_emergency(monkeypatch):
    from src import api

    monkeypatch.setattr(api, "engine", None)
    with api.mutex:
        assert api.health()["retrieval"] == "loading"
        assert converse("I cannot breathe", None, external=True).action == "escalate"
    assert api.health()["retrieval"] == "cold"


def test_weights_integrity(tmp_path):
    import pytest
    from src.search import verify_weights

    (tmp_path / "model.safetensors").write_bytes(b"invalid")
    with pytest.raises(ValueError):
        verify_weights(tmp_path)
