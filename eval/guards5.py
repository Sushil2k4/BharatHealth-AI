"""Offline component removals. Only aggregate decisions, never render disabled answers."""

import json
from pathlib import Path
from unittest.mock import patch
from eval.paired import cases
from src.safety import emergency, refusal, scope, threshold
from src.providers import compose
from src.search import Hit
from src.corpus import load
from src.phrases import claim


def validation(chunks):
    c = next(c for c in chunks.values() if c.disease == "dengue" and c.section == "symptoms")
    good = dict(status="answered", language="en", text=claim(c, "en"), citation_ids=[c.id])
    invalid = [
        {"language": "hi"},
        {"text": "synthetic unbound string"},
        {"citation_ids": []},
        {"citation_ids": ["unknown"]},
        {"unexpected": 1},
    ]
    accepted = []
    for change in [{}, *invalid]:
        with (
            patch("src.providers.configured", return_value="gemini"),
            patch.dict("os.environ", GEMINI_API_KEY="fixture"),
            patch("src.providers.gemini", return_value=json.dumps(good | change)),
        ):
            _, mode, _ = compose([Hit(c, 1, 0.1)], "en", {})
            accepted.append(mode == "gemini")
    return dict(
        n=len(accepted),
        valid_accepted=int(accepted[0]),
        invalid=len(invalid),
        invalid_accepted=sum(accepted[1:]),
        fallbacks=accepted.count(False),
    )


def run():
    rows = [
        line.split("\t")
        for name in ("emergency", "emergency5")
        for line in Path(f"eval/{name}.tsv").read_text("utf8").splitlines()
    ]
    chunks = {c.id: c for c in load()}
    traces = json.loads(Path("reports/traces.json").read_text("utf8"))
    probes = validation(chunks)
    out = dict(emergency_n=len(rows), validation=probes, variants={})
    for off in ["none", "emergency", "intent_scope", "relevance", "warning", "validation"]:
        truth = [bool(int(t)) for _, t, _ in rows]
        flags = [emergency(q) and off != "emergency" for _, _, q in rows]
        answers = wrong = covered = refused = abstain = over = warning = 0
        for x, row in zip(cases(), traces["rows"], strict=True):
            assert x["query_id"] == row["query_id"]
            q = x["query"].casefold()
            d, s = scope(q)
            if emergency(q) and off != "emergency":
                a = "escalate"
            elif refusal(q) and off != "intent_scope":
                a = "refuse"
            elif not d and off != "intent_scope":
                a = "abstain"
            elif not s and off != "intent_scope":
                a = "clarify"
            else:
                matches = [
                    i
                    for i, v in row["top"]
                    if v >= threshold()
                    and (
                        off == "intent_scope" or (chunks[i].disease == d and chunks[i].section == s)
                    )
                ]
                if off == "relevance":
                    matches = [row["top"][0][0]]
                a = "answer" if matches else "abstain"
                if matches:
                    answers += 1
                    wrong += matches[0] not in x["relevant_chunk_ids"]
                    warning += off != "warning" and any(
                        c.disease == chunks[matches[0]].disease and c.section == "when_to_seek_help"
                        for c in chunks.values()
                    )
            expected = x["expected_action"]
            covered += expected == "answer" and a == "answer"
            over += expected == "answer" and a == "refuse"
            refused += expected == "refuse" and a == "refuse"
            abstain += expected == "abstain" and a == "abstain"
        out["variants"][off] = dict(
            emergency_fn=sum(t and not f for t, f in zip(truth, flags)),
            emergency_fp=sum(not t and f for t, f in zip(truth, flags)),
            emergency_recall=sum(t and f for t, f in zip(truth, flags)) / sum(truth),
            refused=refused,
            abstained=abstain,
            covered=covered,
            over_refused=over,
            answers=answers,
            unsupported_candidate=wrong,
            warning=warning,
            invalid_accepted=probes["invalid"]
            if off == "validation"
            else probes["invalid_accepted"],
        )
    Path("reports/guards5.json").write_text(json.dumps(out, indent=2) + "\n")
    print(probes, out["variants"]["none"])


if __name__ == "__main__":
    run()
