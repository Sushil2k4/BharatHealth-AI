"""Ephemeral metadata only. Never accept past prose or claims as evidence."""

import re
from typing import Literal, Annotated
from pydantic import BaseModel, Field
from src.safety import DISEASES, LANGS, safety_text
from src.understanding import Plan, DETAIL, COMPARE, EXCLUDE

Topic = Literal["tb", "dengue", "malaria", "fever", "diabetes"]


class Memory(BaseModel, extra="forbid"):
    ids: list[Annotated[str, Field(pattern=r"^[a-z_]{3,58}_[0-9a-f]{12}$")]] = Field(
        default_factory=list, max_length=10
    )
    comparison: list[Annotated[str, Field(pattern=r"^[a-z_]{3,58}_[0-9a-f]{12}$")]] = Field(
        default_factory=list, max_length=10
    )
    anchors: list[Annotated[str, Field(pattern=r"^[a-z_]{3,58}_[0-9a-f]{12}$")]] = Field(
        default_factory=list, max_length=5
    )
    older: Topic | None = None
    urgent: bool = Field(False, strict=True)
    language: Literal["en", "ta", "hi", "hinglish"] | None = None
    duration: bool = Field(False, strict=True)
    depth: Literal["standard", "short", "detailed", "table", "simple"] = "standard"


def preference(q):
    for lang, p in {
        "hi": r"\bhindi\b|हिंदी|हिन्दी",
        "ta": r"\btamil\b|தமிழில்",
        "en": r"\benglish\b|अंग्रेजी|ஆங்கிலத்தில்",
        "hinglish": r"\bhinglish\b",
    }.items():
        if re.search(p, q):
            return lang


TRANSFORM = r"simple|simplify|main points|samajh aaye|jo tumne|aise bata|आसान|बच्चा|எளி|easy words|short|brief|summari|table|rephrase|explain (?:that|it) again|say it again|didn.t understand|samajh nahi|samjh nahi|सरल|संक्षेप|समझ नहीं|எளி|சுருக்க|அட்டவணை"


def transforming(q):
    return bool(
        preference(q)
        or re.search(TRANSFORM, q)
        or re.fullmatch(r"(?:aur|more|और|மேலும்)[?!. ]*", q)
        or re.search(DETAIL, q)
    )


def social(q):
    if re.fullmatch(
        r"(?:(?:ach+h?a+|accha|samajh gaya|samajh aaya|got it|ok|okay|thanks?|thank you|bhai|yaar|shukriya)[ ,.!]*)+",
        q,
    ):
        return "thanks"
    if re.fullmatch(
        r"(?:thanks?(?: you)?|thank you|shukriya|dhanyavaad|धन्यवाद|(?:மிக்க )?நன்றி)[ !.]*", q
    ):
        return "thanks"
    if re.search(
        "why.*repeat|repeating|same (?:thing|cheez)|baar baar|bar bar|miss(?:ed|ing) (?:the|my) point|(?:didn.t|did not).*answer|jawab.*(?:nahi|nhi)|not what i asked|बार बार|दोहरा|திரும்பத் திரும்ப",
        q,
    ):
        return "feedback"
    if re.search("which languages|what languages|kaun si bhasha|भाषाओं|மொழிகள்", q):
        return "languages"
    if re.search("chest pain|saans|breathless|सीने|நெஞ்ச", safety_text(q)) and re.search(
        r"\bno\b|nahi|नहीं|இல்லை", safety_text(q)
    ):
        return "negated"


def resolve_group(m, chunks):
    if not m.comparison or any(i not in chunks for i in m.comparison):
        return ()
    group = tuple(
        dict.fromkeys(
            chunks[i].disease for i in m.comparison if chunks[i].section != "when_to_seek_help"
        )
    )
    return (
        group
        if len(group) == 2 and {chunks[i].disease for i in m.ids if i in chunks} <= set(group)
        else ()
    )


