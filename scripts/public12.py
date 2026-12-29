"""Project only allowlisted synthetic captures, authored claims and publication metadata."""

import json
from pathlib import Path
from src.api import library
from scripts.capture12 import questions
from eval.check10r3 import check


def load(path):
    return json.loads(Path(path).read_text("utf8"))


def select(obj, fields):
    return {k: obj[k] for k in fields.split() if k in obj}


def project():
    check("release11")
    turns = load(".local/r3/release11/trace.json")
    singles = [load(f".local/demo12/{i}.json") for i in range(len(questions))]
    assert [t["q"] for t in singles] == questions
    assert [t["r"]["action"] for t in singles] == [
        "answer",
        "refuse",
        "escalate",
        "clarify",
        "abstain",
    ] + ["answer"] * 6
    groups = {
        "compare": [dict(q=q["text"], r=r) for _, q, r in turns[5:9]],
        "diabetes": [dict(q=q["text"], r=r) for _, q, r in turns[10:14]],
        "dengue": [singles[i] for i in [0, 5, 6, 7]],
        "malaria": [singles[8]],
        "tb": [singles[9]],
        "fever": [singles[10]],
        "scope": [singles[4]],
        "clarify": [singles[3]],
        "refusal": [singles[1]],
        "emergency": [singles[2]],
    }
    lib = library()
    passages = {}
    for p in lib["passages"]:
        chunk = p["chunk"].model_dump()
        c = select(
            chunk,
            "disease section source_id source_url source_title organization page publication_date",
        )
        assert c["source_url"].startswith("https://")
        c["text"] = p["summary"]["en"]
        assert c["text"] and c["text"] != chunk["text"]
        passages[p["id"]] = dict(id=p["id"], chunk=c, summary=p["summary"])
    sources = {
        key: select(s, "url title organization revision retrieved format sha256 sections")
        for key, s in lib["sources"].items()
    }
    for turns in groups.values():
        for item in turns:
            r = item["r"]
            assert not r["trace"].get("provider") and r["mode"] != "service"
            t = select(
                r["trace"],
                "detected intent depth duration introduction intro_ids eligibility translation translation_ms retrieval_route queries stages action reason threshold context_used reformulated total_ms embedding_ms search_ms generation_ms top3",
            )
            item["r"] = select(r, "action language mode reason heading text warning blocks")
            item["r"].update(
                trace=t, citations=[dict(id=x["id"], score=x["score"]) for x in r["citations"]]
            )
    result = dict(groups=groups, library=dict(sources=sources, passages=list(passages.values())))
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    for p in lib["passages"]:
        assert json.dumps(p["chunk"].text, ensure_ascii=False)[1:-1] not in payload
    return payload


if __name__ == "__main__":
    Path("frontend/demo").mkdir(exist_ok=True)
    Path("frontend/demo/examples.json").write_text(project() + "\n", encoding="utf8")
