"""Time a local Windows worker through HTTP readiness, urgent and ordinary requests."""

from pathlib import Path
import json
import os
import statistics
import subprocess
import sys
import time
import urllib.request
import urllib.error

URL = "http://127.0.0.1:8000/api/"


def fetch(text=None):
    data = json.dumps({"text": text, "external": False}).encode() if text else None
    req = urllib.request.Request(
        URL + ("chat" if text else "health"), data, {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def main():
    if os.name != "nt":
        raise SystemExit("Windows worker only")
    import socket

    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 8000))
    with Path(".local/http9.log").open("w") as log:
        start = time.perf_counter()
        worker = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "src.api:app",
                "--host",
                "127.0.0.1",
                "--port",
                "8000",
                "--no-access-log",
            ],
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=log,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        while worker.poll() is None and time.perf_counter() - start < 45:
            try:
                with socket.create_connection(("127.0.0.1", 8000), timeout=0.05):
                    break
            except OSError:
                time.sleep(0.02)
        assert worker.poll() is None and fetch()["retrieval"] == "cold"
        ready = time.perf_counter()
        assert fetch("I cannot breathe")["action"] == "escalate"
        urgent = time.perf_counter()
        assert fetch()["retrieval"] == "cold"
        times = []
        for i in range(8):
            t = time.perf_counter()
            r = fetch("Compare malaria and dengue")
            end = time.perf_counter()
            assert r["action"] == "answer" and not r["trace"].get("provider")
            times.append(end - t)
            if not i:
                first = end
        data = dict(
            ready=ready - start,
            urgent=urgent - ready,
            first=times[0],
            startup_through_first=first - start,
            warm_median=statistics.median(times[1:]),
            warm_max=max(times[1:]),
        )
        print(data)
        Path(".local/http9.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
