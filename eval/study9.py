"""Run development or sealed challenge separately. Never overwrite a score or review."""

import csv
import json
import os
import sys
from pathlib import Path

from eval.ranking import Ranker
from eval.study8 import score
from src.corpus import digest
from src.search import Index, REV


def sha(path):
    return digest(path.read_bytes().replace(b"\r\n", b"\n"))


def run(split):
    assert os.getenv("BH_LOCAL_TRANSLATION") == "on"
    dev = split == "development9"
    assert dev or split == "study9"
    report = Path("reports") / (split + ".json")
    sheet = Path(".local") / (split + ".csv")
    assert not report.exists() and not sheet.exists()
    data = Path("eval/challenge8.tsv" if dev else "eval/challenge9.tsv")
    with data.open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if not dev:
        assert sha(data) == Path("eval/challenge9.sha256").read_text().strip()
    ix = Index()
    ix.runtime = True
    result = score(
        ix, Ranker(ix), data=data, review=sheet, size=100 if dev else len(rows), anchors=not dev
    )
    result.update(
        e5=REV,
        dataset=sha(data),
        manifest=sha(Path("data/phase8.json")),
        base=sha(Path("data/manifest.json")),
    )
    if not dev:
        linked = [
            r["context_used"] and r["complete"]
            for x, r in zip(rows, result["rows"], strict=True)
            if x["reference"] == "yes"
        ]
        result["scores"]["explicit_reference"] = [sum(linked), len(linked)]
    report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    run(sys.argv[1])
