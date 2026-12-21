"""One new process per trial, pinned local assets. No model prewarming."""

import json
import statistics
from time import perf_counter


def main():
    start = perf_counter()
    from src import api
    from src.conversation import converse

    imported = perf_counter()
    assert converse("I cannot breathe", api.index).action == "escalate" and api.engine is None
    urgent = perf_counter()
    times = []
    for i in range(12):
        t = perf_counter()
        r = converse("Compare malaria and dengue", api.index)
        times.append(perf_counter() - t)
        assert r.action == "answer" and len(r.citations) == 10
        if not i:
            end = perf_counter()
            cold = r.trace
    print(
        json.dumps(
            dict(
                api_import=imported - start,
                urgent=urgent - imported,
                first=times[0],
                end_to_end=end - start,
                stages=api.index().startup,
                embedding_ms=cold.get("embedding_ms"),
                search_ms=cold.get("search_ms"),
                warm_median=statistics.median(times[1:]),
                warm_max=max(times[1:]),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
