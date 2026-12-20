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


def review_claims():
    """Local-only sheet of localized statements for independent review."""
    from src.corpus import load
    from src.phrases import claim, phrase
    from src.safety import LANGS

    rows = []
    for c in load():
        for lang in LANGS:
            facts = [("summary", claim(c, lang))]
            if c.disease == "dengue" and c.section == "symptoms":
                facts.append(("duration", phrase("duration", lang)))
            for kind, text in facts:
                rows.append(
                    [c.id, c.source_url, c.page or "", c.disease, c.section, lang, kind, text]
                    + [""] * 7
                )
    out = Path(".local/claim-review.csv")
    out.parent.mkdir(exist_ok=True)
    with out.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "passage",
                "url",
                "page",
                "condition",
                "section",
                "language",
                "kind",
                "statement",
                "reviewer_code",
                "citation_correct",
                "entailed",
                "qualifiers_preserved",
                "important_omissions",
                "language_quality",
                "notes",
            ]
        )
        writer.writerows(rows)
    print(len(rows), "statements awaiting review")

    import sys

    Path("reports/audit.json").write_text(json.dumps(audit(), indent=2) + "\n")
    if "--claims" in sys.argv:
        review_claims()
    if "--review" in sys.argv:
        review()
