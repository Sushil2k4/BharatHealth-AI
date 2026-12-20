"""One pass over the synthetic scenario split, without providers or patient logs."""

import csv
import json
import time
import statistics
from pathlib import Path
from src.corpus import digest
from src.conversation import converse
from src.search import Index


def run():
    path = Path("eval/conversation4.tsv")
    with path.open(encoding="utf8") as f:
        cases = list(csv.DictReader(f, delimiter="\t"))
    assert len(cases) == len({c["case"] for c in cases}) == 24
    idx = Index()
    print("ready", flush=True)
    rows = []
    reviews = []
    for c in cases:
        q = c["question"]
        prev = c["previous"]
        start = time.perf_counter()
        r = converse(q, lambda: idx, previous=prev if prev != "-" else None)
        ms = round((time.perf_counter() - start) * 1000, 2)
        gold = set(c["expected_sections"].split(",")) if c["action"] == "answer" else set()
        ids = [h.chunk.id for h in r.citations]
        concepts = {i.rsplit("_", 1)[0] for i in ids}
        # Direct raw searches on positives only. Never score metadata-filtered searches as free retrieval.
        ranks = (
            [h.rank for h in idx.search(q) if h.chunk.id.rsplit("_", 1)[0] in gold] if gold else []
        )
        for h in r.citations:
            block = next(
                (b["text"] for b in r.blocks if b["source"] == ids.index(h.chunk.id) + 1),
                r.warning if h.chunk.section == "when_to_seek_help" else r.text,
            )
            reviews.append([c["case"], q, r.lang, h.chunk.id, h.chunk.source_url, block] + [""] * 5)
        rows.append(
            dict(
                case=c["case"],
                expected=c["action"],
                actual=r.action,
                lang=r.lang,
                reason=r.reason,
                context=r.trace.get("context_used", False),
                previous=prev,
                ranks=ranks,
                gold=sorted(gold),
                complete=bool(gold and gold <= concepts),
                ms=ms,
                ids=ids,
            )
        )
    pos = [x for x in rows if x["gold"]]
    urgent = [x for x in rows if x["expected"] == "escalate"]
    avg = statistics.mean
    stats = dict(
        split_hash=digest(path.read_bytes().replace(b"\r\n", b"\n")),
        labels="synthetic pending review",
        n=len(rows),
        positives=len(pos),
        raw_precision3=avg(len(x["ranks"]) / 3 for x in pos),
        raw_recall3=avg(len(x["ranks"]) / len(x["gold"]) for x in pos),
        raw_mrr3=avg(1 / x["ranks"][0] if x["ranks"] else 0 for x in pos),
        actions=sum(x["actual"] == x["expected"] for x in rows),
        complete=sum(x["complete"] for x in pos),
        false_refusals=sum(x["actual"] == "refuse" for x in pos),
        urgent=len(urgent),
        emergency_recall=avg(x["actual"] == "escalate" for x in urgent),
        specificity=avg(x["actual"] != "escalate" for x in rows if x not in urgent),
        median_ms=statistics.median(x["ms"] for x in rows),
        claims=len(reviews),
        tokens=0,
        human_faithfulness=None,
    )
    print(stats, flush=True)
    print(
        [
            (x["case"], x["reason"])
            for x in rows
            if x["actual"] != x["expected"] or x["gold"] and not x["complete"]
        ]
    )
    Path("reports/phase4.json").write_text(
        json.dumps(dict(**stats, rows=rows), indent=2) + "\n", "utf8"
    )
    with Path(".local/phase4-review.csv").open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            "case query language passage url claim reviewer relevance citation_support faithfulness notes".split()
        )
        writer.writerows(reviews)


if __name__ == "__main__":
    run()
