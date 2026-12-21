"""Only fixed synthetic retrieval probes. No translated answers or safety decisions."""

from pathlib import Path
import csv
import json
import time
from eval.translation import Translator
from src.corpus import digest
from src.safety import language

DATA = Path("eval/dialog6.tsv")
CACHE = Path(".local/translation6.json")


def stamp():
    return digest(
        DATA.read_bytes().replace(b"\r\n", b"\n")
        + Path("eval/translation.py").read_bytes().replace(b"\r\n", b"\n")
        + Translator.model.encode()
    )


def run():
    start = time.perf_counter()
    trans = Translator()
    result = dict(key=stamp(), init_ms=1000 * (time.perf_counter() - start), rows={})
    with DATA.open(encoding="utf8") as f:
        for i, x in enumerate(csv.DictReader(f, delimiter="\t"), 1):
            if x["action"] != "answer":
                continue
            q = x["query"]
            lang = language(q)
            row = {}
            for version in ("plain", "roman"):
                if version == "roman" and lang != "hinglish":
                    row[version] = row["plain"]
                    continue
                t = time.perf_counter()
                english = trans.translate(
                    q, "hi" if lang == "hinglish" and version == "plain" else lang
                )
                row[version] = [english, 1000 * (time.perf_counter() - t)]
            result["rows"][str(i)] = row
    CACHE.write_text(json.dumps(result), "utf8")
    print(len(result["rows"]), result["init_ms"])


if __name__ == "__main__":
    run()
