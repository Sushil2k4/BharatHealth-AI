import pytest
from src.conversation import converse
from test_pipeline import hit
from src.search import Hit


class ExampleIndex:
    def __init__(self):
        self.queries = []
        self.chunks = {
            "symptoms": hit("symptoms").chunk.model_copy(
                update={"text": "Synthetic timing fixture, symptoms last for 2–7 days."}
            ),
            "when_to_seek_help": hit("when_to_seek_help").chunk,
        }

    def search(self, q, trace):
        self.queries.append(q)
        return [
            Hit(self.chunks["symptoms"], 1, 0.1),
            Hit(self.chunks["when_to_seek_help"], 2, 0.15),
        ]

    def warning(self, disease):
        return Hit(self.chunks["when_to_seek_help"], 0)


@pytest.mark.parametrize(
    "q",
    [
        "Aur ye kitne din tak rehta hai?",
        "यह कितने दिन रहता है?",
        "எத்தனை நாட்கள் நீடிக்கும்?",
        "How long does it last?",
    ],
)
def test_contextual_duration(q):
    ix = ExampleIndex()
    a = converse("Dengue ke symptoms kya hote hain?", lambda: ix)
    b = converse(q, lambda: ix, previous="dengue")
    c = converse("Isme kab doctor ke paas jaana chahiye?", lambda: ix, previous="dengue")
    assert a.action == b.action == c.action == "answer" and len(set(ix.queries)) == 3
    assert b.trace["context_used"] and "2–7" in b.text and "2–7" in b.citations[0].chunk.text
    assert c.citations[0].chunk.section == "when_to_seek_help"
    assert converse(q, None, previous="tb").action != "answer"
    assert converse(q, None).action == "clarify"
    assert q not in str(b.trace)


def test_limits():
    assert converse("Symptoms of viral fever?", None).reason == "UNSPECIFIED_FEVER"
    assert converse("What about asthma?", None, previous="tb").action == "abstain"
    assert converse("Malaria and dengue?", None).action == "clarify"
    assert (
        converse("Isme saans nhi aa rahi", None, previous="dengue").trace["stages"]["emergency"]
        == "triggered"
    )
    assert "retrieval" not in converse("dose?", None).trace["stages"]


def test_frozen_direct_retrieval_is_unexpanded():
    from src.pipeline import ask

    ix = ExampleIndex()
    q = "Dengue ke symptoms kya hain?"
    ask(q, lambda: ix, expand=False)
    ask(q, lambda: ix)
    assert ix.queries == [q, "dengue symptoms. " + q]
