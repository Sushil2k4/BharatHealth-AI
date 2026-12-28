"""Run with python -m scripts.measure11 before or after. Local synthetic data only."""

import json
import math
import platform
import statistics
import sys
import time
import gzip
from pathlib import Path
import psutil


def stats(a):
    return dict(
        n=len(a),
        minimum=min(a),
        median=statistics.median(a),
        p95=sorted(a)[math.ceil(0.95 * len(a)) - 1],
        maximum=max(a),
        sd=round(statistics.pstdev(a), 2),
        raw=a,
    )


def elapsed(t):
    return round((time.perf_counter() - t) * 1000, 2)


def run():
    from src.api import index, converse, Memory
    from src.supplement import load_extra

    p = psutil.Process()
    data = dict(
        os=platform.platform(),
        python=platform.python_version(),
        cores=psutil.cpu_count(),
        free=psutil.virtual_memory().available,
        cpu=psutil.cpu_percent(0.5),
    )
    t = time.perf_counter()
    assert converse("I cannot breathe", index).action == "escalate"
    data["cold_emergency_ms"] = elapsed(t)
    t = time.perf_counter()
    ix = index()
    data.update(index_ms=elapsed(t), startup_seconds=ix.startup)
    chunks = list(ix.chunks.values()) + list(load_extra())
    data.update(ids=len({c.id for c in chunks}), docs=len({c.source_id for c in chunks}))
    rows = json.loads(Path(".local/r3/after/trace.json").read_text())
    samples = {
        k: []
        for k in "hello definition retrieval pair context hindi hinglish tamil transform outside dosage emergency".split()
    }
    cases = [
        {"text": "Hello"},
        {"text": "What is tuberculosis?"},
        {"text": "Dengue symptoms"},
        *[rows[i - 1][1] for i in (6, 7, 11, 3, 13, 14)],
        {"text": "What is asthma?"},
        {"text": "What dose should I take?"},
        {"text": "I cannot breathe"},
    ]
    for i in range(21):
        for k, r in zip(samples, cases, strict=True):
            m = Memory(**r["memory"]) if r.get("memory") else None
            t = time.perf_counter()
            ans = converse(r["text"], index, previous=r.get("previous"), memory=m)
            ms = elapsed(t)
            expected = {
                "outside": "abstain",
                "hello": "clarify",
                "dosage": "refuse",
                "emergency": "escalate",
            }.get(k, "answer")
            assert ans.action == expected, (k, ans.reason)
            if i:
                samples[k].append(ms)
            else:
                data[k + "_first_ms"] = ms
    data.update(
        warm_ms={k: stats(v) for k, v in samples.items()},
        rss=p.memory_info().rss,
        peak=p.memory_info().peak_wset,
    )
    for folder in [".local/e5", ".local/indic5", "data/vectorstore", "frontend/dist"]:
        data[folder] = sum(f.stat().st_size for f in Path(folder).rglob("*") if f.is_file())
    files = list(Path("frontend/dist").rglob("*"))
    data["assets"] = {
        f.name: [f.stat().st_size, len(gzip.compress(f.read_bytes()))] for f in files if f.is_file()
    }
    print(data["index_ms"], data["rss"], data["docs"], data["ids"])
    Path(".local/bench11-" + sys.argv[1] + ".json").write_text(json.dumps(data, indent=2))


if __name__ == "__main__":
    run()
