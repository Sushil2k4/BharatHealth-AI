"""One bounded, offline CPU worker. No input logs, downloads or result cache."""

import atexit
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time


class Worker:
    def __init__(self):
        self.lock = threading.Lock()
        self.process = None
        self.retry = 0

    def close(self):
        p, self.process = self.process, None
        if p and p.poll() is None:
            p.kill()
            p.wait(timeout=3)

    def start(self):
        import psutil

        if time.monotonic() < self.retry or psutil.virtual_memory().available < 1800000000:
            raise RuntimeError("Model unavailable")
        if not Path(".local/indic5/model.safetensors").is_file():
            raise RuntimeError("Missing weights")
        env = {
            k: v
            for k, v in os.environ.items()
            if k.upper()
            in {
                "SYSTEMROOT",
                "WINDIR",
                "PATH",
                "TEMP",
                "TMP",
                "HOME",
                "USERPROFILE",
                "LOCALAPPDATA",
                "APPDATA",
                "LANG",
                "LD_LIBRARY_PATH",
            }
        }
        env.update(
            HF_HUB_OFFLINE="1",
            HF_HUB_DISABLE_TELEMETRY="1",
            HF_MODULES_CACHE=str(Path(".local/hfmodules").resolve()),
            PYTHONPATH=str(Path(".local/toolkit/indictranstoolkit-1.1.1").resolve()),
        )
        self.process = subprocess.Popen(
            [sys.executable, "-X", "utf8", "-u", "-m", "src.localmt"],
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf8",
        )

    def translate(self, q, lang, trace):
        if not self.lock.acquire(blocking=False):
            trace["translation"] = "busy"
            return
        start = time.perf_counter()
        try:
            cold = self.process is None or self.process.poll() is not None
            if cold:
                self.start()
            p = self.process
            result = queue.Queue(maxsize=1)

            def receive():
                try:
                    result.put(p.stdout.readline(2048))
                except (ValueError, OSError):
                    result.put("")

            threading.Thread(target=receive, daemon=True).start()
            p.stdin.write(lang + "\t" + " ".join(q.split()) + "\n")
            p.stdin.flush()
            text = result.get(timeout=18 if cold else 3).strip()
            if not text or len(text) > 600:
                raise ValueError()
            trace["translation"] = "cold" if cold else "warm"
            return text
        except (RuntimeError, ValueError, queue.Empty, OSError):
            trace["translation"] = "unavailable"
            self.retry = time.monotonic() + 60
            self.close()
        finally:
            trace["translation_ms"] = round(1000 * (time.perf_counter() - start), 2)
            self.lock.release()


worker = Worker()
atexit.register(worker.close)


def adaptive(index, q, d, section, lang, tau, trace):
    from eval.translation import roman
    from src.providers import educational
    from src.safety import scope

    def matched(hits):
        return (
            sum(
                h.chunk.disease == d and h.chunk.section == section and h.score >= tau for h in hits
            )
            == 1
        )

    prompt = (roman(q) if lang == "hinglish" else q) + " " + d + " " + section.replace("_", " ")
    trace.update(retrieval_route="normalized", reformulated=True)
    hits = index.search(prompt, trace)
    if matched(hits):
        return hits
    # Never relax the original intent, disease or threshold to accept a translation.
    if os.getenv("BH_LOCAL_TRANSLATION") == "on" and educational(q):
        english = worker.translate(q, lang, trace)
        if english and scope(english.casefold()) == (d, section):
            other = index.search(english, trace)
            if matched(other):
                trace["retrieval_route"] = "translation_fallback"
                return other
    from src.pipeline import retrieval_query

    trace["retrieval_route"] = "original_fallback"
    return index.search(retrieval_query(q, d, section), trace)


if __name__ == "__main__":
    from eval.translation import Translator

    model = Translator()
    for line in sys.stdin:
        lang, q = line.strip().split("\t", 1)
        print(" ".join(model.translate(q, lang).split()), flush=True)
