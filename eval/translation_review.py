"""Synthetic translation review and raw Roman input ablation, offline only."""

import csv
import json
import sys
from pathlib import Path
from eval.paired import Translator, cases, metrics, average, fingerprint
from src.search import Index
from src.corpus import load
from eval.translation import roman

TEMP = Path(".local/roman5.json")


def prepare():
    t = Translator()
    raw = {
        x["query_id"]: t.translate(x["query"], "hi") for x in cases() if x["language"] == "hinglish"
    }
    samples = [
        (lang, q, t.translate(q, lang))
        for lang, q in [
            ("hi", "मुझे बुखार नहीं है।"),
            ("ta", "காசநோய் எப்படி பரவுகிறது?"),
            ("hinglish", "dengue ke lakshan kya hain?"),
            ("ta", "எனக்கு இருமல் இல்லை."),
            ("hi", "क्या यह फिर से हो सकता है?"),
            ("hinglish", "mujhe saans nahi aa rahi hai"),
        ]
    ]
    TEMP.write_text(json.dumps(dict(raw=raw, samples=samples, hash=fingerprint())))


def run():
    cache = json.loads(Path(".local/translated5.json").read_text())
    probe = json.loads(TEMP.read_text())
    paired = json.loads(Path("reports/paired5.json").read_text())
    assert probe["hash"] == cache["hash"] == paired["hash"] == fingerprint()
    ix = Index()
    assert ix.version == paired["corpus"]
    chunks = {c.id: c for c in load()}
    scores = []
    rows = []
    for x, p in zip(cases(), paired["rows"], strict=True):
        i = x["query_id"]
        assert i == p["query_id"]
        mixed = x["language"] == "hinglish"
        raw = probe["raw"].get(i)
        if mixed and x["relevant_chunk_ids"]:
            ids = ix.db.query(
                query_embeddings=ix.encoder.encode([raw], query=True), n_results=5, include=[]
            )["ids"][0]
            scores.append(metrics(ids, x["relevant_chunk_ids"]))
        rows.append(
            [
                i,
                x["query"],
                x["language"],
                roman(x["query"]) if mixed else "",
                raw,
                cache["rows"][i]["english"],
                x["expected_action"],
                ",".join(x["relevant_chunk_ids"]),
                " ".join(chunks[k].source_url for k in x["relevant_chunk_ids"]),
            ]
            + [""] * 5
        )
    with Path(".local/translations5.csv").open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "case original lang normalized raw_roman translated expected relevant_ids sources reviewer meaning negation terminology notes".split()
        )
        w.writerows(rows)
    result = dict(
        n=len(scores),
        raw_roman=average(scores),
        normalized=paired["summary"]["translated"]["hinglish"],
        samples=probe["samples"],
        human=None,
    )
    Path("reports/roman5.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", "utf8"
    )
    print(len(scores), result["raw_roman"]["r3"], probe["samples"])


if __name__ == "__main__":
    if "--prepare" in sys.argv:
        prepare()
    else:
        run()
