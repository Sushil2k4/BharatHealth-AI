"""Validate synthetic browser captures locally without exporting transcript text."""

import json
from pathlib import Path
from statistics import median
from src.corpus import load
from src.supplement import load_extra


def check(name):
    turns = json.loads((Path(".local/r3") / name / "trace.json").read_text())
    ids = {c.id for c in [*load(), *load_extra()]}
    assert [q["text"] for _, q, _ in turns] == Path("eval/turns10r3.txt").read_text(
        "utf8"
    ).splitlines()
    out = []
    for n, (ms, q, r) in enumerate(turns, 1):
        trace = r["trace"]
        assert not q["external"] and not trace.get("provider")
        keys = [c["id"] for c in r["citations"]]
        assert len(keys) == len(set(keys)) and set(keys) <= ids
        for block in r["blocks"]:
            assert 0 < block["source"] <= len(keys)
            c = r["citations"][block["source"] - 1]["chunk"]
            assert (block["disease"], block["section"]) == (c["disease"], c["section"])
        out.append(
            dict(
                turn=n,
                action=r["action"],
                reason=r["reason"],
                intent=trace.get("intent"),
                language=r["language"],
                context=trace.get("context_used", False),
                eligible=trace.get("eligibility"),
                mode=r["mode"],
                ids=keys,
                browser_ms=ms,
                server_ms=trace.get("total_ms"),
            )
        )
    if name != "before":
        assert (
            [x["action"] for x in out]
            == "clarify answer answer answer clarify answer answer answer answer clarify answer answer answer answer answer refuse clarify escalate".split()
        )
        assert turns[6][2]["text"].startswith("Malaria.")
        assert [b["disease"] for b in turns[7][2]["blocks"] if b["section"] == "prevention"] == [
            "dengue",
            "malaria",
        ]
        assert out[7]["ids"] == out[8]["ids"] and len(out[7]["ids"]) == 4
        assert [x["language"] for x in out[10:14]] == ["hi", "hi", "ta", "en"]
        assert out[10]["ids"] == out[11]["ids"] == out[12]["ids"] == out[13]["ids"]
        assert len(out[13]["ids"]) == 3 and "112" in turns[-1][2]["text"]
    print(
        name,
        len(turns),
        median(row["browser_ms"] for row in out),
        sum(len(row["ids"]) for row in out),
    )
    return out


if __name__ == "__main__":
    report = {k: check(k) for k in ("before", "after", "warm")}
    path = Path(".local/r3/results.json")
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
