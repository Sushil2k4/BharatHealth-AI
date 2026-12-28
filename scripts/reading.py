"""Continuous synthetic regression. Keep all responses and captures private."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import time
import json
import sys

folder = Path(".local/r3") / sys.argv[1]
folder.mkdir(exist_ok=True, parents=True)
with sync_playwright() as w:
    b = w.chromium.launch(channel="msedge")
    p = b.new_page(viewport=dict(width=1360, height=900))
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("console", lambda e: errors.append(e.text[:120]) if e.type == "error" else None)
    p.goto("http://127.0.0.1:8000/#assistant")
    field = p.locator("textarea")
    field.wait_for()

    def snap(name):
        p.screenshot(path=folder / (str(name) + ".jpg"))

    snap("start")
    rows = []
    for i, q in enumerate(Path("eval/turns10r3.txt").read_text(encoding="utf8").splitlines(), 1):
        if i == 13:
            p.wait_for_timeout(62000)
        field.fill(q)
        t = time.perf_counter()
        with p.expect_response("**/api/chat", timeout=140000) as e:
            field.press("Enter")
        r = e.value.json()
        p.locator(".reply").nth(i - 1).wait_for()
        ms = round(1000 * (time.perf_counter() - t))
        print(i, r["action"], r["reason"], r["language"], ms, flush=True)
        rows.append([ms, e.value.request.post_data_json, r])
        (folder / "trace.json").write_text(json.dumps(rows))
        p.wait_for_timeout(330)
        snap(i)
        if i == 8 and sys.argv[1] != "before":
            article = p.locator(".thread article").last
            for width in (768, 390):
                p.set_viewport_size(dict(width=width, height=844))
                article.evaluate("a=>a.scrollIntoView()")
                snap("comparison" + str(width))
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            p.get_by_label("Dark mode").first.click()
            snap("dark")
            ref = article.locator(".references button").first
            ref.click()
            assert p.locator(".source10 mark").inner_text() == r["citations"][0]["chunk"]["text"]
            snap("passage")
            p.keyboard.press("Escape")
            p.get_by_label("Light mode").first.click()
            p.locator(".readingIndex button").first.click()
            snap("contents")
            p.locator(".turnList button:not(.icon)").first.click()
            p.wait_for_timeout(250)
            assert p.locator("article").first.evaluate("a=>a===document.activeElement")
            p.locator(".readingIndex button").last.click()
            p.set_viewport_size(dict(width=1360, height=900))
    assert p.locator("[role=alert] a[href='tel:112']").count()
    with p.expect_download() as d:
        p.get_by_role("button", name="Export conversation").first.click()
    assert len(json.loads(d.value.path().read_bytes())) == 18
    assert not errors, errors
    b.close()
