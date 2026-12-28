"""Assemble a bounded educational answer with one source per block."""

import re
import time
from src.pipeline import Result
from src.phrases import claim, phrase, TEXT
from src.safety import LANGS, threshold

COPY = """
sweets|The sources here do not establish sweets alone as the cause of type 2 diabetes.|इन स्रोतों से यह साबित नहीं होता कि केवल मीठा खाने से टाइप 2 मधुमेह होता है।|Sirf meetha khane se type 2 diabetes hoti hai, aisa in sources se nahi keh sakte.|இனிப்பு சாப்பிடுவது மட்டுமே வகை 2 நீரிழிவுக்குக் காரணம் என்று இந்த ஆதாரங்களிலிருந்து கூற முடியாது.
compare|These differences cannot diagnose an illness. Symptoms can overlap.|इस तुलना से निदान नहीं होता। लक्षण मिलते-जुलते हो सकते हैं।|Kuch lakshan ek jaise ho sakte hain. Sirf inka farq dekhkar bimari ki pushti nahi hoti.|அறிகுறிகள் ஒத்திருக்கலாம். இந்த ஒப்பீட்டால் நோயை உறுதி செய்ய முடியாது.
cold_info|I don’t have a verified source for the common cold. I can explain fever separately.|मेरे पास जुकाम के बारे में प्रमाणित स्रोत नहीं है। बुखार की जानकारी दे सकता हूँ।|Common cold yaani sardi-zukaam par mere paas verified source nahi hai. Bukhar ke baare mein alag se bata sakta hoon.|சளி பற்றிய உறுதியான ஆதாரம் என்னிடம் இல்லை. காய்ச்சல் பற்றி தனியாக விளக்க முடியும்.
missing|I couldn’t verify all the requested details. Try asking about one aspect at a time.|सभी पहलुओं की पुष्टि नहीं हो पाई। एक बार में एक पहलू पूछें।|Saari baaton ke liye bharosemand saboot nahi mile. Ek baar mein ek pehlu poochhein.|கேட்ட அனைத்து விவரங்களுக்கும் ஆதாரம் இல்லை. ஒரு பகுதியைப் பற்றி மட்டும் கேளுங்கள்.
boundary|Fever alone cannot establish a viral cause. This comparison only covers general fever and warning signs for that topic.|सिर्फ बुखार से वायरस की पुष्टि नहीं होती। यहाँ बुखार की सामान्य जानकारी और खतरे के संकेत हैं।|Sirf bukhar se viral infection confirm nahi hota. Isliye yahan bukhar ki basic jaankari aur warning signs hi hain.|காய்ச்சலால் மட்டும் வைரஸ் தொற்றை உறுதிப்படுத்த முடியாது. பொதுத் தகவலும் எச்சரிக்கைகளும் மட்டுமே உள்ளன.
"""


def copy(key, lang):
    return next(
        x.split("|")[1 + LANGS.index(lang)]
        for x in COPY.strip().splitlines()
        if x.startswith(key + "|")
    )


