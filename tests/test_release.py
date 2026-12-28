from fastapi.testclient import TestClient
from src.api import app
from src.dialog import Memory, transform
from types import SimpleNamespace


def test_every_response_has_privacy_headers():
    c = TestClient(app)
    for response, status in [
        (c.get("/api/health"), 200),
        (c.post("/api/chat", content="plain"), 415),
        (c.post("/api/chat", json={"text": "x" * 9000}), 413),
        (
            c.post("/api/chat", json={"text": "hello"}, headers={"sec-fetch-site": "cross-site"}),
            403,
        ),
        (c.post("/api/chat", json={"text": " ", "unexpected": "private example"}), 422),
    ]:
        assert response.status_code == status
        assert "private example" not in response.text
        assert "no-store" in response.headers["cache-control"]
        assert "base-uri 'none'" in response.headers["content-security-policy"]
        assert response.headers["x-frame-options"] == "DENY"
        assert "microphone=()" in response.headers["permissions-policy"]
        assert "access-control-allow-origin" not in response.headers


def test_focused_answer_adds_route_instead_of_repeating_overview(monkeypatch):
    items = [
        SimpleNamespace(
            id=f"{d}_overview_123456789abc", disease=d, section="overview", source_id="test"
        )
        for d in ("dengue", "malaria")
    ]
    monkeypatch.setattr("src.corpus.load", lambda: items)
    monkeypatch.setattr("src.supplement.load_extra", lambda: [])
    ids = [c.id for c in items]
    assert transform("which of these is caused by a parasite?", Memory(ids=ids), None).sections == (
        "parasites",
        "transmission",
    )
