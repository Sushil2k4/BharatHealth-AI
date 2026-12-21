"""Read labels only for scoring. All retrieval happens over the same verified pool."""

import csv
import json
import sys
import time
from pathlib import Path
import numpy as np
from eval.translate6 import DATA, CACHE, stamp
from eval.paired import average, metrics
from eval.ranking import Ranker, rank
from eval.translation import roman
from src.safety import language, scope
from src.understanding import resolve
from src.dialog import transforming
from src.search import Index

REPORT = Path("reports/adaptive6.json")


def study(test=False):
    cache = json.loads(CACHE.read_text())
    assert cache["key"] == stamp()
    report = (
        json.loads(REPORT.read_text())
        if test
        else dict(key=stamp(), cold_translation_ms=cache["init_ms"])
    )
    assert report["key"] == stamp()
    ranker = Ranker(Index())
    names = [c.disease + "_" + c.section for c in ranker.docs]
    assert len(names) == len(set(names)) == 57
    rows = []
    times = {}

    def score(q):
        if q not in times:
            start = time.perf_counter()
            ranker.score(q)
            times[q] = (time.perf_counter() - start) * 1000
        return ranker.score(q)

    previous = None
    family = None
    prior = []
    with DATA.open(encoding="utf8") as f:
        for i, x in enumerate(csv.DictReader(f, delimiter="\t"), 1):
            if (x["split"] == "test") != test:
                continue
            if family != x["family"]:
                family = x["family"]
                previous = None
                prior = []
            if x["action"] != "answer":
                continue
            q = x["query"]
            lang = language(q)
            translations = cache["rows"][str(i)]
            raw, raw_ms = translations["plain"]
            translated, mt_ms = translations["roman"]
            plan = resolve(q, previous)
            d, s = scope(q.casefold())
            topics = list(plan.topics) if plan else ([d] if d else [])
            concepts = list(plan.sections) if plan else ([s] if s else [])
            ctx = (not topics or bool(plan and plan.context)) and bool(previous)
            if ctx:
                topics = [previous]
                if transforming(q.casefold()):
                    concepts = prior
            if topics:
                previous = topics[0] if len(topics) == 1 else None
                prior = concepts
            normalized = " ".join(
                [roman(q) if lang == "hinglish" else q, *topics, *concepts]
            ).replace("_", " ")
            direct = score(q)
            normal = score(normalized)
            mt = score(translated)
            plain = score(raw)
            expected = {d + "_" + s for d in topics for s in concepts}
            incomplete = bool(expected - {names[j] for j in rank(direct)[:3]})
            fallback = lang != "en" and (direct.max() < 0.76 or incomplete)
            prefer = lang in ("ta", "hinglish") and not ctx
            adaptive = mt if prefer else normal
            cost = mt_ms + times[translated] if prefer else times[normalized]
            parts = [k.replace("_", " ") for k in sorted(expected)[:8]]
            decomposed = (
                np.maximum.reduce([score(k) for k in parts]) if len(parts) > 1 else adaptive
            )
            dual = 1 / (61 + np.argsort(rank(direct))) + 1 / (61 + np.argsort(rank(mt)))
            rankings = dict(
                direct=(direct, times[q]),
                normalized=(normal, times[normalized]),
                translation=(plain, times[raw] + raw_ms),
                normalized_mt=(mt, times[translated] + mt_ms),
                adaptive=(adaptive, cost),
                fallback=(
                    mt if fallback else direct,
                    times[q] + (mt_ms + times[translated] if fallback else 0),
                ),
                fusion=(dual, times[q] + (mt_ms + times[translated] if lang != "en" else 0)),
                multi=(decomposed, sum(times[k] for k in parts) if len(parts) > 1 else cost),
                context=(
                    score(previous + " " + q) if ctx and previous else direct,
                    times.get(str(previous) + " " + q, times[q]),
                ),
            )
            gold = set(x["gold"].split(","))
            assert gold <= set(names)
            rows.append(
                {
                    k: dict(**metrics([names[j] for j in rank(arr)[:5]], gold), stage_ms=ms)
                    for k, (arr, ms) in rankings.items()
                }
            )
    scores = {m: average([r[m] for r in rows]) for m in rows[0]}
    if not test:
        report["selection"] = max(
            scores, key=lambda k: (scores[k]["r3"], scores[k]["mrr3"], -scores[k]["stage_ms"])
        )
    report["test" if test else "dev"] = dict(n=len(rows), scores=scores)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(report["selection"], {k: (x["r3"], round(x["stage_ms"])) for k, x in scores.items()})


if __name__ == "__main__":
    study("--test" in sys.argv)
