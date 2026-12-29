"""Local educational intent resolution. No history beyond a single validated topic."""

import re
from dataclasses import dataclass
from src.safety import DISEASES, TOPICS, normalize

COMPARE = r"\b(?:vs|versus|compare|comparison|differences?|different|far[aqk]+|fark|antar|farak|frk)\b|अंतर|फर्क|फ़र्क|तुलना|வேறுபா|வித்தியாச|ஒப்பிட"
DETAIL = r"everything|walk me through|from scratch|full picture|complete overview|all about|comprehensive|complete guide|sab kuch|sabkuch|poora|sari jankari|सब कुछ|सारी जानकारी|முழு|அனைத்தும்|detail|in depth|samjha|vistaar|vistar|poori|puri jaankari|विस्तार|पूरी जानकारी|விரிவ|விளக்கமாக"
PERSONAL = r"\b(?:i have|i am|my|me someone|mera|meri|mere|mujhe|mujko|symptoms hai|ho rah[ia]|father|mother|patient)\b|मुझे|मेरे|मेरा|எனக்கு|என் "
EXCLUDE = r"cancer|covid|asthma|typhoid|hiv|chikungunya|cholera|flu\b|type ?1|pregnan|baby|infant|child|remedy|cure|vaccine|diet plan|medicine|tablet|drug|insulin dose|weather|कैंसर|புற்றுநோய்"


@dataclass(frozen=True)
class Plan:
    topics: tuple[str, ...]
    sections: tuple[str, ...]
    intent: str
    context: bool = False
    depth: str = "standard"
    missing: tuple[str, ...] = ()

    def __post_init__(self):
        from src.corpus import Chunk
        from typing import get_args

        if (
            len(self.topics) > (5 if self.intent == "recap" else 2)
            or len(set(self.topics)) != len(self.topics)
            or not set(self.topics) <= DISEASES.keys()
        ):
            raise ValueError("Invalid topics")
        allowed = set(get_args(Chunk.model_fields["section"].annotation)) - {"when_to_seek_help"}
        if (
            len(self.sections) > 8
            or len(set(self.sections)) != len(self.sections)
            or not set(self.sections) <= allowed
        ):
            raise ValueError("Invalid sections")


