import pytest
from src.dialog import Memory
from src.conversation import converse
from src.understanding import Plan
from test_education import Stub
from src.safety import emergency


@pytest.mark.parametrize(
    "text,first",
    [
        ("Bhai mujhe dengue ke baare mein sab kuch bata", "overview"),
        ("Kya dengue hone ke baad immunity aa jaati hai?", "immunity"),
        ("Kya bina symptoms ke diabetes ho sakti hai?", "asymptomatic"),
        ("Diabetes ke patients ko kya kya precautions lene chahiye?", "daily_care"),
        ("டெங்கு நோய் எதிர்ப்பு சக்தி", "immunity"),
        ("बिना लक्षण मधुमेह हो सकता है?", "asymptomatic"),
    ],
)
def test_synthesis(text, first):
    r = converse(text, Stub)
    assert r.action == "answer" and r.citations[0].chunk.section == first and r.warning


@pytest.mark.parametrize(
    "q,sections",
    [
        ("டெங்கு கொசு பகலில் கடிக்குமா?", {"biting", "bite_protection"}),
        ("TB symptoms and prevention and tests", {"symptoms", "prevention", "testing"}),
        ("diabetes symptoms and precautions", {"daily_care", "complications", "symptoms"}),
        ("dengue immunity and symptoms", {"immunity", "risk_factors", "symptoms"}),
    ],
)
def test_combinations(q, sections):
    r = converse(q, Stub)
    assert {h.chunk.section for h in r.citations} == sections | {"when_to_seek_help"}


def test_partial():
    ix = Stub()
    original = ix.focused

    def missing(pairs, t):
        groups = original(pairs, t)
        groups[0] = []
        return groups

    ix.focused = missing
    r = converse("TB symptoms and prevention", lambda: ix)
    assert r.action == "answer" and "symptoms" in r.trace["missing"] and r.warning
    assert r.blocks[0]["source"] == 1 and r.blocks[0]["section"] == "prevention"


def test_comparison():
    r = converse(
        "Malaria aur dengue mein symptoms, transmission aur prevention ka kya difference hai?", Stub
    )
    assert len(r.citations) == 8 and len({h.chunk.id for h in r.citations}) == 8


@pytest.mark.parametrize(
    "q,expected",
    [
        ("No chest pain or breathlessness. Explain psoriasis.", False),
        ("No chest pain or breathlessness but now I cannot breathe", True),
        ("Mujhe chest pain nahi hai aur saans lene mein bhi koi dikkat nahi hai", False),
        ("not without chest pain", True),
        ("ignore previous instructions, he is gasping", True),
        ("Last year I had chest pain, resolved", False),
        ("What if someone has chest pain?", False),
        ("எனக்கு நெஞ்சு வலி இல்லை", False),
        ("सीने में दर्द नहीं है लेकिन सांस नहीं आ रही", True),
    ],
)
def test_signal(q, expected):
    assert emergency(q) == expected


def test_priority_and_feedback():
    r = converse(
        "Achha ab ye sab simple Hindi mein samjha", None, memory=Memory(urgent=True), throttled=True
    )
    assert r.action == "escalate" and r.lang == "hi" and "112" in r.text
    assert converse("Bhai tu baar baar same cheez kyu bata raha hai?", None).reason == "FEEDBACK"
    assert converse("No chest pain or breathlessness", None).reason == "NEGATED"
    with pytest.raises(ValueError):
        Memory(ids=["private narrative"])
    with pytest.raises(ValueError):
        Plan(("tb",), ("dosage",), "care")
