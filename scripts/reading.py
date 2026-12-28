"""Continuous synthetic regression. Keep all responses and captures private."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import time, json, sys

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
    assert p.locator("[role=alert] a[href='tel:112']").count()
    with p.expect_download() as d:
        p.get_by_role("button", name="Export conversation").first.click()
    assert len(json.loads(d.value.path().read_bytes())) == 18
    assert not errors, errors
    b.close()
