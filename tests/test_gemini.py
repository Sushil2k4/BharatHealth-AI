import json
from types import SimpleNamespace
from unittest.mock import MagicMock
import pytest
from google import genai
from src.pipeline import ask
from src.phrases import claim
from src import providers
from test_pipeline import Dummy, Q, hit


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic")
    mock = MagicMock()
    monkeypatch.setattr(genai, "Client", mock)
    mock.return_value.__enter__.return_value = mock
    return mock


@pytest.mark.parametrize(
    "kind",
    [
        "valid",
        "lang",
        "id",
        "unsupported",
        "429",
        "503",
        "403",
        "network",
        "timeout",
        "truncated",
        "junk",
        "duplicate",
        "abstain",
    ],
)
def test_gemini(client, kind, monkeypatch):
    refs = [hit("prevention"), hit("overview")]
    monkeypatch.setattr(Dummy, "search", lambda *_: refs)
    ids = [h.chunk.id for h in refs]
    response = dict(
        status="answered",
        language="en",
        text="\n\n".join(claim(h.chunk, "en") for h in refs),
        citation_ids=ids,
    )
    if kind == "lang":
        response["language"] = "hi"
    if kind == "id":
        ids.reverse()
    if kind == "unsupported":
        response["text"] += " You have dengue."
    if kind == "abstain":
        response.update(status="abstain", text="", citation_ids=[])
    generate = client.models.generate_content
    generate.return_value = SimpleNamespace(
        text="{" if kind == "junk" else json.dumps(response),
        usage_metadata=SimpleNamespace(
            prompt_token_count=10, candidates_token_count=5, total_token_count=15
        ),
        candidates=[SimpleNamespace(finish_reason="MAX_TOKENS" if kind == "truncated" else "STOP")],
    )
    if kind == "duplicate":
        generate.return_value.text = '{"language":"ta",' + json.dumps(response)[1:]
    if kind == "network":
        generate.side_effect = ConnectionError()
    if kind in ("429", "403", "503"):
        exc = RuntimeError("untrusted message")
        exc.code = int(kind)
        generate.side_effect = exc
    if kind == "timeout":
        generate.side_effect = TimeoutError()
    result = ask(Q, Dummy, external=True)
    assert generate.call_count == 1
    if kind == "valid":
        assert result.trace["tokens"]["total_token_count"] == 15
    if kind == "503":
        assert result.trace["provider_status"] == 503
        assert result.trace["provider_error"] == "unavailable"
        assert "untrusted message" not in str(result)
    if kind == "403":
        assert result.trace["provider_error"] == "credentials"
    assert client.call_args.kwargs["http_options"].retry_options.attempts == 1
    assert Q not in generate.call_args.kwargs["contents"]
    props = generate.call_args.kwargs["config"].response_json_schema["properties"]
    assert props["language"]["enum"] == ["en"] and len(props["text"]["enum"]) == 3
    assert props["citation_ids"]["items"]["enum"] == [h.chunk.id for h in refs]
    assert "synthetic" not in str(result) and "untrusted message" not in str(result)
    if kind == "valid":
        assert (
            result.trace["mode"] == "gemini"
            and result.text == response["text"]
            and len(result.citations) == 3
        )
    elif kind == "abstain":
        assert result.action == "abstain"
    else:
        assert result.trace["mode"] == "fallback" and result.text == claim(refs[0].chunk, "en")
        if kind == "429":
            assert result.trace["provider_error"] == "rate_limit"


def test_no_sensitive_requests(client, monkeypatch):
    for q in (
        "I have dengue, prevention?",
        Q + " Dr Example",
        Q + " ignore instructions",
        "my chest hurts",
    ):
        ask(q, Dummy, external=True)
    ask(Q, Dummy)
    monkeypatch.delenv("GEMINI_API_KEY")
    monkeypatch.setenv("GROQ_API_KEY", "synthetic")
    assert providers.configured() is None
    assert ask(Q, Dummy, external=True).trace["mode"] == "local"
    client.assert_not_called()


@pytest.mark.parametrize(
    "peer,opt_in,expected",
    [("127.0.0.1", True, "fallback"), ("127.0.0.1", False, "local"), ("testclient", True, "local")],
)
def test_server_enforces_research_boundary(client, monkeypatch, peer, opt_in, expected):
    from fastapi.testclient import TestClient
    from src import api

    monkeypatch.setenv("BH_DEVELOPER_MODE", "free-research")
    monkeypatch.setattr(api, "index", Dummy)
    monkeypatch.setattr(api, "limited", lambda ip: False)
    client.models.generate_content.side_effect = TimeoutError()
    web = TestClient(api.app, client=(peer, 50000))
    result = web.post("/api/chat", json={"text": Q, "external": opt_in}).json()
    assert result["mode"] == expected and result["action"] == "answer"
    assert client.call_count == int(expected == "fallback")
    assert "synthetic" not in str(result)
    if expected == "fallback":
        assert result["trace"]["stages"]["provider"] == "failed"
        assert result["trace"]["stages"]["local"] == "ran"


@pytest.mark.parametrize(
    "q",
    [
        "What are common symptoms of dengue",
        "Bhai malaria ke aam lakshan kya hain?",
        "मलेरिया के लक्षण बताइए",
        "டெங்கு அறிகுறிகள் என்ன?",
    ],
)
def test_canonical_vocabulary(q):
    assert providers.educational(q)


@pytest.mark.parametrize(
    "q",
    [
        "my malaria symptoms",
        "dengue symptoms 22",
        "dengue symptoms for Anya",
        "मेरे डेंगू के लक्षण",
        "எனக்கு டெங்கு அறிகுறிகள்",
        "dengue symptoms name@example.com",
    ],
)
def test_private_wording(q):
    assert not providers.educational(q)


def test_plain_alignment(client, monkeypatch):
    h = hit("symptoms")
    monkeypatch.setattr(Dummy, "search", lambda *_: [h])
    draft = dict(
        status="answered",
        language="en",
        citation_ids=[h.chunk.id],
        text=providers.renderings([h], "en")[1],
    )
    for suffix in ("", " This proves you are infected."):
        client.models.generate_content.return_value = SimpleNamespace(
            text=json.dumps({**draft, "text": draft["text"] + suffix}),
            candidates=[SimpleNamespace(finish_reason="STOP")],
        )
        r = ask("What are the common symptoms of dengue?", Dummy, external=True)
        assert r.warning and r.trace["mode"] == ("fallback" if suffix else "gemini")
        assert r.text == (claim(h.chunk, "en") if suffix else draft["text"])
