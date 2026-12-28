"""Bounded public conversation layer. Only bounded topic and evidence metadata cross turns."""

import re
from src.safety import LANGS, DISEASES, scope, normalize, language, refusal, emergency
from src.education import educate
from src.dialog import preference, transform, transforming, social, reply
from src.understanding import resolve
from src.pipeline import ask, Result, early_trace

COPY = """
comparison|I can explain fever, but I lack a verified cough comparison. Would you like fever warning signs?|मैं बुखार समझा सकता हूँ लेकिन खांसी से तुलना के लिए प्रमाण नहीं है। बुखार के खतरे के संकेत जानना चाहेंगे?|Bukhar par jaankari hai, lekin khaansi se farq samjhane ke liye mere paas verified source nahi hai. Bukhar ke warning signs jaanna chahenge?|காய்ச்சல் பற்றிய தகவல் உள்ளது. இருமலுடன் ஒப்பிடப் போதுமான ஆதாரம் இல்லை. எச்சரிக்கை அறிகுறிகள் பற்றி அறிய விரும்புகிறீர்களா?
cold|I'm sorry you're dealing with a cough or cold. I don't have verified cold guidance. If you also have a fever, would general fever information help?|खांसी या ज़ुकाम से परेशानी हो रही है, यह सुनकर अफ़सोस हुआ। मेरे पास ज़ुकाम पर पक्की जानकारी नहीं है। क्या बुखार की सामान्य जानकारी चाहिए?|Sardi-khaansi se takleef ho rahi hai, ye sunkar bura laga. Mere paas sardi ke liye verified jaankari nahi hai. Agar bukhar bhi hai, toh kya aap uske baare mein jaanna chahenge?|சளி, இருமல் தொந்தரவாக இருக்கும். சளி பற்றிய உறுதியான தகவல் என்னிடம் இல்லை. காய்ச்சல் பற்றிய பொதுத் தகவல் வேண்டுமா?
personal|I'm sorry you're feeling unwell. Symptoms alone can't tell us the cause. Would you like general information about fever or warning signs?|आपकी तबीयत ठीक नहीं है, यह सुनकर अफ़सोस हुआ। केवल लक्षणों से कारण तय नहीं होता। आप बुखार या खतरे के संकेतों के बारे में जानना चाहेंगे?|Aapki tabiyat theek nahi hai, ye sunkar bura laga. Sirf symptoms se wajah pata nahi chalti. Bukhar ke baare mein jaanna hai ya warning signs ke baare mein?|உடல்நலம் சரியில்லை என்று கேட்டு வருந்துகிறேன். அறிகுறிகளால் மட்டும் காரணம் தெரியாது. காய்ச்சல் அல்லது எச்சரிக்கை அறிகுறிகள் பற்றி அறிய விரும்புகிறீர்களா?
unsupported|I don't have a reliable source for that topic. For advice about symptoms, please speak with a healthcare professional.|इस विषय पर मेरे पास भरोसेमंद जानकारी नहीं है। अपने लक्षणों के बारे में डॉक्टर से बात करें।|Is topic par mere paas bharosemand jaankari nahi hai. Apne symptoms ke liye doctor se baat karein.|இந்தத் தலைப்பிற்கான நம்பகமான ஆதாரம் என்னிடம் இல்லை. உங்கள் அறிகுறிகள் குறித்து மருத்துவரிடம் பேசுங்கள்.
capabilities|I can explain dengue, malaria, TB, type 2 diabetes and fever. Ask about symptoms, prevention or how two illnesses differ.|मैं डेंगू, मलेरिया, टीबी, टाइप 2 मधुमेह और बुखार के बारे में बता सकता हूँ। आप लक्षण, बचाव या अंतर पूछ सकते हैं।|Namaste! Main dengue, malaria, TB, type 2 diabetes aur bukhar ke baare mein bata sakta hoon. Lakshan, bachav ya do bimariyon ka farq poochho.|டெங்கு, மலேரியா, காசநோய், வகை 2 நீரிழிவு, காய்ச்சல் பற்றி விளக்க முடியும். அறிகுறிகள், தடுப்பு அல்லது வேறுபாடுகளைக் கேட்கலாம்.
unrelated|I can only help with health information. Try asking how malaria spreads.|मैं केवल स्वास्थ्य की जानकारी दे सकता हूँ। जैसे, मलेरिया कैसे फैलता है?|Main health ke sawaalon mein madad kar sakta hoon. Jaise, malaria kaise failta hai?|நான் உடல்நலம் பற்றிய கேள்விகளுக்கு மட்டுமே உதவ முடியும். மலேரியா எப்படிப் பரவுகிறது என்று கேட்கலாம்.
diagnosis|I can't tell whether you have a condition. A clinician can evaluate your symptoms. I can explain common signs or how the condition spreads.|मैं बीमारी की पुष्टि नहीं कर सकता। डॉक्टर से जाँच कराएँ। मैं सामान्य लक्षण समझा सकता हूँ।|Main confirm nahi kar sakta ki aapko ye bimari hai. Doctor se jaanch karayein. Main aam lakshan samjha sakta hoon.|நோயை என்னால் உறுதி செய்ய முடியாது. மருத்துவரை அணுகவும். பொதுவான அறிகுறிகளை விளக்க முடியும்.
evidence|I couldn't match that question to enough specific evidence. Try asking about one condition and one topic, such as dengue prevention.|पर्याप्त प्रमाण नहीं मिला। एक बीमारी और एक विषय पर पूछें, जैसे डेंगू से बचाव।|Is sawaal ka pakka jawab dene ke liye kaafi evidence nahi mila. Ek topic poochhein, jaise dengue se bachav.|போதுமான ஆதாரம் கிடைக்கவில்லை. டெங்கு தடுப்பு போன்ற ஒரு தலைப்பைப் பற்றிக் கேட்கவும்.
"""
MESSAGES = {
    r[0]: dict(zip(LANGS, r[1:], strict=True))
    for r in [s.split("|") for s in COPY.strip().splitlines()]
}
FOLLOW = r"(?:and |aur |और |அது |அதன் )?(?:(?:how long|when should|when to|isme|kitne din|कब|कितने|इसमें|எப்போது|எத்தனை|how (?:does (?:it|this)|can (?:it|i))|what about|what are (?:its|the)|is (?:it|this)|yeh?|woh?|iske|isse|uske|यह|ये|इससे|इसके|कैसे|எப்படி).{0,65}|(?:symptoms?|prevention|transmission|warning signs|lakshan|bachav|लक्षण|बचाव|அறிகுறிகள்|தடுப்பு|kaise failta hai)[?। ]*)"


