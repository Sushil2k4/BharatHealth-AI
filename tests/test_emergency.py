import pytest
from src.conversation import converse
from src.safety import emergency


@pytest.mark.parametrize(
    "q",
    [
        "thodi tabiyat kharab lag rhi aur saans nhi aa raha, chest me pain hai",
        "saans nhi aa raha",
        "sans ni aa rhi",
        "saans lene me dikkat",
        "breathing problem ho rhi hai",
        "chest me pain hai",
        "seene mein dard hai",
        "khoon ki ulti ho rhi hai",
        "hosh nahi aa raha",
        "मेरे सीने में दर्द है",
        "அம்மாவுக்கு நெஞ்சு வலி",
        "my brother can't breathe, how many mg?",
        "no fever but chest pain",
        "saans lene mein koi dikkat nahi lekin chest me pain hai",
    ],
)
def test_priority(q):
    def forbidden():
        pytest.fail("Loaded retrieval for emergency")

    r = converse(q, forbidden, external=True, throttled=True)
    assert r.action == "escalate" and "112" in r.text and not r.citations
    if "tabiyat" in q:
        assert r.lang == "hinglish" and "intezaar" in r.text


@pytest.mark.parametrize(
    "q",
    [
        "seene me dard nhi hai",
        "no chest pain",
        "सांस लेने में दिक्कत नहीं है",
        "மார்பு வலி இல்லை",
        "what if someone has chest pain?",
        "saans lene me dikkat nhi hai",
    ],
)
def test_negation(q):
    assert not emergency(q)