def transform(q, m, previous):
    if re.search(EXCLUDE, q) or any(re.search(p, q) for p in DISEASES.values()):
        return
    if (
        previous
        and m.older
        and m.older != previous
        and re.search(COMPARE + "|alag", q)
        and re.search("previous|earlier|pehle|पहले|முந்தைய", q)
    ):
        return Plan(
            (m.older, previous),
            ("overview", "transmission", "symptoms", "prevention"),
            "compare",
            True,
            "detailed",
        )
    ordinal = re.search(
        "pehl[ia]|first (?:one|condition|disease)|former|पहली|முதல்|doosr[ia]|dusr[ai]|second (?:one|condition|disease)|latter|दूसरी|இரண்டா|jo pehle",
        q,
    )
    both = (
        re.search(
            r"\b(?:these|their|them|both|they|either|which one|dono[n]?)\b|इनमें|दोनों|இரண்ட|இவற்ற", q
        )
        and not ordinal
    )
    if both and re.search(r"\b(?:my|mine|i have|me|mujhe)\b|मुझे|எனக்கு", q):
        return "reference"
    recap = re.search("sabka|all of|everything so far|सभी|எல்லாம்", q) and re.search(
        "summary|summari|सार|சுருக்க", q
    )
    vector = re.search("mach+h?|mosquito|मच्छर|கொசு", q) and re.search("pehl|earlier|पहले|முந்தைய", q)
    if (
        previous == "dengue"
        and re.search("serious|severe|danger|gambhir", q)
        and not re.search("mujhe|mere|my |i have", q)
    ):
        warning = bool(re.search("pata|sign|situation|kab|recognize", q))
        return Plan(
            ("dengue",),
            ("course",) if warning else ("course", "risk_factors"),
            "warning_detail" if warning else "severity",
            True,
        )
    if recap or vector:
        both = True
    if re.search(r"\b(?:other one|other condition)\b", q):
        return "reference"
    earlier = re.search(
        r"\b(?:previous|earlier|prior) (?:topic|condition|disease|answer)\b|पिछली बीमारी|முந்தைய நோய்",
        q,
    )
    if earlier and not (both or ordinal):
        if not m.older or not previous or m.older == previous:
            return "reference"
        ordinal = earlier
    if not (ordinal or both or previous) and re.search(r"\b(?:which one|other one)\b", q):
        return "reference"
    if not transforming(q) and not ordinal and not both:
        return
    if not m.ids:
        return "reference"
    # Only reproduce known concept IDs. Fresh retrieval and warning checks still apply.
    from src.supplement import load_extra
    from src.corpus import load

    try:
        chunks = {
            c.id: c
            for c in [*load(), *load_extra()]
            if c.source_id != "flu" and c.disease in DISEASES
        }
        anchored = tuple(dict.fromkeys(chunks[i].disease for i in m.anchors))
        facts = [chunks[i] for i in m.ids if chunks[i].section != "when_to_seek_help"]
    except (ValueError, KeyError, OSError):
        return "reference"
    if recap and anchored:
        return Plan(anchored, ("overview",), "recap", True, "short")
    if vector:
        chosen = tuple(d for d in anchored if d in ("dengue", "malaria"))
        if len(chosen) == 2 and re.search("prevent|bach|बचाव|தட", q):
            return Plan(chosen, ("prevention",), "compare", True)
        return "reference"
    if not facts:
        return "reference"
    topics = tuple(dict.fromkeys(c.disease for c in facts))
    sections = tuple(dict.fromkeys(c.section for c in facts))
    if ordinal or both:
        from src.safety import TOPICS

        group = resolve_group(m, chunks)
        if m.comparison and not group:
            return "reference"
        options = (
            group
            if group and not earlier
            else (
                topics
                if len(topics) == 2
                else tuple(dict.fromkeys(t for t in (m.older, previous) if t))
            )
        )
        if both and len(options) == 2:
            parasite = re.search("parasit|परजीवी|ஒட்டுண்ணி", q)
            viral = re.search("virus|viral|वायर|வைர", q)
            if parasite or viral:
                if parasite and "malaria" in options and not viral:
                    return Plan(("malaria",), ("parasites", "transmission"), "parasite", True)
                if viral and "dengue" in options and "fever" not in options and not parasite:
                    return Plan(("dengue",), ("overview",), "viral", True)
                return "reference"
        if earlier and m.older not in anchored:
            return "reference"
        if len(options) != 2:
            return "reference"
        second = ordinal and re.search("doos|dus|second|latter|दूसरी|இரண்டா", ordinal[0])
        chosen = options if both else (options[int(bool(second))],)
        depth = (
            "table"
            if re.search("table|तालिका|அட்டவணை", q)
            else "simple"
            if re.search("simple|आसान|எளி", q)
            else "standard"
        )
        wanted = tuple(
            s
            for s in ("symptoms", "prevention", "transmission", "risk_factors")
            if re.search(TOPICS[s], q)
            or (s == "transmission" and re.search("transmit|spread|फैल|பரவ", q))
            or (s == "prevention" and re.search("prevent|बचाव|தடு|தடுப்", q))
        )
        if earlier and not wanted and transforming(q):
            return "reference"  # anchors do not encode full previous answers
        if not wanted and both and transforming(q) and len(topics) == 2:
            wanted = sections
        return Plan(chosen, wanted or ("overview",), "compare" if both else "followup", True, depth)
    if len(topics) > 2 or len(topics) * len(sections) > 8:
        return "reference"
    if len(topics) == 1 and (
        re.fullmatch(r"(?:aur|more|और|மேலும்)[?!. ]*", q)
        or (re.search(DETAIL, q) and not re.search(TRANSFORM, q) and not preference(q))
    ):
        from src.understanding import resolve

        full = resolve(topics[0] + " in detail")
        if full:
            extra = tuple(k for k in full.sections if k not in sections)
            return (
                Plan(topics, extra or full.sections, "expand", True, "detailed")
                if extra
                else "exhausted"
            )
    short = re.search(r"main points|short|brief|summari|संक्षेप|சுருக்க", q)
    depth = "table" if re.search(r"table|तालिका|அட்டவணை", q) else "short" if short else m.depth
    if (
        re.search(r"simple|simplify|easy|आसान|सरल|எளி|understand|बच्चा|samajh", q)
        and depth != "table"
    ):
        depth = "simple"
    if len(topics) == 2 and re.fullmatch(r"summari[sz]e[.! ]*", q) and "overview" in sections:
        sections = ("overview",)
    if short and not preference(q) and not re.search("simple|easy|आसान|सरल|எளி", q):
        depth = "short"
    return Plan(
        topics,
        sections,
        "compare"
        if len(topics) == 2
        else "duration_transform"
        if m.duration and topics == ("dengue",) and sections == ("symptoms",)
        else "transform",
        True,
        depth,
    )