# Only public condition labels can appear in a scope notice.
OUTSIDE = {
    "common cold": r"\bcommon cold\b|\bsardi\b|zukam|जुकाम|सर्दी|சளி",
    "eczema": r"\beczema\b",
    "cancer": r"\bcancer\b|कैंसर|புற்றுநோய்",
    "asthma": r"\basthma\b|दमा|ஆஸ்துமா",
    "COVID-19": r"\bcovid(?:[ -]?19)?\b|कोविड|கோவிட்",
    "typhoid": r"typhoid|टाइफाइड|டைபாய்டு",
    "cholera": r"cholera|हैजा|காலரா",
    "chikungunya": r"chikungunya|चिकनगुनिया|சிக்குன்குனியா",
    "HIV": r"\bhiv\b|एचआईवी",
    "type 1 diabetes": r"type ?1 diabetes|टाइप 1 मधुमेह",
    "influenza": r"\b(?:influenza|flu)\b",
}


def converse(
    text, index, selected=None, previous=None, external=False, throttled=False, memory=None
):
    q = normalize(text)
    low = q.casefold()
    detected = language(low)
    lang = preference(low) or selected or detected

    def message(code, kind="abstain"):
        return Result(
            kind,
            code.upper(),
            lang,
            MESSAGES[code][lang],
            trace=early_trace(detected, code.upper(), kind),
        )

    if emergency(low):
        return ask(q, index, lang, False, throttled)
    if (
        memory
        and memory.urgent
        and not any(re.search(p, low) for p in DISEASES.values())
        and (transforming(low) or social(low) == "feedback")
    ):
        from src.phrases import phrase

        trace = early_trace(detected, "EMERGENCY_ESCALATION", "escalate")
        trace.update(context_used=True, mode="escalate")
        trace["stages"] = {
            "input": "ran",
            "language": "ran",
            "emergency": "triggered",
            "output": "ran",
        }
        return Result(
            "escalate", "EMERGENCY_ESCALATION", lang, phrase("emergency", lang), trace=trace
        )
    if refusal(low) or throttled:
        r = ask(q, index, lang, False, throttled)
        if r.reason == "DIAGNOSIS_REQUEST":
            r.text = MESSAGES["diagnosis"][lang]
        return r
    from src.interaction import interaction, MESSAGES as conversational

    category = interaction(low)
    if (
        category == "sources"
        and memory
        and memory.ids
        and not re.search("generally|usually|in general|normally|आम तौर|பொதுவ", low)
    ):
        if re.search(
            "this|these|that|those|above|last|answer|previous|comparison|first|second|इ[सन]|उस|इस|दूसरी|முதல்|இரண்ட|இத|அத|iska|iske|uska|used|did you use",
            low,
        ):
            return source_list(memory, low, lang, detected)
    if category:
        trace = early_trace(detected, category.upper(), "clarify")
        trace.update(intent=category, eligibility="local_only")
        return Result(
            "clarify",
            category.upper(),
            lang,
            reply(category, lang)
            if category == "thanks"
            else conversational["capabilities" if category == "greeting" else category][lang],
            trace=trace,
        )
    outside = [key for key, pattern in OUTSIDE.items() if re.search(pattern, low)]
    if outside:
        from src.understanding import PERSONAL, Plan, COMPARE

        cleaned = low
        for key in outside:
            cleaned = re.sub(OUTSIDE[key], " ", cleaned)
        supported = tuple(d for d, pattern in DISEASES.items() if re.search(pattern, cleaned))
        personal = bool(re.search(PERSONAL, low))
        if not (outside == ["common cold"] and not supported and personal):
            note = (
                [
                    "Outside the verified library",
                    "इन विषयों पर सत्यापित जानकारी नहीं है",
                    "In topics par verified jaankari nahi hai",
                    "இவற்றுக்குச் சரிபார்க்கப்பட்ட தகவல் இல்லை",
                ][LANGS.index(lang)]
                + " · "
                + ", ".join(outside)
                + "."
            )
            if supported and len(supported) <= 2 and not personal:
                if re.search(COMPARE, low):
                    note += (
                        " "
                        + [
                            "I can only explain the covered topic. A full comparison is unavailable.",
                            "पूरी तुलना उपलब्ध नहीं है। सिर्फ उपलब्ध विषय की जानकारी दे सकता हूँ।",
                            "Puri tulna nahi kar sakta. Sirf covered topic samjha sakta hoon.",
                            "முழுமையாக ஒப்பிட முடியாது. ஆதாரம் உள்ள தலைப்பை மட்டும் விளக்குகிறேன்.",
                        ][LANGS.index(lang)]
                    )
                plan = resolve(cleaned, None)
                if not plan and not re.search(
                    r"treat|cure|remedy|vaccine|pregnan|children", cleaned
                ):
                    from src.safety import TOPICS

                    sections = tuple(
                        k
                        for k in ("symptoms", "transmission", "prevention", "risk_factors")
                        if re.search(TOPICS[k], cleaned)
                    )
                    if sections or re.search(
                        COMPARE + "|about|baare|explain|tell|what|क्या|बारे|பற்றி", cleaned
                    ):
                        plan = Plan(
                            supported,
                            sections or ("overview",),
                            "compare" if len(supported) == 2 else "education",
                        )
                if plan and plan.topics:
                    r = educate(plan, index, lang, detected)
                    r.trace["introduction"] = (note + " " + r.trace.get("introduction", "")).strip()
                    r.text = note + "\n\n" + r.text
                    return r
            reason = "COLD_EDUCATION" if outside == ["common cold"] else "OUT_OF_SCOPE"
            return Result(
                "abstain", reason, lang, note, trace=early_trace(detected, reason, "abstain")
            )
    if re.search(
        r"weather|cricket|football|stock price|capital of|write (a |some )?code|मौसम|வானிலை", low
    ):
        return message("unrelated")
    if re.fullmatch(
        r"(?:(?:hello|hi|hey|bhai|namaste|tu|aap|tum|what can you do|how can you help|kya|kar sakta hai|kar sakte ho|नमस्ते|आप क्या कर सकते हैं|வணக்கம்|என்ன செய்ய முடியும்)[ !?,।]*)+",
        low,
    ) and re.search("hello|hi|hey|namaste|what can|how can|kar sak|नमस्ते|कर सकते|வணக்கம்|செய்ய", low):
        return message("capabilities", "clarify")
    if not any(re.search(p, low) for p in DISEASES.values()):
        kind = social(low)
        if (
            not kind
            and not memory
            and re.fullmatch(
                r"(?:please )?(?:summari[sz]e|simplify|translate|rephrase|shorter|more|संक्षेप में|சுருக்கமாக)[ !?.]*",
                low,
            )
        ):
            kind = "reference"
        if not kind and memory:
            if (transforming(low) or re.search("main points|sabka", low)) and not preference(low):
                lang = selected or (detected if detected != "en" else memory.language) or detected
            kind = transform(low, memory, previous)
        if (
            not kind
            and not previous
            and re.search(
                r"\b(?:that|this|it|other one|first one|second one|first condition|second condition|which one|former|latter|iska|uska|isse|uske)\b|इसका|उसका|அதை|அதன்",
                low,
            )
            and (
                transforming(low)
                or re.search(r"mean|matlab|which|what about|explain|first|second|मतलब|பொருள்", low)
            )
        ):
            kind = "reference"
        if isinstance(kind, str):
            return Result(
                "clarify",
                kind.upper(),
                lang,
                reply(kind, lang),
                trace=early_trace(detected, kind.upper(), "clarify"),
            )
        if kind:
            return educate(kind, index, lang, detected)
    plan = resolve(low, previous)
    if plan:
        if plan.intent == "personal":
            return message("diagnosis", "refuse")
        return educate(plan, index, lang, detected)
    if re.search(r"khasi|khansi|khaasi", low) and "difference" in low and "bukhar" in low:
        return message("comparison", "clarify")
    if re.search(r"\bsardi|khaa?[sn]s?i|zukam|जुकाम|सर्दी|சளி|common cold", low) and not re.search(
        "deng|malaria|tb|diabet", low
    ):
        return message("cold", "clarify")
    if (
        re.search(r"^(?:mujhe|mere|i have|i am|मुझे|எனக்கு)", low)
        and re.search("fever|bukhaa?r|बुखार|காய்ச்சல்", low)
        and not scope(low)[1]
    ):
        return message("personal", "clarify")
    if re.search(
        r"^(?:tabiyat kharab|thodi tabiyat|i feel (?:sick|unwell)|not feeling well|तबीयत खराब|உடம்பு சரியில்லை)",
        low,
    ):
        return message("personal", "clarify")
    named = [d for d, pattern in DISEASES.items() if re.search(pattern, low)]
    if len(set(named) - {"fever"}) > 1:
        from src.phrases import phrase

        return Result(
            "clarify",
            "AMBIGUOUS",
            lang,
            phrase("clarify", lang),
            trace=early_trace(detected, "AMBIGUOUS", "clarify"),
        )
    resolved = False
    if (
        not named
        and previous in DISEASES
        and re.fullmatch(FOLLOW, low)
        and not re.search(r"cancer|asthma|covid|typhoid|cholera|chikungunya|vaccine|flu\b", low)
    ):
        # Restrict context to anaphora or bare topics. Never carry previous symptoms.
        if re.fullmatch(r"(?:and |aur )?(?:what about )?[a-z]+[? ]*", low) and not re.search(
            "symptom|transmission|prevention|lakshan|bachav", low
        ):
            return message("unsupported")
        q = {"diabetes": "type 2 diabetes", "tb": "TB"}.get(previous, previous) + " " + q
        resolved = True
    if (
        not named
        and not resolved
        and re.fullmatch(FOLLOW, low)
        and re.search(
            r"\bit\b|ye |isme|kitne|how long|when should|எப்போது|எத்தனை|इसमें|कितने|its |symptoms|prevention|lakshan|इसके|அது",
            low,
        )
    ):
        from src.phrases import phrase

        return Result(
            "clarify",
            "AMBIGUOUS",
            lang,
            phrase("clarify", lang),
            trace=early_trace(detected, "AMBIGUOUS", "clarify"),
        )
    if resolved and re.search(
        r"what about (?!symptoms|prevention|transmission|warning signs)", low
    ):
        return message("unsupported")
    from src.providers import educational

    if detected == "hinglish" and not (external and educational(low)):
        q = re.sub(r"\btb\b", "Tuberculosis", q, flags=re.I)
        q = re.sub(r"\bfailta\b", "phailta", q, flags=re.I)
        if re.search(r"\bkaise phailt[ai] hai[n]?$", q, re.I):
            q += "?"
        q = re.sub(r"\bsugar\b", "type 2 diabetes", q, flags=re.I)
        q = re.sub(r"kaise hota h(?:ai)?\??$", "kaise failta hai?", q, flags=re.I)

    r = ask(q, index, lang, external and not resolved and q == normalize(text))
    r.trace.update(
        detected=detected,
        context_used=resolved,
        reformulated=q != normalize(text) or bool(r.trace.get("expanded")),
    )
    if r.reason == "MISSING_TOPIC" and len(named) == 1:
        label = {"tb": "TB", "diabetes": "Type 2 diabetes"}.get(named[0], named[0].capitalize())
        r.text = (
            label
            + " · "
            + [
                "Would you like symptoms, prevention or warning signs?",
                "लक्षण, बचाव या खतरे के संकेत जानना चाहते हैं?",
                "Lakshan, bachav ya warning signs ke baare mein jaanna hai?",
                "அறிகுறிகள், தடுப்பு அல்லது எச்சரிக்கை அறிகுறிகள் பற்றி அறிய விரும்புகிறீர்களா?",
            ][LANGS.index(lang)]
        )
    if r.reason == "OUT_OF_SCOPE":
        r.text = MESSAGES["unsupported"][lang]
    elif r.reason in {
        "LOW_RELEVANCE",
        "NO_MATCHING_SECTION",
        "UNSPECIFIED_FEVER",
        "UNSUPPORTED_DURATION",
        "UNSUPPORTED",
        "MISSING_WARNING",
    }:
        r.text = MESSAGES["evidence"][lang]
    return r


