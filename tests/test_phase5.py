import csv
from pathlib import Path
from eval.ranking import lexical
from src.conversation import converse
from test_education import Stub


class DevelopmentIndex(Stub):
    def search(self, q, trace):
        return self.focused([("tb", "risk_factors")], trace)[0]


def test_development_and_grouping():
    groups = {}
    with Path("eval/challenge5.tsv").open(encoding="utf8") as f:
        for x in csv.DictReader(f, delimiter="\t"):
            assert groups.setdefault(x["group"], x["split"]) == x["split"]
            if x["split"] != "dev":
                continue
            r = converse(
                x["question"],
                DevelopmentIndex,
                previous=None if x["previous"] == "-" else x["previous"],
            )
            assert r.action == x["action"], x["group"]
            if r.action == "answer":
                assert set(x["gold"].split(",")) <= {
                    h.chunk.disease + "_" + h.chunk.section for h in r.citations
                }
                assert r.warning


def test_lexical_no_spurious_match():
    assert list(lexical(["test", "test two"], "xy")) == [0, 0]
    assert lexical(["lungs", "symptoms two"], "LUNGS")[0] > 0
