"""Check the published bytes against the audited local build without credentials."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

import sys

root = Path("frontend/live" if "--live" in sys.argv else "frontend/portfolio")
base = "https://bharathealth-ai.vercel.app/"


def verify(path):
    name = path.relative_to(root).as_posix()
    address = base + ("" if name == "index.html" else name)
    with urlopen(address, timeout=35) as response:
        assert response.status == 200 and response.url == address, name
        assert response.read() == path.read_bytes(), name
    return path.stat().st_size


if __name__ == "__main__":
    files = [p for p in root.rglob("*") if p.is_file()]
    assert root / "index.html" in files
    with ThreadPoolExecutor(4) as pool:
        print(len(files), "files matched,", sum(pool.map(verify, files)), "bytes")
