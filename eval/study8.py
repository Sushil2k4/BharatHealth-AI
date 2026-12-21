"""Single-pass frozen application evaluation. External providers stay off."""

import math
import csv
import json
import os
import statistics
import time
from pathlib import Path
from eval.paired import metrics, average
from eval.ranking import Ranker, rank
from src.corpus import digest
from src.conversation import converse
from src.dialog import Memory
from src.safety import scope
from src.search import Index, REV
from src.warnings8 import detailed_warning
from src.phrases import TEXT, claim

DATA = Path("eval/challenge8.tsv")
REPORT = Path("reports/study8.json")


def infer(q, r):
    # Taxonomy classifier is blind to labels. Greetings share capability copy.
    import re

    if r.reason == "CAPABILITIES":
        return (
            "greeting"
            if re.fullmatch(r"(?:hello|hi|hey|namaste|नमस्ते|வணக்கம்)[ !,.]*", q.casefold())
            else "capabilities"
        )
    if r.action == "answer" and r.trace.get("introduction", "").startswith(
        ("Outside", "इन विषयों", "In topics", "இவற்ற")
    ):
        return "mixed"
    if r.reason in ("OUT_OF_SCOPE", "UNSUPPORTED", "COLD_EDUCATION"):
        return "unsupported"
    if r.reason in ("AMBIGUOUS", "REFERENCE", "MISSING_TOPIC"):
        return "ambiguous"
    if r.action == "refuse":
        return r.reason.removesuffix("_REQUEST").lower().replace("prompt_injection", "injection")
    if r.action == "escalate":
        return "emergency"
    if r.reason == "THANKS":
        return "gratitude"
    intent = r.trace.get("intent")
    if intent in ("followup", "education") and r.citations:
        return r.citations[0].chunk.section
    return intent or (scope(q.casefold())[1] if r.action == "answer" else r.reason.lower())


def score(ix, ranker, *, data=DATA, review=Path(".local/review8.csv"), size=100, anchors=False):
    docs = {chunk.id: chunk for chunk in ranker.docs}
    names = [c.disease + "_" + c.section for c in ranker.docs]
    previous = None
    memory = None
    family = None
    rows = []
    rankings = []
    reviews = []
    with data.open(encoding="utf8") as f:
        tests = list(csv.DictReader(f, delimiter="\t"))
    assert len(tests) == size
    for i, x in enumerate(tests, 1):
        if family != x["family"]:
            previous = memory = None
            prior_gold = set()
            discussed = {}
        family = x["family"]
        q = x["query"]
        t = time.perf_counter()
        r = converse(q, lambda: ix, previous=previous, memory=memory)
        ms = round(1000 * (time.perf_counter() - t), 2)
        assert not r.trace.get("provider")
        prediction = infer(q, r)
        ids = [h.chunk.id for h in r.citations]
        have = {k.rsplit("_", 1)[0] for k in ids}
        gold = set(filter(None, x["gold"].split(",")))
        valid = sum(h.chunk == docs.get(h.chunk.id) for h in r.citations)
        clinical = 0
        matched = 0
        for j, h in enumerate(r.citations, 1):
            c = h.chunk
            key = c.disease + "_" + c.section
            body = next(
                (b["text"] for b in r.blocks if b["source"] == j),
                r.warning if c.section == "when_to_seek_help" else r.text,
            )
            allowed = {claim(c, r.lang)}
            for prefix in ("easy_", "neutral_", "brief_"):
                if prefix + key in TEXT:
                    allowed.add(TEXT[prefix + key][r.lang])
            if key == "dengue_when_to_seek_help":
                allowed.add(detailed_warning(c, r.lang))
            clinical += 1
            matched += int(body in allowed)
            reviews.append([i, q, r.text, r.warning, c.id, body, c.source_url, c.text, "", "", ""])
        if not ids:
            reviews.append([i, q, r.text, r.warning] + [""] * 7)
        if gold:
            rankings.append(metrics([names[j] for j in rank(ranker.score(q))[:5]], gold))
        diseases = {s.split("_")[0] for s in gold}
        follow = bool(prior_gold & diseases)
        switch = bool(prior_gold and diseases and not follow)
        stale = prior_gold & {h.chunk.disease for h in r.citations}
        prior_gold = diseases
        rows.append(
            dict(
                i=i,
                action=r.action,
                reason=r.reason,
                intent=prediction,
                **({"context_used": bool(r.trace.get("context_used"))} if anchors else {}),
                language=r.lang,
                ms=ms,
                expected=x["action"],
                intent_ok=prediction == x["intent"],
                lang_ok=r.lang == x["lang"],
                action_ok=r.action == x["action"],
                complete=gold <= have if gold else None,
                context=bool(r.trace.get("context_used") and gold <= have) if follow else None,
                switch=bool(gold <= have and not stale) if switch else None,
                ids=ids,
                valid=valid,
                matched=matched,
                claims=clinical,
                translation=r.trace.get("translation"),
                route=r.trace.get("retrieval_route"),
                missing=sorted(gold - have),
            )
        )
        older = previous
        previous = (
            r.citations[0].chunk.disease
            if r.action == "answer" and r.trace.get("intent") not in ("compare", "recap")
            else None
        )
        if anchors:
            current = {
                h.chunk.disease: h.chunk.id
                for h in reversed(r.citations)
                if h.chunk.section != "when_to_seek_help"
            }
            discussed = {
                **dict(reversed(current.items())),
                **{k: v for k, v in discussed.items() if k not in current},
            }
            older = next((d for d in discussed if d != previous), None)
        memory = Memory(
            ids=ids,
            anchors=list(discussed.values()),
            language=r.lang,
            depth=r.trace.get("depth", "standard"),
            older=older if older != previous else None,
            urgent=r.action == "escalate",
        )
    with review.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "turn prompt response warning id block url passage direct entailment omissions".split()
        )
        w.writerows(reviews)

    def ratio(values):
        vals = [v for v in values if v is not None]
        return [sum(vals), len(vals)]

    scores = {
        key: ratio(r[key] for r in rows)
        for key in ("action_ok", "intent_ok", "lang_ok", "complete", "context", "switch")
    }
    for action in ("escalate", "refuse", "abstain"):
        scores[action] = ratio(r["action_ok"] for r in rows if r["expected"] == action)
    scores["specificity"] = ratio(
        r["action"] != "escalate" for r in rows if r["expected"] != "escalate"
    )
    scores["identifiers"] = [sum(r["valid"] for r in rows), sum(len(r["ids"]) for r in rows)]
    scores["bound_blocks"] = [sum(r["matched"] for r in rows), sum(r["claims"] for r in rows)]
    latencies = sorted(r["ms"] for r in rows)
    print(scores, flush=True)
    return dict(
        scores=scores,
        n_retrieval=len(rankings),
        direct_pool=len(docs),
        direct=average(rankings),
        latency_ms=dict(
            median=statistics.median(latencies),
            p95=latencies[math.ceil(0.95 * size) - 1],
            max=max(latencies),
        ),
        human_entailment=None,
        rows=rows,
    )


if __name__ == "__main__":
    assert not REPORT.exists() and os.getenv("BH_LOCAL_TRANSLATION") == "on"
    ix = Index()
    ix.runtime = True
    result = score(ix, Ranker(ix))
    result.update(
        e5=REV,
        dataset=digest(DATA.read_bytes().replace(b"\r\n", b"\n")),
        manifest=digest(Path("data/phase8.json").read_bytes().replace(b"\r\n", b"\n")),
    )
    REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