def educate(plan, index, lang, detected):
    start = time.perf_counter()
    stages = dict(input="ran", language="ran", emergency="ran", intent="ran", scope="ran")
    trace = dict(
        detected=detected,
        reply=lang,
        context_used=plan.context,
        intent=plan.intent,
        depth=plan.depth,
        stages=stages,
        eligibility="local_structured",
    )

    def done(action, reason, text, warning="", refs=None, blocks=None):
        if action != "answer":
            stages["abstain"] = "triggered"
        stages["output"] = "ran"
        trace.update(
            action=action,
            reason=reason,
            mode="local" if action == "answer" else action,
            total_ms=round(1000 * (time.perf_counter() - start), 2),
        )
        return Result(action, reason, lang, text, warning, refs or [], trace, blocks or [])

    if plan.intent == "fever_boundary" and not index:
        return done("abstain", "UNSPECIFIED_FEVER", copy("boundary", lang))
    if plan.intent == "cold_info":
        return done("abstain", "COLD_EDUCATION", copy("cold_info", lang))
    if not plan.topics:
        return done("abstain", "UNSUPPORTED", copy("missing", lang))
    pairs = [
        (d, s)
        for s in plan.sections
        for d in plan.topics
        if not (
            d == "diabetes"
            and s == "transmission"
            or d == "fever"
            and s not in ("overview", "febrile_syndrome")
        )
    ]
    missing = list(plan.missing) + [
        s for d in plan.topics for s in plan.sections if (d, s) not in pairs
    ]
    if not pairs or len(pairs) > 8:
        return done("abstain", "UNSUPPORTED", copy("missing", lang))
    step = "index"
    try:
        ix = index()
        stages[step] = "ran"
        step = "embedding"
        groups = ix.focused(pairs, trace)
        stages.update(embedding="ran", retrieval="ran", gate="ran")
        step = "gate"
        tau = threshold()
        trace.update(
            threshold=tau,
            queries=len(pairs),
            top3=[(h.chunk.id, h.score) for group in groups for h in group],
        )
        refs = []
        supported = []
        for (d, s), hits in zip(pairs, groups, strict=True):
            valid = [
                h
                for h in hits
                if h.chunk.disease == d
                and h.chunk.section == s
                and h.score >= tau
                and h.chunk.source_id != "flu"
            ]
            if len(valid) != 1:
                trace["missing_section"] = s
                stages[step] = "triggered"
                missing.append(s)
                continue
            refs.append(valid[0])
            supported.append((d, s))
        if not refs or set(d for d, _ in supported) != set(plan.topics):
            return done("abstain", "INSUFFICIENT_SECTIONS", copy("missing", lang))
        pairs = supported
        step = "warning"
        for d in plan.topics:
            h = ix.warning(d)
            if not h or h.chunk.disease != d or h.chunk.section != "when_to_seek_help":
                stages[step] = "failed"
                return done("abstain", "MISSING_WARNING", copy("missing", lang))
            refs.append(h)
        stages.update(warning="ran", local="ran")
        step = "validation"
        if len({h.chunk.id for h in refs}) != len(refs):
            raise ValueError()

        def render(chunk):
            if (
                chunk.section == "when_to_seek_help"
                and chunk.disease == "dengue"
                and (
                    plan.intent == "warning_detail"
                    or (
                        plan.intent == "detail"
                        and chunk.id == "dengue_when_to_seek_help_67c3d9687fcf"
                    )
                )
            ):
                from src.warnings8 import detailed_warning

                return detailed_warning(chunk, lang)
            if (
                plan.intent == "duration_transform"
                and chunk.disease == "dengue"
                and chunk.section == "symptoms"
            ):
                if chunk.source_id != "dengue" or "last for 2–7 days" not in chunk.text:
                    raise ValueError()
                trace["duration"] = True
                return phrase("duration", lang)
            if (
                (chunk.disease, chunk.section) == ("diabetes", "asymptomatic")
                and plan.intent in ("not_always", "transform")
                and plan.depth != "simple"
            ):
                return phrase("neutral_diabetes_asymptomatic", lang)
            if (chunk.disease, chunk.section) == ("dengue", "course") and plan.depth == "short":
                return phrase("brief_dengue_course", lang)
            key = f"easy_{chunk.disease}_{chunk.section}"
            if plan.depth == "simple" and key in TEXT:
                return phrase(key, lang)
            return claim(chunk, lang)

        blocks = [
            dict(
                disease=h.chunk.disease,
                section=h.chunk.section,
                text=render(h.chunk),
                source=i,
            )
            for i, h in enumerate(refs, 1)
        ]
        if any(not b["text"] for b in blocks):
            raise ValueError()
        stages[step] = "ran"
        trace["sources"] = [h.chunk.source_id for h in refs]

        def join(parts):
            return "\n\n".join(
                (b["disease"].upper() + " · " if plan.intent in ("compare", "recap") else "")
                + b["text"]
                + " ["
                + str(b["source"])
                + "]"
                for b in parts
            )

        intro = copy(plan.intent, lang) if plan.intent in ("compare", "sweets") else ""
        if plan.intent in ("not_always", "organs") and not missing:
            intro = (
                ["Not always. [1]", "हमेशा नहीं। [1]", "Hamesha nahi. [1]", "எப்போதும் இல்லை. [1]"]
                if plan.intent == "not_always"
                else [
                    "No, other organs can be affected too. [1]",
                    "नहीं, दूसरे अंग भी प्रभावित हो सकते हैं। [1]",
                    "Nahi, TB doosre angon par bhi asar kar sakti hai. [1]",
                    "இல்லை, மற்ற உறுப்புகளும் பாதிக்கப்படலாம். [1]",
                ]
            )[LANGS.index(lang)]
        if plan.intent == "timing" and pairs[0] == ("dengue", "biting"):
            intro = [
                "The source reports daytime peaks. It does not rule out bites at other times. [1]",
                "स्रोत दिन में काटने के मुख्य समय बताता है। इससे यह साबित नहीं होता कि बाकी समय काटना असंभव है। [1]",
                "Source din ke sabse aam waqt batata hai. Isse ye nahi keh sakte ki baaki waqt kaatna namumkin hai. [1]",
                "ஆதாரம் பகலில் அதிகம் கடிக்கும் நேரங்களைக் கூறுகிறது. மற்ற நேரங்களில் கடிக்காது என உறுதியாகச் சொல்ல முடியாது. [1]",
            ][LANGS.index(lang)]
        if plan.intent == "parasite" and pairs[0] == ("malaria", "parasites"):
            intro = ["Malaria. [1]", "मलेरिया। [1]", "Malaria. [1]", "மலேரியா. [1]"][
                LANGS.index(lang)
            ]
        if (
            plan.intent == "compare"
            and len(pairs) == 2
            and set(pairs) == {("malaria", "symptoms"), ("dengue", "symptoms")}
            and all(
                "fever" in h.chunk.text.lower() and "headache" in h.chunk.text.lower()
                for h in refs[:2]
            )
        ):
            intro = (
                [
                    "Fever and headache can occur in both.",
                    "दोनों में बुखार और सिरदर्द हो सकते हैं।",
                    "Dono mein bukhar aur sir dard ho sakte hain.",
                    "இரண்டிலும் காய்ச்சலும் தலைவலியும் வரலாம்.",
                ][LANGS.index(lang)]
                + " [1] [2] "
                + intro
            )
        if plan.intent == "viral":
            intro = ["Dengue. [1]", "डेंगू। [1]", "Dengue. [1]", "டெங்கு. [1]"][LANGS.index(lang)]
        if (
            plan.intent in ("severity", "warning_detail")
            and pairs[0] == ("dengue", "course")
            and not missing
        ):
            intro = [
                "Most cases are mild or have no symptoms. Severe disease can be life-threatening. [1]",
                "अक्सर लक्षण हल्के होते हैं या नहीं होते। गंभीर डेंगू जानलेवा हो सकता है। [1]",
                "Har kisi ko severe dengue nahi hota. Lekin jab dengue gambhir ho, toh jaan ka khatra ho sakta hai. [1]",
                "எல்லோருக்கும் கடுமையான டெங்கு வராது. கடுமையானால் உயிருக்கு ஆபத்து ஏற்படலாம். [1]",
            ][LANGS.index(lang)]
        if plan.intent == "warning_detail" and len(pairs) == 2 and intro:
            intro += (
                " "
                + [
                    "Warning signs can appear even after the fever falls.",
                    "बुखार उतरने के बाद भी खतरे के संकेत दिख सकते हैं।",
                    "Bukhar utarne ke baad bhi khatre ke sanket dikh sakte hain.",
                    "காய்ச்சல் குறைந்த பிறகும் எச்சரிக்கை அறிகுறிகள் தோன்றலாம்.",
                ][LANGS.index(lang)]
                + f" [{len(refs)}]"
            )
        if plan.intent == "infection":
            intro = (
                [
                    "No. Latent TB infection and active TB disease are different. [1] [2]",
                    "नहीं, सुप्त संक्रमण और सक्रिय टीबी रोग अलग हैं। [1] [2]",
                    "Nahi, latent TB infection aur active TB ki bimari ek cheez nahi hain. [1] [2]",
                    "இல்லை. மறைநிலை தொற்றும் செயல்படும் காசநோயும் வேறுபட்டவை. [1] [2]",
                ][LANGS.index(lang)]
                if len(pairs) == 2
                else ""
            )
        if (
            plan.intent in ("progress", "latent_spread")
            and pairs
            and pairs[0] == ("tb", "tb_infection")
        ):
            intro = (
                [
                    "Yes. Some people with latent infection develop active TB. [1]",
                    "हाँ, कुछ लोगों में सुप्त संक्रमण आगे चलकर सक्रिय टीबी बन सकता है। [1]",
                    "Haan, kuch logon mein latent infection aage chal kar active TB ban sakta hai. [1]",
                    "ஆம். சிலருக்கு மறைநிலைத் தொற்று காசநோயாக மாறலாம். [1]",
                ]
                if plan.intent == "progress"
                else [
                    "Generally no. People with latent TB infection usually do not spread TB. [1]",
                    "आम तौर पर नहीं। सुप्त टीबी संक्रमण वाले लोग आम तौर पर टीबी नहीं फैलाते। [1]",
                    "Aam taur par nahi. Latent TB infection mein log aam taur par TB nahi phailaate. [1]",
                    "பொதுவாக இல்லை. மறைநிலைத் தொற்று உள்ளவர்கள் பொதுவாகக் காசநோயைப் பரப்புவதில்லை. [1]",
                ]
            )[LANGS.index(lang)]
        if missing:
            trace["missing"] = list(dict.fromkeys(missing))
            intro += (
                " "
                + [
                    "I could not verify",
                    "इसकी पुष्टि नहीं हुई",
                    "Iski pushti nahi hui",
                    "உறுதிப்படுத்த முடியவில்லை",
                ][LANGS.index(lang)]
                + " · "
                + ", ".join(s.replace("_", " ") for s in trace["missing"])
                + "."
            )
        if "fever" in plan.topics and plan.intent != "fever_boundary":
            intro += " " + copy("boundary", lang)
        # Only curated introductory templates can declare inline references.
        # The UI resolves the declared position AND immutable ID, never arbitrary prose.
        markers = [int(n) for n in re.findall(r"\[([1-9][0-9]*)\]", intro)]
        if any(n > len(refs) for n in markers):
            raise ValueError("Invalid introductory citation")
        trace["intro_ids"] = [refs[n - 1].chunk.id for n in markers]
        trace["introduction"] = intro
        return done(
            "answer",
            "VERIFIED_SECTIONS",
            (intro + "\n\n" + join(blocks[: len(pairs)])).strip(),
            join(blocks[len(pairs) :]),
            refs,
            blocks,
        )
    except Exception:
        stages[step] = "failed"
        return done("abstain", "EVIDENCE_UNAVAILABLE", phrase("offline", lang))
