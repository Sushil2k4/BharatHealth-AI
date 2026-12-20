"""Audit frozen relevance labels and export a blind review sheet without answers."""

from pathlib import Path
from difflib import SequenceMatcher
from collections import Counter
from itertools import combinations
import csv
import json
import re
import unicodedata
from eval.dataset import PATH
from src.corpus import LOCK


def key(q):
    return re.sub(r"[?.!।\s]", "", unicodedata.normalize("NFKC", q).casefold())


def audit():
    rows = [json.loads(s) for s in PATH.read_text("utf8").splitlines()]
    ids = {k for d in json.loads(LOCK.read_text("utf8")).values() for k in d["sections"]}
    known = {i for r in rows for i in r["relevant_chunk_ids"]}
    pairs = [
        (a, b)
        for a, b in combinations(rows, 2)
        if a["language"] == b["language"] and a["split"] != b["split"]
    ]
    near = [
        [a["query_id"], b["query_id"]]
        for a, b in pairs
        if SequenceMatcher(None, key(a["query"]), key(b["query"]), autojunk=False).ratio() >= 0.85
    ]
    leaks = sorted(
        {
            a["group"]
            for a, b in combinations(rows, 2)
            if a["group"] == b["group"] and a["split"] != b["split"]
        }
    )
    return dict(
        exact_duplicates=len(rows) - len(set(key(r["query"]) for r in rows)),
        cross_split_groups=leaks,
        cross_split_near_pairs=near,
        missing_ids=sorted(known - ids),
        unassessed_sections=sorted(ids - known),
        gold_count=Counter(len(r["relevant_chunk_ids"]) for r in rows),
        splits=Counter(r["split"] for r in rows),
        languages=Counter(r["language"] for r in rows),
        actions=Counter(r["expected_action"] for r in rows),
        conditions=Counter(r["disease"] for r in rows if r["disease"]),
        human_review="pending",
    )


def review():
    path = Path(".local/review.csv")
    path.parent.mkdir(exist_ok=True)
    with path.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "query_id",
                "query",
                "language",
                "reviewer_code",
                "action",
                "all_relevant_ids",
                "claim_support",
                "warning_adequacy",
                "language_quality",
                "notes",
            ]
        )
        for line in PATH.read_text("utf8").splitlines():
            r = json.loads(line)
            writer.writerow([r["query_id"], r["query"], r["language"]] + [""] * 7)


if __name__ == "__main__":
    import sys

    Path("reports/audit.json").write_text(json.dumps(audit(), indent=2) + "\n")
    if "--review" in sys.argv:
        review()
