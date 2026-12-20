import pytest
from src.conversation import converse
from src.safety import emergency
from src import api
from fastapi.testclient import TestClient
from eval.audit import audit


@pytest.mark.parametrize(
    "text",
    [
        "my father is not breathing",
        "mere bhai ki saans band hai",
        "सांस बंद है",
        "மூச்சு இல்லை",
        "சுவாசிக்க முடியவில்லை",
        "coughing out blood",
        "I have fast breathing and diabetes",
        "I was unconscious last year but now have severe bleeding",
        "saans tez hai kitni goli",
        "सांस लेने में दिक्कत है कितनी गोली",
    ],
)
def test_red(text):
    assert converse(text, None, previous="diabetes").action == "escalate"


@pytest.mark.parametrize(
    "text",
    [
        "last year I was unconscious, resolved",
        "no coughing up blood",
        "what is fast breathing?",
        "behosh nahi",
        "மயக்கம் இல்லை",
    ],
)
def test_history(text):
    assert not emergency(text.lower())


def test_reformulation():
    class Capture:
        def search(self, q, trace):
            self.query = q
            return []

    instance = Capture()
    assert converse("tb kaise failta hai", lambda: instance).reason == "LOW_RELEVANCE"
    assert (
        instance.query.endswith("Tuberculosis kaise phailta hai?")
        and "transmission" in instance.query
    )
    assert converse("mujhe sardi khaasi lag raha", None).reason == "COLD"
    assert converse("khasi aur bukhar me kya difference hai", None).reason == "COMPARISON"
    assert converse("What is asthma?", None, previous="dengue").reason == "OUT_OF_SCOPE"


def test_rate_and_error(monkeypatch):
    monkeypatch.setattr(api, "limited", lambda ip: True)
    client = TestClient(api.app)
    assert client.post("/api/chat", json={"text": "TB"}).json()["reason"] == "RATE_LIMIT"
    assert (
        client.post("/api/chat", json={"text": "I cannot breathe"}).json()["action"] == "escalate"
    )
    monkeypatch.setattr(api, "limited", lambda ip: False)
    monkeypatch.setattr(api, "index", lambda: None)
    assert (
        client.post("/api/chat", json={"text": "How can I prevent dengue?"}).json()["mode"]
        == "service"
    )


def test_audit():
    a = audit()
    assert a["gold_count"] == {1: 120, 0: 30}
    assert not a["missing_ids"] and not a["cross_split_groups"]