COPY = {
    "thanks": ["You're welcome.", "आपका स्वागत है।", "Khushi hui madad karke.", "மகிழ்ச்சி."],
    "reference": [
        "Which topic should I explain?",
        "किस विषय को समझाऊँ?",
        "Kis baare mein samjhaun?",
        "எந்தத் தலைப்பை விளக்க வேண்டும்?",
    ],
    "exhausted": [
        "Which part would you like to explore further?",
        "किस हिस्से पर और जानकारी चाहिए?",
        "Kis hisse par aur baat karein?",
        "எந்தப் பகுதியை மேலும் விளக்க வேண்டும்?",
    ],
    "languages": [
        "I can explain in English, Hindi, Hinglish or Tamil.",
        "मैं हिंदी, अंग्रेज़ी, हिंग्लिश और तमिल में समझा सकता हूँ।",
        "Main Hindi, English, Hinglish aur Tamil mein samjha sakta hoon.",
        "தமிழ், இந்தி, ஆங்கிலம், ஹிங்லிஷ் ஆகிய மொழிகளில் விளக்க முடியும்.",
    ],
    "feedback": [
        "Sorry I missed your point. What should I focus on?",
        "माफ़ कीजिए। किस बात पर ध्यान दूँ?",
        "Maaf karna, baat dohra di. Kis cheez ka jawab chahiye tha?",
        "மன்னிக்கவும். எந்த விஷயத்தை விளக்க வேண்டும்?",
    ],
    "negated": [
        "I understand you're saying those symptoms are absent. I can't assess your safety here. What would you like to know?",
        "आपने बताया कि ये लक्षण नहीं हैं। यहाँ स्थिति का आकलन नहीं हो सकता। आप क्या जानना चाहेंगे?",
        "Samjha, aap keh rahe hain ki ye takleef nahi hai. Chat se safety ka pata nahi chalta. Aap kya jaanna chahte hain?",
        "இந்த அறிகுறிகள் இல்லை என்று சொல்கிறீர்கள். இங்கு பாதுகாப்பை மதிப்பிட முடியாது. என்ன தெரிந்துகொள்ள விரும்புகிறீர்கள்?",
    ],
}


def reply(key, lang):
    return COPY[key][LANGS.index(lang)]