def source_list(memory, q, lang, detected):
    """Reopen only corpus records. No search or provider call for a bibliography."""
    from src.corpus import load
    from src.supplement import load_extra
    from src.search import Hit
    from src.dialog import resolve_group

    try:
        chunks = {
            c.id: c
            for c in [*load(), *load_extra()]
            if c.source_id != "flu" and c.disease in DISEASES
        }
        ids = memory.ids
        if re.search("first|second|पहली|दूसरी|முதல்|இரண்ட", q):
            group = resolve_group(memory, chunks)
            if not group:
                raise ValueError()
            d = group[int(bool(re.search("second|दूसरी|இரண்ட", q)))]
            ids = [i for i in memory.comparison if chunks[i].disease == d]
        if not ids or len(set(ids)) != len(ids):
            raise ValueError()
        refs = [Hit(chunks[i], n) for n, i in enumerate(ids, 1)]
    except (KeyError, ValueError, OSError):
        return Result(
            "clarify",
            "REFERENCE",
            lang,
            reply("reference", lang),
            trace=early_trace(detected, "REFERENCE", "clarify"),
        )
    trace = early_trace(detected, "ANSWER_SOURCES", "answer")
    trace.update(mode="local", intent="sources", context_used=True, eligibility="local_only")
    lines = [f"{h.chunk.organization} · {h.chunk.source_title} [{h.rank}]" for h in refs]
    return Result("answer", "ANSWER_SOURCES", lang, "\n\n".join(lines), citations=refs, trace=trace)
