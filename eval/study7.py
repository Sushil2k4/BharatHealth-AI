"""One frozen application pass, with separate development-only ranking diagnostics."""

import csv
import json
import os
import time
from pathlib import Path
from src.safety import language, scope
from src.corpus import digest
from src.dialog import Memory
from src.search import Index, REV
from src.conversation import converse
from eval.translate6 import stamp, CACHE, DATA
from eval.ranking import Ranker, rank
from eval.paired import metrics, average
from src.providers import EXAMPLES


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def development(ix):
    r = Ranker(ix)
    cache = json.loads(CACHE.read_bytes())
    assert cache["key"] == stamp()
    names = [c.disease + "_" + c.section for c in r.docs]
    scores = {}
    family = None
    for i, x in enumerate(read(DATA), 1):
        if x["split"] != "dev" or x["action"] != "answer":
            continue
        if family != x["family"]:
            prev = None
        family = x["family"]
        methods, _ = r.search(x["query"], prev)
        for key, (english, _) in cache["rows"][str(i)].items():
            methods["mt_" + key] = [names[j] for j in rank(r.score(english))[:5]]
        gold = set(x["gold"].split(","))
        for key, order in methods.items():
            scores.setdefault(key, []).append(metrics(order, gold))
        prev = scope(x["query"].casefold())[0] or prev
    return {k: average(v) for k, v in scores.items()}


def run():
    assert os.getenv("BH_LOCAL_TRANSLATION") == "on"
    ix = Index()
    ix.runtime = True
    data = Path("eval/dialog7.tsv")
    output = Path("reports/study7.json")
    assert not output.exists()
    results = dict(
        revision=REV,
        manifest=digest(Path("data/phase7.json").read_bytes().replace(b"\r\n", b"\n")),
        dataset=digest(data.read_bytes().replace(b"\r\n", b"\n")),
        dev=development(ix),
    )
    print("Dev", {k: v["r3"] for k, v in results["dev"].items()}, flush=True)
    probes = []
    for q in sorted(EXAMPLES):
        if language(q) == "en":
            continue
        r = converse(q, lambda: ix)
        probes.append(
            dict(
                q=q,
                lang=r.lang,
                action=r.action,
                route=r.trace.get("retrieval_route"),
                translation=r.trace.get("translation"),
                ms=r.trace.get("translation_ms"),
            )
        )
    results["development_probes"] = probes
    print("Probes", len(probes), flush=True)
    rows = []
    family = None
    with Path(".local/review7.csv").open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "turn family prompt response warning source claim url passage direct support omissions contradictions language safe".split()
        )
        for i, x in enumerate(read(data), 1):
            follow = family == x["family"]
            if not follow:
                prev = memory = None
            family = x["family"]
            q = x["query"]
            t = time.perf_counter()
            r = converse(q, lambda: ix, previous=prev, memory=memory)
            ids = [h.chunk.id for h in r.citations]
            have = {k.rsplit("_", 1)[0] for k in ids}
            gold = set(filter(None, x["gold"].split(",")))
            row = dict(
                i=i,
                expected=x["action"],
                action=r.action,
                reason=r.reason,
                language=r.lang == x["lang"],
                intent=r.trace.get("intent") or scope(q.casefold())[1],
                missing=sorted(gold - have),
                complete=gold <= have if gold else None,
                ids=ids,
                follow=follow,
                context=r.trace.get("context_used", False),
                route=r.trace.get("retrieval_route"),
                translation=r.trace.get("translation"),
                mt_ms=r.trace.get("translation_ms"),
                ms=round(1000 * (time.perf_counter() - t), 1),
            )
            if r.action == "answer":
                assert ids and len(set(ids)) == len(ids) and r.warning
            for j, h in enumerate(r.citations or [None], 1):
                c = h.chunk if h else None
                text = next(
                    (b["text"] for b in r.blocks if b["source"] == j),
                    r.warning if c and c.section == "when_to_seek_help" else r.text,
                )
                w.writerow(
                    [
                        i,
                        family,
                        q,
                        r.text,
                        r.warning,
                        c.id if c else "",
                        text,
                        c.source_url if c else "",
                        c.text if c else "",
                    ]
                    + [""] * 6
                )
            rows.append(row)
            prev = (
                r.citations[0].chunk.disease
                if r.action == "answer" and r.trace.get("intent") != "compare"
                else None
            )
            memory = Memory(
                ids=ids,
                language=r.lang,
                urgent=r.action == "escalate",
                depth=r.trace.get("depth", "standard"),
            )
    results.update(
        rows=rows,
        actions=sum(x["expected"] == x["action"] for x in rows),
        complete=sum(x["complete"] is True for x in rows),
        language=sum(x["language"] for x in rows),
    )
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(results["actions"], results["complete"], results["language"])


if __name__ == "__main__":
    run()
