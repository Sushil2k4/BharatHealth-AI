"""Live six-question development check. Raw local captures are private."""

from pathlib import Path
import json
from playwright.sync_api import expect, sync_playwright
import time

folder = Path(".local/release11")
folder.mkdir(parents=True, exist_ok=True)
questions = Path("eval/turns10r3.txt").read_text("utf8").splitlines()
url = "http://127.0.0.1:8000/"
with sync_playwright() as w:
    b = w.chromium.launch(channel="msedge")
    p = b.new_page(viewport=dict(width=1280, height=870), reduced_motion="reduce")
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("console", lambda e: errors.append(e.text) if e.type == "error" else None)
    p.goto(url + "#assistant")
    results = []
    for i, q in enumerate(questions[5:9] + questions[11:13]):
        f = p.locator("textarea")
        f.fill(q)
        t = time.perf_counter()
        with p.expect_response("**/api/chat", timeout=150000) as event:
            f.press("Enter")
        r = event.value.json()
        net = round((time.perf_counter() - t) * 1000, 2)
        assert r["action"] == "answer", r["reason"]
        assert not event.value.request.post_data_json["external"]
        a = p.locator(".reply").nth(i)
        a.wait_for()
        p.evaluate(
            "()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(1))))"
        )
        total = round((time.perf_counter() - t) * 1000, 2)
        (folder / f"{i}.json").write_text(json.dumps(r))
        print(i, r["language"], r["trace"]["intent"], net, total, flush=True)
        results.append(
            dict(
                language=r["language"],
                intent=r["trace"]["intent"],
                http_event_ms=net,
                two_frames_ms=total,
                trace_ms=r["trace"].get("total_ms"),
            )
        )
        a.evaluate("a=>a.parentElement.scrollIntoView()")
        p.screenshot(path=folder / f"answer{i}.jpg")
        if i == 1:
            assert a.locator(".education>p .cite10").count() == 1
        if i == 2:
            prev = [c["id"] for c in r["citations"]]
        if i >= 3:
            assert [c["id"] for c in r["citations"]] == prev
    assert [v["language"] for v in results][-2:] == ["hi", "ta"]
    (folder / "six.json").write_text(json.dumps(results, indent=2))
    count = 0
    for i, a in enumerate(p.locator(".reply").all()):
        r = json.loads((folder / f"{i}.json").read_text())
        for btn in a.locator(".cite10").all():
            n = int(btn.inner_text().strip("[]"))
            ref = r["citations"][n - 1]
            assert btn.get_attribute("data-passage") == ref["id"]
            btn.focus()
            btn.press("Enter")
            panel = p.locator(".source10")
            panel.wait_for()
            c = ref["chunk"]
            assert panel.locator("mark").inner_text() == c["text"]
            assert (
                c["source_title"] in panel.inner_text() and c["organization"] in panel.inner_text()
            )
            assert panel.locator("a").get_attribute("href") == c["source_url"]
            p.keyboard.press("Escape")
            panel.wait_for(state="detached")
            expect(btn).to_be_focused(timeout=2000)
            count += 1
    print(count, "verified citations", flush=True)
    for width, height in [(390, 844), (844, 390), (360, 700), (768, 900), (1440, 900)]:
        p.set_viewport_size(dict(width=width, height=height))
        f.fill("sample\n" * 8)
        p.evaluate("scrollTo(0,document.body.scrollHeight)")
        p.wait_for_timeout(200)
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
        last = p.locator(".reply").last.locator(".trace summary")
        assert (
            last.bounding_box()["y"] + last.bounding_box()["height"]
            <= p.locator(".pinned").bounding_box()["y"] + 1
        )
        p.screenshot(path=folder / f"end{width}.jpg")
    assert p.evaluate(
        "async()=>!(localStorage.length||sessionStorage.length||document.cookie||(await indexedDB.databases()).length)"
    )
    assert not errors, errors
    print("Passed")
    b.close()
