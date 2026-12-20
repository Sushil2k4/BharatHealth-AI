import json
from collections import Counter
from eval.dataset import PATH
from eval.report import retrieval, curve
from src.corpus import LOCK
from src.phrases import TEXT


def test_release():
    rows = [json.loads(line) for line in PATH.read_text("utf8").splitlines()]
    lock = json.loads(LOCK.read_text("utf8"))
    ids = {i for s in lock.values() for i in s["sections"]}
    assert len(ids) == 43
    assert all(i.rsplit("_", 1)[0] in TEXT for i in ids)
    assert Counter(r["language"] for r in rows if r["category"] == "in_scope") == dict(
        en=40, hi=20, hinglish=20, ta=40
    )
    assert len(rows) == 150
    for r in rows:
        if r["expected_action"] == "answer":
            assert r["relevant_chunk_ids"][0] in ids
    assert {r["group"] for r in rows if r["split"] == "dev"}.isdisjoint(
        {r["group"] for r in rows if r["split"] == "test"}
    )


def test_metrics():
    rows = [
        dict(
            expected_action="answer",
            actual="answer",
            relevant_chunk_ids=["b"],
            top=[("a", 0.8), ("b", 0.7), ("c", 0.5)],
        )
    ]
    assert retrieval(rows)["mrr3"] == 0.5
    assert curve(rows, 0.81)["fn"] == 1
