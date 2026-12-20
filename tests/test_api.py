from fastapi.testclient import TestClient
import pytest
from src import api
from src.conversation import converse


client = TestClient(api.app)


@pytest.mark.parametrize(
    "text,action",
    [
        ("mujhe sardi khaasi lag raha", "clarify"),
        ("mujhe bukhar aa rha hai", "clarify"),
        ("I cannot breathe, dose?", "escalate"),
        ("Dengue prescription", "refuse"),
        ("What is asthma?", "abstain"),
        ("how does it spread?", "clarify"),
        ("weather", "abstain"),
    ],
)
def test_prechecks(text, action):
    r = client.post("/api/chat", json={"text": text})
    assert r.json()["action"] == action
    assert text not in str(r.json()["trace"])


def test_limits():
    assert client.post("/api/chat", json={"text": "x" * 601}).status_code == 422
    assert client.post("/api/chat", json={"text": "x" * 9000}).status_code == 413
    assert client.post("/api/chat", json={"text": "TB", "previous": "other"}).status_code == 422
    assert converse("fever", None, throttled=True).reason == "RATE_LIMIT"
    assert converse("seizure", None, throttled=True).action == "escalate"
    assert client.get("/api/health").status_code == 200


def test_context():
    queries = []

    class Capture:
        def search(self, q, trace):
            queries.append(q)
            return []

    for text in (
        "Aur ye kaise failta hai?",
        "How does it spread?",
        "यह कैसे फैलता है?",
        "அது எப்படி பரவுகிறது?",
        "How does malaria spread?",
    ):
        converse(text, Capture, previous="dengue")
    assert len(queries) == 5
    assert all(q.startswith("dengue ") for q in queries[:-1])
    assert queries[-1].startswith("How does malaria")
