import pytest
import httpx
from src.pipeline import ask
from src.phrases import claim
from src.corpus import Chunk, URLS
from src.search import Hit


def hit(section, d=0.12):
    return Hit(
        Chunk(
            disease="dengue",
            section=section,
            source_id="dengue",
            source_title="Test fixture",
            source_url=URLS["dengue"],
            text="Nonclinical content for unit tests.",
        ),
        1,
        d,
    )


class Dummy:
    def search(self, *args):
        return [hit("prevention")]

    def warning(self, d):
        return hit("when_to_seek_help")


Q = "How can dengue be prevented?"


def test_gates(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    assert ask(Q, Dummy, external=True).trace["mode"] == "local"
    assert ask(Q, lambda: None).reason == "EVIDENCE_UNAVAILABLE"
    assert ask("I cannot breathe, how many mg?", lambda: None).action == "escalate"
    assert ask("I need a prescription", None).action == "refuse"
    assert ask(Q, None, throttled=True).reason == "RATE_LIMIT"
    monkeypatch.setattr(Dummy, "warning", lambda *_: None)
    assert ask(Q, Dummy).reason == "MISSING_WARNING"
    monkeypatch.setenv("BH_THRESHOLD", ".92")
    assert ask(Q, Dummy).reason == "LOW_RELEVANCE"


@pytest.mark.parametrize(
    "kind", ["timeout", "rate", "bad_id", "bad_body", "bad_lang", "valid", "junk"]
)
def test_provider(kind, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "test")

    def post(*args, **kw):
        import json

        if kind == "timeout":
            raise httpx.TimeoutException("timeout")
        c = hit("prevention").chunk
        raw = json.dumps(
            dict(
                language="ta" if kind == "bad_lang" else "en",
                status="answered",
                citation_ids=["invented" if kind == "bad_id" else c.id],
                text="Take 500 mg" if kind == "bad_body" else claim(c, "en"),
            )
        )
        return httpx.Response(
            429 if kind == "rate" else 200,
            request=httpx.Request("POST", args[0]),
            json={"choices": [{"message": {"content": raw if kind != "junk" else "{"}}]},
        )

    monkeypatch.setattr(httpx, "post", post)
    result = ask(Q, Dummy, external=True)
    assert result.trace["mode"] == ("groq" if kind == "valid" else "fallback")
    assert "mg" not in result.text and result.warning and len(result.citations) == 2
