"""Frozen challenge evaluation. Choose only on dev and sweep only on calibration."""

import csv
import json
import sys
from pathlib import Path
from eval.paired import metrics, average
from eval.ranking import Ranker
from src.search import Index
from src.conversation import converse
from src.corpus import digest
from src.phrases import claim
from eval.translation import REV

DATA = Path("eval/challenge5.tsv")
REPORT = Path("reports/study5.json")


def evaluate(ids, rows):
    return {m: average([metrics(r[m], g) for r, g in rows]) for m in ids}


def sweep(cal):
    results = []
    for i in range(70, 93, 2):
        cut = i / 100
        match = sum(s >= cut and good for s, good, pos in cal)
        wrong = sum(s >= cut and not good for s, good, pos in cal)
        results.append(
            dict(cut=cut, correct=match, irrelevant=wrong, abstain=len(cal) - match - wrong)
        )
    return results


def run(test=False):
    ix = Index()
    ranker = Ranker(ix)
    ident = digest(DATA.read_bytes().replace(b"\r\n", b"\n"))
    report = (
        json.loads(REPORT.read_text())
        if test
        else dict(split_hash=ident, corpus=len(ranker.docs), base=ix.version, translator=REV)
    )
    assert report["split_hash"] == ident
    rows = []
    cases = []
    cal = []
    reviews = []
    passages = {c.id: c for c in ranker.docs}
    with DATA.open(encoding="utf8") as f:
        for i, x in enumerate(csv.DictReader(f, delimiter="\t"), 1):
            if (x["split"] == "test") != test:
                continue
            q = x["question"]
            prev = None if x["previous"] == "-" else x["previous"]
            gold = set(x["gold"].split(",")) if x["action"] == "answer" else set()
            orders, score = ranker.search(q, prev)
            if x["split"] == "cal":
                cal.append((score, bool(gold.intersection(orders["dense"][:3])), bool(gold)))
                continue
            if gold:
                rows.append((orders, gold))
            r = converse(q, lambda: ix, previous=prev)
            ids = [h.chunk.id for h in r.citations]
            support = {a.rsplit("_", 1)[0] for a in ids}
            exact = all(h.chunk == passages.get(h.chunk.id) for h in r.citations)
            bound = True
            for n, h in enumerate(r.citations, 1):
                text = next(
                    (b["text"] for b in r.blocks if b["source"] == n),
                    r.warning if h.chunk.section == "when_to_seek_help" else r.text,
                )
                bound &= claim(h.chunk, r.lang) in text
                reviews.append(
                    [
                        i,
                        x["split"],
                        q,
                        x["action"],
                        x["gold"],
                        r.action,
                        r.lang,
                        text,
                        h.chunk.id,
                        h.chunk.source_url,
                    ]
                    + [""] * 7
                )
            if not ids:
                reviews.append(
                    [i, x["split"], q, x["action"], x["gold"], r.action, r.lang, r.text, "", ""]
                    + [""] * 7
                )
            cases.append(
                dict(
                    row=i,
                    expected=x["action"],
                    actual=r.action,
                    reason=r.reason,
                    ids=ids,
                    covered=bool(gold and gold <= support),
                    exists=bool(ids and exact),
                    bound=bool(ids and bound),
                    warning=bool(
                        r.warning
                        and any(h.chunk.section == "when_to_seek_help" for h in r.citations)
                    ),
                    top3={k: v[:3] for k, v in orders.items()} if gold else {},
                )
            )
    scores = evaluate(rows[0][0], rows)
    split = "test" if test else "dev"
    answers = [c for c in cases if c["actual"] == "answer"]
    report[split] = dict(
        n=len(cases),
        positives=len(rows),
        scores=scores,
        agreement=sum(x["expected"] == x["actual"] for x in cases),
        coverage=sum(x["covered"] for x in cases),
        answers=len(answers),
        checks={k: sum(x[k] for x in answers) for k in ("exists", "bound", "warning")},
        human=None,
        rows=cases,
    )
    if not test:
        report["selected"] = max(scores, key=lambda m: (scores[m]["r3"], scores[m]["mrr3"]))
        report["calibration"] = sweep(cal)
        report["calibration_n"] = len(cal)
        report["calibration_positive"] = sum(pos for _, _, pos in cal)
        report["candidate"] = max(
            report["calibration"],
            key=lambda x: (x["correct"] - x["irrelevant"], x["correct"], -abs(x["cut"] - 0.76)),
        )
    print(
        split,
        report["selected"],
        {k: v["r3"] for k, v in scores.items()},
        report["candidate"],
        report[split]["agreement"],
        report[split]["checks"],
    )
    with Path(f".local/review5-{split}.csv").open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "row split query expected annotated_sections actual language claim id url reviewer relevance support unsupported omission translation warning".split()
        )
        w.writerows(reviews)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    run("--test" in sys.argv)