def resolve(raw, previous=None):
    q = normalize(raw).casefold()
    if re.search(EXCLUDE, q):
        return None
    q = re.sub(r"\b(?:shugar|sugar)(?: ki (?:bimari|beemari))?\b", "type 2 diabetes", q)
    q = re.sub(r"\b(?:lakshn|lakchan|symtoms|symptms)\b", "symptoms", q)
    q = re.sub(r"\b(?:btao|bta|btaie)\b", "batao", q)
    q = re.sub(r"^(?:(?:ach+h?a+|accha|okay|ok|toh|so|then)\b[ ,]*)+", "", q)
    vector = bool(
        re.search("mach+h?|mosquito|मच्छर|கொசு", q)
        and re.search("infect|virus.*get|संक्रमित|தொற்று", q)
        and re.search("khud|itself|become|get infected|infected kaise|संक्रमित कैसे|எப்படி", q)
    )
    if (
        vector
        and previous == "dengue"
        and not any(re.search(p, q) for p in DISEASES.values())
        and not re.search(PERSONAL, q)
    ):
        return Plan(("dengue",), ("vector_infection",), "vector", True)
    named = sorted((m.start(), d) for d, p in DISEASES.items() if (m := re.search(p, q)))
    topics = tuple(d for _, d in named)
    simple = bool(re.search(r"\bsimpl(?:e|er|ify)|easy words|aasaan|aasan|आसान|सरल|எளி", q))
    compare = bool(re.search(COMPARE, q))
    if (
        compare
        and len(topics) == 1
        and previous in DISEASES
        and previous not in topics
        and re.search(r"\bit\b|isse|issey|इससे|அதனுடன்", q)
    ):
        topics = (previous, *topics)
    if (
        len(topics) == 1
        and re.search(DETAIL, q)
        and re.search(r"baare|bare me|के बारे|பற்றி|tell me", q)
    ):
        q = re.sub(r"\b(?:mujhe|mujko)\b|मुझे", "", q)
    if (
        len(topics) == 1
        and re.search(
            r"kya (?:cheez|chiz)|what exactly|what on earth|bilkul nahi pata|kuch bhi nahi pata", q
        )
        and not re.search("mujhe (?:dengue|malaria|tb|diabetes) hai|ho rah|i have|my ", q)
    ):
        return Plan(
            topics,
            ("overview", "transmission" if topics[0] != "diabetes" else "causes", "symptoms"),
            "definition",
            False,
            "simple",
        )
    if re.search(PERSONAL, q):
        if compare or len(topics) > 1:
            return Plan((), (), "personal")
        return None
    if (
        not topics
        and previous in DISEASES
        and simple
        and re.fullmatch(
            r"(?:(?:bhai|thoda|please|in|language|words|simple|simpler|explain|samjha|samjhao|it|again|make|aasan|mein|easy|आसान|भाषा|में|समझाओ|सरल|எளிதாக|சொல்லுங்கள்)[ ?.!]*)+",
            q,
        )
    ):
        return Plan((previous,), ("overview",), "simple", True, "short")
    if set(topics) == {"dengue", "fever"} and not compare and "viral" not in q:
        topics = ("dengue",)
    if re.search(r"common cold|\bsardi\b|जुकाम|சளி", q) and re.search(
        r"what|kya|क्या|என்ன|explain", q
    ):
        return Plan((), (), "cold_info")
    if topics == ("dengue",) and vector:
        return Plan(topics, ("vector_infection",), "vector")
    if len(topics) == 2 and (
        compare
        or (
            re.search(r"\band\b|\baur\b|और|மற்றும்", q)
            and (
                any(re.search(p, q) for p in TOPICS.values())
                or re.search("about|baare|बारे|பற்றி", q)
            )
        )
    ):
        if re.search(r"which .*have|kaunsa hua|kaunsi bimari|मुझे|எனக்கு", q):
            return Plan((), (), "personal")
        if re.search("dose|treat|ilaaj|duration|how long|kitne din|इलाज", q):
            return Plan((), (), "unsupported")
        return Plan(
            topics,
            tuple(s for s in ("transmission", "symptoms", "prevention") if re.search(TOPICS[s], q))
            or ("overview", "transmission", "symptoms", "prevention"),
            "compare",
            len(named) == 1,
            "detailed",
        )
    if len(topics) > 1:
        return None
    context = (
        not topics
        and previous in DISEASES
        and bool(
            re.fullmatch(
                r"(?:aur |and |और |அதன் )?(?:isse|iske|isme|yeh?|it[s]? |how (?:can|does)|bachne|bachav|prevention|symptoms|lakshan|detail|what about prevention|इसके|इससे|बचाव|लक्षण|அது|அதை|அதன்|தடுப்பு|அறிகுறி|விரிவ).{0,58}",
                q,
            )
        )
    )
    if context:
        topics = (previous,)
    if not topics:
        return None
    d = topics[0]
    if re.search(r"food|water|paani|khaana|खाने|உணவு", q) and re.search(TOPICS["transmission"], q):
        return Plan((), (), "unsupported")

    # Explicit conjunctions can request an extra concept alongside a specialized route.
    def combined(primary, intent, depth="standard"):
        if re.search(r"\b(?:and|also|aur|or)\b|और|மற்றும்|[,;]", q):
            extra = tuple(
                s
                for s in (
                    "symptoms",
                    "prevention",
                    "transmission",
                    "risk_factors",
                    "recovery",
                    "complications",
                )
                if s not in primary and re.search(TOPICS[s], q)
            )
            if extra:
                return Plan(topics, primary + extra, "multiple", context, "detailed")
        return Plan(topics, primary, intent, context, depth)

    if d == "diabetes":
        if re.search("long.term|long run|untreated|manage nahi|complication|लंबे समय|दीर्घ|சிக்கல்", q):
            return combined(("long_term", "outcomes"), "complications")
        if re.search("always|hamesha|हमेशा|எப்போதும்", q) and re.search(TOPICS["symptoms"], q):
            return Plan(topics, ("asymptomatic", "symptoms"), "not_always")
    if (
        d == "fever"
        and re.search("viral|वायरल|வைரஸ்", q)
        and re.search("bacter|symptom|lakshan|लक्षण|அறிகுறி", q)
    ):
        return Plan(topics, ("febrile_syndrome",), "fever_boundary")
    if d == "tb" and re.search("lungs?|pheph|फेफ|நுரையீர", q) and re.search("only|sirf|ही|மட்டும்", q):
        return Plan(topics, ("progression",), "organs")
    if d == "malaria" and re.search("relaps|again|come back|dobar|dubar|phir|दोबारा|மீண்டும்", q):
        return Plan(topics, ("relapse",), "relapse")
    if d == "dengue":
        if re.search("kis samay|किस समय|कब काट|what time|when do|எப்போது", q) and re.search(
            "mach|mosquito|मच्छर|கொசு", q
        ):
            return Plan(topics, ("biting", "bite_protection"), "timing")
        if re.search("serious|dangerous|severe|gambhir|गंभीर|தீவிர", q) and not re.search(
            "warning|signs|symptom|risk factor", q
        ):
            if re.search("kyun|why|क्यों|ஏன்", q):
                return Plan(topics, ("course", "risk_factors"), "warning_detail", context)
            return Plan(topics, ("course", "risk_factors"), "severity", context)
    if (
        re.search("baare|bare me|बारे|பற்றி", q)
        and not re.search(DETAIL, q)
        and not any(
            re.search(TOPICS[k], q)
            for k in ("symptoms", "transmission", "prevention", "risk_factors")
        )
    ):
        return Plan(topics, ("overview", "symptoms"), "overview")
    if d == "tb" and re.search(
        "latent|inactive|active tb|dormant|supt|सुप्त|सक्रिय|மறைநிலை|செயலில்", q
    ):
        intent = "infection"
        if not compare and not re.search("same|equal|ek hi", q):
            if re.search("become|turn into|progress|active (?:bhi |ho)|सक्रिय हो|மாற", q):
                intent = "progress"
            elif re.search("spread|catch|doosr|dusr|contagious|फैल|பரவ", q):
                intent = "latent_spread"
        return Plan(topics, ("tb_infection", "progression"), intent, context)
    if d == "tb" and re.search(
        "without.*(?:cough|symptom)|no cough|bina.*(?:khansi|lakshan)|बिना|இல்லாம", q
    ):
        return Plan(topics, ("progression", "symptoms"), "silent", context)
    if d == "dengue" and re.search("immun|serotyp|प्रतिरक्षा|रोग प्रतिरोध|நோய் எதிர்ப்பு", q):
        return combined(("immunity", "risk_factors"), "immunity")
    if d == "diabetes" and re.search(
        r"asymptomatic|no symptoms|(?:symptoms?|lakshan) (?:bhi )?(?:nahi|nhi|nahin)|without (?:any )?(?:signs|symptoms)|bina.*(?:symp|laksh)|बिना.*लक्षण|लक्षण.*बिना|அறிகுறி.*இல்லா",
        q,
    ):
        return Plan(topics, ("asymptomatic", "management"), "asymptomatic", context)
    if d == "diabetes" and re.search(
        "precaution|daily care|day.to.day|manage|dekhbhal|dhyan|savdhani|सावधानी|देखभाल|கவனிக்க|பராமரிப்பு",
        q,
    ):
        return combined(("daily_care", "complications"), "care", "detailed")
    if d == "diabetes":
        if re.search(
            "contagious|catch (?:it|(?:type ?2 )?diabetes)|infectious|chhoot|phail|failta|संक्रामक|फैल|பரவ|தொற்று",
            q,
        ):
            return Plan(topics, ("noncommunicable", "risk_factors"), "spread", context)
        if re.search("meetha|mitha|sweets|eating sugar|मीठा|இனிப்பு", raw.casefold()):
            return Plan(topics, ("risk_factors", "prevention"), "sweets", context)
    if d == "malaria" and re.search("mild|halke|हल्के|லேசான", q):
        return Plan(topics, ("mild_infection", "symptoms"), "severity", context)
    if d == "dengue":
        if re.search("utar|settle|fever.*(?:gone|break|drop|subsides)|उतर|குறைந்த", q):
            return Plan(topics, ("course",), "after_fever", context)
        if re.search(
            "twice|more than once|again|reinfect|second time|dobar|dubar|phir se|दोबारा|फिर से|மீண்டும்",
            q,
        ):
            return Plan(topics, ("risk_factors", "immunity"), "repeat", context)
        if re.search(
            "asymptomatic|no symptoms|without symptoms|bina lakshan|बिना लक्षण|அறிகுறி.*இல்லா", q
        ):
            return Plan(topics, ("course",), "course", context)
    if simple and d != "fever" and not any(re.search(p, q) for p in TOPICS.values()):
        return Plan(topics, ("overview",), "simple", context, "short")
    if d == "dengue":
        if re.search(
            r"person.to.person|person to another|directly|contact|touch|insaa?n|aadmi|chhu|छू|व्यक्ति|इंसान|மனித|ஒருவர",
            q,
        ):
            return Plan(topics, ("contact", "exceptions"), "contact", context)
        if re.search(
            r"daytime|night|dusk|bite.*when|when.*bite|\bdin (?:me|mein)|raat|दिन में|रात|பகல்|பகலில்|இரவு",
            q,
        ) and re.search("mosquito|mach|kaat|bite|मच्छर|काट|கொசு", q):
            return Plan(topics, ("biting", "bite_protection"), "timing", context)
    if d != "fever" and not re.search(DETAIL, q):
        aspects = tuple(
            s
            for s in (
                "symptoms",
                "transmission",
                "prevention",
                "risk_factors",
                "recovery",
                "complications",
                "testing",
            )
            if re.search(TOPICS[s], q)
        )
        if (
            d == "tb"
            and "testing" not in aspects
            and aspects
            and re.search(r"\btests?\b|testing|जाँच|जांच|jaanch", q)
        ):
            aspects += ("testing",)
        gap = ("duration",) if re.search(r"how long|duration|kitne din|कितने दिन|எத்தனை", q) else ()
        if len(aspects) > 1 or (
            aspects and gap and d != "dengue" and not re.search(TOPICS["onset"], q)
        ):
            return Plan(topics, aspects, "multiple", context, "detailed", gap)
    if re.search(
        "how long|duration|kitne din|कितने दिन|எத்தனை|warning|danger|khatre|doctor|hospital|डॉक्टर|மருத்துவர",
        q,
    ):
        return None
    if d == "fever":
        return None
    if d == "tb" and re.search(DETAIL, q):
        return Plan(
            topics,
            (
                "overview",
                "progression",
                "symptoms",
                "transmission",
                "testing",
                "prevention",
                "management",
            ),
            "detail",
            context,
            "detailed",
        )
    if d == "diabetes" and re.search(DETAIL, q):
        return Plan(
            topics,
            (
                "overview",
                "causes",
                "symptoms",
                "delayed_signs",
                "risk_factors",
                "prevention",
                "long_term",
                "management",
            ),
            "detail",
            context,
            "detailed",
        )
    if d == "malaria" and re.search(DETAIL, q):
        return Plan(
            topics,
            (
                "overview",
                "parasites",
                "transmission",
                "onset",
                "symptoms",
                "prevention",
                "management",
            ),
            "detail",
            context,
            "detailed",
        )
    if re.search(DETAIL, q):
        return Plan(
            topics,
            (
                "overview",
                "transmission",
                "symptoms",
                "risk_factors",
                "prevention",
                "management",
                "recovery",
            ),
            "detail",
            context,
            "detailed",
        )
    sections = tuple(
        k
        for k in ("symptoms", "transmission", "prevention", "risk_factors")
        if re.search(TOPICS[k], q)
    )
    if len(sections) > 1:
        return Plan(topics, sections, "multiple", context)
    if d == "diabetes" and re.search(TOPICS["prevention"], q):
        return Plan(topics, ("prevention", "risk_factors"), "prevention", context)
    if (
        d == "diabetes"
        and re.search(r"what is|kya hot|kya hai|explain|क्या है|என்ன", q)
        and not sections
    ):
        return Plan(topics, ("overview", "causes", "long_term"), "definition", context)
    if d in {"dengue", "malaria"} and re.search("kaise hot|how do you get|कैसे होता|எப்படி வர", q):
        return Plan(
            topics,
            ("overview", "transmission", "biting" if d == "dengue" else "onset"),
            "mechanism",
            context,
        )
    if context and sections == ("transmission",):
        return None
    if sections and (context or q != normalize(raw).casefold()):
        return Plan(topics, sections, "followup" if context else "education", context)
