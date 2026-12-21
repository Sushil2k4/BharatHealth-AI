"""Real initial searches. Offline counterfactual only on observed misses in synthetic inputs."""

import os
from pathlib import Path
import json
from src.safety import language, scope
from src.search import Index
from src.localmt import worker
from src.conversation import converse
from eval.translation import roman

PROBES = """dengue home_prevention Dengue se bachne ke liye cooler ka kya karein?
dengue recovery Dengue se recover hone ke baad bhi thakan rehti hai kya?
malaria onset Malaria ke machhar ke kaatne ke kitne din baad bukhar aa sakta hai?
malaria vector_control மழைக்காலத்தில் மலேரியாவிலிருந்து காக்க கொசுவலை உதவுமா?
tb testing टीबी की जांच के लिए कौन से टेस्ट होते हैं?
tb testing காசநோய் பரிசோதனை ஏன் அவசியம்?
diabetes management डायबिटीज की नियमित जाँच से क्या फायदा है?
diabetes risk_factors मधुमेह का जोखिम किन्हें ज्यादा होता है?
malaria prevention Malaria se bachav kaise karein?
tb transmission टीबी फैलती कैसे है?
dengue transmission டெங்கு எப்படி பரவுகிறது?
malaria symptoms மலேரியாவின் ஆரம்ப அறிகுறிகள் என்ன?
dengue prevention डेंगू से बचाव कैसे करें?
diabetes symptoms Diabetes ke aam lakshan kya hain?
tb symptoms टीबी के सामान्य लक्षण क्या हैं?
dengue symptoms டெங்குவின் பொதுவான அறிகுறிகள் என்ன?
malaria transmission Malaria kaise failta hai?
tb prevention TB se bachne ke liye kya karna chahiye?
dengue risk_factors டெங்குவில் யாருக்கு அதிக அபாயம்?
malaria risk_factors मलेरिया होने का खतरा किसे है?
tb risk_factors TB ka khatra kisko zyada hota hai?
diabetes causes मधुमेह क्यों होता है?
malaria overview மலேரியா பற்றி சொல்லுங்க
dengue management Dengue mein care kaise karein?"""


def run():
    assert os.getenv("BH_LOCAL_TRANSLATION") == "on"
    # Cache the measured translation of the observed raw E5 miss before
    # bringing up E5 again. Avoid competing for scarce CPU RAM.
    cache = Path(".local/vector7.json")
    if not cache.exists():
        q = PROBES.splitlines()[3].split(" ", 2)[2]
        timing = {}
        english = worker.translate(q, language(q), timing)
        worker.close()
        if english:
            cache.write_text(json.dumps([q, english, timing]), encoding="utf8")
    ix = Index()
    ix.runtime = True
    rows = []
    for line in PROBES.splitlines():
        d, s, q = line.split(" ", 2)
        lang = language(q)

        def matched(query):
            hits = ix.search(query, {"stages": {}})
            return any(
                h.chunk.disease == d and h.chunk.section == s and h.score >= 0.76 for h in hits
            )

        topic, section = scope(q.casefold())
        normalized = (
            (roman(q) if lang == "hinglish" else q)
            + " "
            + (topic or "")
            + " "
            + (section or "").replace("_", " ")
        )
        r = converse(q, lambda: ix)
        row = dict(
            query=q,
            language=lang,
            gold=d + "_" + s,
            direct=matched(q),
            normalized=matched(normalized),
            action=r.action,
            scope=scope(q.casefold()),
            route=r.trace.get("retrieval_route"),
            runtime=r.trace.get("translation"),
            served=any(h.chunk.section == s and h.chunk.disease == d for h in r.citations),
        )
        if not row["normalized"] or not row["direct"]:
            t = {}
            if cache.exists() and json.loads(cache.read_bytes())[0] == q:
                _, english, t = json.loads(cache.read_bytes())
            else:
                english = worker.translate(q, lang, t)
            row.update(t)
            if english:
                row.update(
                    translation_text=english,
                    mt_match=matched(english),
                    scope_match=scope(english.casefold()) == (d, s),
                )
        rows.append(row)
        print(len(rows), lang, row["normalized"], row.get("mt_match"), flush=True)
    Path("reports/misses7.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    run()
