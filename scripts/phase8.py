"""Synthetic grouped browser replays. No opt-in."""

from playwright.sync_api import sync_playwright
from pathlib import Path
import os
import json
import sys
import time

before = "--before" in sys.argv
out = Path(".local") / ("before8" if before else "after8")
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    p = b.new_page(viewport=dict(width=1300, height=1100))
    p.goto("http://127.0.0.1:8000")

    def send(q):
        p.locator("textarea").fill(q)
        t = time.monotonic()
        with p.expect_response("**/api/chat", timeout=145000) as event:
            p.locator("textarea").press("Enter")
        r = event.value.json()
        assert not event.value.request.post_data_json["external"]
        assert r["reason"] != "RATE_LIMIT"
        p.locator("textarea").wait_for()
        p.wait_for_function(
            "document.querySelectorAll('.thread article').length===document.querySelectorAll('.thread .reply').length"
        )
        return dict(
            q=q,
            ms=round(1000 * (time.monotonic() - t)),
            ids=[c["id"] for c in r["citations"]],
            **{
                k: r[k]
                for k in ("text", "warning", "mode", "action", "reason", "language", "trace")
            },
        )

    if before and "--groups" not in sys.argv:
        for i in range(11):
            send("Hello bhai" if i == 0 else "Thanks")
        print(
            "Retained",
            p.locator(".thread article").count(),
            p.locator(".bubble").first.inner_text(),
            flush=True,
        )
        p.screenshot(path=out / "truncation.png", full_page=True)
        p.wait_for_timeout(61000)
    rows = []
    for i, q in enumerate(Path("eval/owner8.txt").read_text("utf8").splitlines()):
        if i in (10, 20):
            p.wait_for_timeout(61000)
        if i % 5 == 0:
            p.get_by_role("button", name="New conversation", exact=True).first.click()
        row = send(q)
        rows.append(row)
        print(i + 1, row["reason"], len(row["ids"]), flush=True)
        (out / "rows.json").write_text(json.dumps(rows, ensure_ascii=False), "utf8")
        p.wait_for_timeout(300)
        if i in (2, 13, 18, 24, 28):
            p.screenshot(path=out / f"{i + 1}.png")
    b.close()
