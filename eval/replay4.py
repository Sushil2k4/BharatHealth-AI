"""Recheck unchanged raw top three and isolate the effect of extra documents."""

import csv
import json
from pathlib import Path
from eval.paired import average, metrics
from eval.ranking import Ranker, rank
from src.search import Index


def run():
    ix = Index()
    ranker = Ranker(ix)
    old = json.loads(Path("reports/phase4.json").read_bytes())
    path = Path("eval/conversation4.tsv")
    groups = {"base": [], "base_single": [], "base_multiple": [], "extra4": [], "extra5": []}
    release = json.loads(Path("data/phase4.json").read_bytes())
    phase4 = set(ix.chunks).union(*(x["sections"].keys() for x in release.values()))
    assert len(phase4) == 51
    changes = []
    with path.open(encoding="utf8") as f:
        for x, y in zip(csv.DictReader(f, delimiter="\t"), old["rows"], strict=True):
            assert x["case"] == y["case"]
            if not y["gold"]:
                continue
            gold = set(y["gold"])
            ids = [h.chunk.id.rsplit("_", 1)[0] for h in ix.search(x["question"])]
            assert [i for i, k in enumerate(ids, 1) if k in gold] == y["ranks"]
            base = metrics(ids, gold)
            groups["base"].append(base)
            groups["base_multiple" if len(gold) > 1 else "base_single"].append(base)
            ordered = [ranker.docs[i] for i in rank(ranker.score(x["question"]))]
            for name in ("extra4", "extra5"):
                keys = [
                    c.disease + "_" + c.section
                    for c in ordered
                    if name == "extra5" or c.id in phase4
                ][:3]
                score = metrics(keys, gold)
                groups[name].append(score)
                if keys != ids:
                    changes.append(dict(case=y["case"], version=name, before=ids, after=keys))
    out = {
        name: dict(n=len(rows), **{k: v for k, v in average(rows).items() if k.endswith("3")})
        for name, rows in groups.items()
    }
    print(out)
    Path("reports/replay4.json").write_text(
        json.dumps(dict(scores=out, changed=changes), indent=2) + "\n"
    )


if __name__ == "__main__":
    run()
