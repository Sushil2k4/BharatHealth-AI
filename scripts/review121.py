"""Inspect advisory metadata for the isolated distribution, never the local env."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from urllib.request import urlopen


def review(pin):
    name, version = pin.split("==")
    with urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=25) as response:
        metadata = json.load(response)
    return pin, [v["id"] for v in metadata["vulnerabilities"] if not v.get("withdrawn")]


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        result = dict(pool.map(review, Path("live/requirements.txt").read_text().splitlines()))
    print(result)
    if any(result.values()):
        raise SystemExit(1)
