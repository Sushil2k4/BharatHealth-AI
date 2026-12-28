"""Edge UI-only local response replay. No chat network calls."""

import json
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
from scripts.measure11 import stats, elapsed


def run():
    cases = json.loads(Path(".local/r3/after/trace.json").read_text())
    url = "http://127.0.0.1:8000/"
    samples = {}
    # Optional matched replay from a production dist directory. Intercept only
    # exact asset URLs, leaving the same loopback API for non-chat metadata.
    assets = {}
    if len(sys.argv) > 2:
        root = Path(sys.argv[2])
        assets = {url + f.relative_to(root).as_posix(): f for f in root.rglob("*") if f.is_file()}
        assets[url] = assets[url + "index.html"]

    def record(k, t):
        p.evaluate(
            "()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(1))))"
        )
        samples.setdefault(k, []).append(elapsed(t))

    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        for i in range(5):
            p = b.new_page(viewport=dict(width=1280, height=850), reduced_motion="reduce")
            count = []

            def replay(route):
                n = len(count)
                count.append(n)
                route.fulfill(json=cases[5 if n == 1 else 4][2])

            if assets:
                p.route(
                    lambda address: address in assets,
                    lambda r: r.fulfill(path=assets[r.request.url]),
                )
            p.route("**/api/chat", replay)
            t = time.perf_counter()
            p.goto(url)
            p.wait_for_selector(".cover")
            record("home", t)
            t = time.perf_counter()
            p.evaluate("location.hash='assistant'")
            field = p.locator("textarea")
            field.wait_for()
            record("assistant", t)
            for n in range(1, 101):
                field.fill(cases[5 if n == 2 else 4][1]["text"])
                t = time.perf_counter()
                field.press("Enter")
                p.locator(".reply").nth(n - 1).wait_for()
                if n in (1, 2, 10, 50, 100):
                    record("turn" + str(n), t)
                    samples.setdefault("heap" + str(n), []).append(
                        p.evaluate("performance.memory.usedJSHeapSize")
                    )
                if n == 2:
                    t = time.perf_counter()
                    p.locator(".references button").first.click()
                    p.locator(".source10 mark").wait_for()
                    record("inspector", t)
                    p.keyboard.press("Escape")
            assert len(count) == 100
            t = time.perf_counter()
            p.locator(".readingIndex button").first.click()
            p.locator(".turnList").wait_for()
            record("navigator", t)
            p.keyboard.press("Escape")
            t = time.perf_counter()
            p.get_by_label("Dark mode").first.click()
            record("theme", t)
            t = time.perf_counter()
            p.set_viewport_size(dict(width=390, height=844))
            record("mobile", t)
            t = time.perf_counter()
            p.evaluate("scrollTo(0,0)")
            record("scroll", t)
            t = time.perf_counter()
            p.evaluate("location.hash='home'")
            p.wait_for_selector(".cover")
            record("warm_home", t)
            p.close()
            print(i, flush=True)
            Path(".local/ui11-" + sys.argv[1] + ".json").write_text(
                json.dumps(
                    dict(browser=b.version, samples={k: stats(v) for k, v in samples.items()}),
                    indent=2,
                )
            )
        b.close()


if __name__ == "__main__":
    run()
