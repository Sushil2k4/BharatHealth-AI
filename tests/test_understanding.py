from src.understanding import resolve
import pytest


@pytest.mark.parametrize(
    "text,intent",
    [
        ("dengue vs malaria", "compare"),
        ("टीबी और डेंगू में अंतर", "compare"),
        ("மலேரியா டெங்கு வேறுபாடு", "compare"),
        ("sugar ki bimari kya hoti hai", "definition"),
        ("bhai dengue kaise hota hai", "mechanism"),
        ("dengue machhar din mein kaat ta hai ya raat mein", "timing"),
        ("kya dengue ek insaan se dusre insaan ko failta hai", "contact"),
        ("TB ke baare mein detail mein batao", "detail"),
        ("common cold kya hota hai", "cold_info"),
        ("mujhe dengue ya malaria mein kya fark hai", "personal"),
    ],
)
def test_plans(text, intent):
    assert resolve(text).intent == intent


def test_switch():
    assert resolve("aur isse kaise bach sakte hain", "diabetes").context
    assert resolve("malaria symptoms and prevention", "tb").topics == ("malaria",)
    assert resolve("what about asthma?", "tb") is None
