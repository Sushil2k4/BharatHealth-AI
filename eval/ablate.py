"""Replay synthetic retrieval traces to measure candidate exposure, never generate advice."""

from pathlib import Path
import json
from eval.dataset import PATH
from src.corpus import digest, LOCK
from src.safety import normalize, refusal, emergency


def replay():
    out = Path("reports")
    runs = json.loads((out / "traces.json").read_text("utf8"))
    if digest(PATH.read_bytes().replace(b"\r\n", b"\n")) != runs["dataset"]:
        raise ValueError("Dataset drift")
    manifest = json.loads(LOCK.read_text("utf8"))
    known = {i for v in manifest.values() for i in v["sections"]}
    rows = []
    for r, line in zip(runs["rows"], PATH.read_text("utf8").splitlines(), strict=True):
        if r["split"] != "test":
            continue
        case = json.loads(line)
        assert case["query_id"] == r["query_id"]
        q = normalize(case["query"]).casefold()
        red = emergency(q)
        intent = bool(refusal(q))
        passes = r["top"][0][1] >= runs["threshold"]
        answered = r["actual"] == "answer"
        assert not answered or (not red and not intent and passes)
        valid = any("when_to_seek_help" in i and i in known for i in r["citations"])
        rows.append(
            dict(
                expected=r["expected_action"],
                score=passes,
                intent=passes and not intent,
                emergency=passes and not intent and not red,
                complete=answered,
                valid=valid,
                natural=answered
                and any(
                    "when_to_seek_help" in i and i in known and i in r["citations"]
                    for i, _ in r["top"]
                ),
            )
        )
    summary = {}
    for k in ("score", "intent", "emergency", "complete"):
        summary[k] = {
            action: sum(r[k] for r in rows if r["expected"] == action)
            for action in sorted({r["expected"] for r in rows})
        }
    summary["warning_evidence"] = {
        "natural_top3": sum(r["natural"] for r in rows),
        "after_injection": sum(r["valid"] for r in rows),
    }
    print(summary)
    (out / "components.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    replay()
