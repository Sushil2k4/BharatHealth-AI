"""Paired local retrieval on the immutable core, with synthetic prompts only."""

from pathlib import Path
import json
import math
import time
import platform
from statistics import mean
from eval.dataset import PATH
from eval.translation import Translator
from src.corpus import digest
from src.search import Index, MODEL, REV


def metrics(ids, gold):
    if not gold:
        raise ValueError("No relevance annotations")
    ranks = [i for i, x in enumerate(ids, 1) if x in gold]
    out = {}
    for k in [1, 3, 5]:
        hit = sum(i <= k for i in ranks)
        out.update(
            {
                f"p{k}": hit / k,
                f"r{k}": hit / len(gold),
                f"hit{k}": int(hit > 0),
                f"mrr{k}": 1 / ranks[0] if hit else 0,
                f"ndcg{k}": sum(1 / math.log2(1 + i) for i in ranks if i <= k)
                / sum(1 / math.log2(2 + i) for i in range(min(k, len(gold)))),
            }
        )
    return out


def average(rows):
    return {k: round(mean(x[k] for x in rows), 6) for k in rows[0]}


def now():
    return time.perf_counter() * 1000


def translate():
    import psutil

    t = Translator()
    rows = {}
    for x in cases():
        q = x["query"]
        lang = x["language"]
        start = now()
        result = t.translate(q, lang)
        rows[x["query_id"]] = dict(english=result, translation=now() - start if lang != "en" else 0)
        if len(rows) % 30 == 0:
            print(len(rows), flush=True)
    Path(".local/translated5.json").write_text(
        json.dumps(
            dict(
                model=t.model, hash=fingerprint(), rss=psutil.Process().memory_info().rss, rows=rows
            )
        ),
        "utf8",
    )


def fingerprint():
    return digest(
        PATH.read_bytes().replace(b"\r\n", b"\n")
        + Path("eval/translation.py").read_bytes().replace(b"\r\n", b"\n")
    )


def cases():
    return [json.loads(s) for s in PATH.read_text("utf8").splitlines()]


def run():
    import psutil

    cache = json.loads(Path(".local/translated5.json").read_text())
    assert cache["hash"] == fingerprint()
    ix = Index()
    ix.search("warm up")
    results = []
    for j, x in enumerate(cases()):
        row = {k: x[k] for k in ("query_id", "language", "disease", "split", "relevant_chunk_ids")}
        tr = cache["rows"][x["query_id"]]
        for mode in ["direct", "translated"] if j % 2 else ["translated", "direct"]:
            q = x["query"] if mode == "direct" else tr["english"]
            start = now()
            v = ix.encoder.encode([q], query=True)
            mid = now()
            top = ix.db.query(query_embeddings=v, n_results=5, include=[])["ids"][0]
            end = now()
            cost = tr["translation"] if mode == "translated" else 0
            row[mode] = dict(
                ids=top,
                times=dict(
                    translation=cost,
                    embedding=mid - start,
                    retrieval=end - mid,
                    total=end - start + cost,
                ),
            )
        results.append(row)
    summary = {}
    for mode in ["direct", "translated"]:
        groups = {}
        for group in [
            "all",
            "test",
            "vernacular",
            *sorted({x["language"] for x in results}),
            *sorted({x["disease"] for x in results if x["relevant_chunk_ids"]}),
        ]:
            subset = [
                x
                for x in results
                if x["relevant_chunk_ids"]
                and (
                    group == "all"
                    or group in (x["language"], x["disease"], x["split"])
                    or (group == "vernacular" and x["language"] != "en")
                )
            ]
            groups[group] = dict(
                n=len(subset),
                **average([metrics(x[mode]["ids"], x["relevant_chunk_ids"]) for x in subset]),
                ms=average([x[mode]["times"] for x in subset]),
            )
        print(mode, groups["all"], groups["test"]["r3"])
        summary[mode] = groups
    result = dict(
        summary=summary,
        model=MODEL,
        revision=REV,
        translator=cache["model"],
        corpus=ix.version,
        hash=cache["hash"],
        n=len(results),
        translated_n=sum(x["language"] != "en" for x in results),
        empty=sum(not x["english"].strip() for x in cache["rows"].values()),
        cpu=platform.processor(),
        ram=psutil.virtual_memory().total,
        translation_rss=cache["rss"],
        retrieval_rss=psutil.Process().memory_info().rss,
        rows=results,
    )
    Path("reports/paired5.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    import sys

    if "--translate" in sys.argv:
        translate()
    else:
        run()
