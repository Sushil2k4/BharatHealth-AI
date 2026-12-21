"""Capture remaining gaps after scoring without changing the frozen report."""

import os
import csv
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

out = Path("assets/phase7")
study = json.loads(Path("reports/study7.json").read_bytes())
with Path("eval/dialog7.tsv").open(encoding="utf8") as f:
    questions = list(csv.DictReader(f, delimiter="\t"))
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    p = b.new_page(viewport=dict(width=1280, height=1080))
    p.goto("http://127.0.0.1:8000")
    for row in study["rows"]:
        if row["complete"] is not False:
            continue
        i = row["i"]
        assert not row["follow"]
        p.reload()
        p.locator("textarea").fill(questions[i - 1]["query"])
        with p.expect_response("**/api/chat", timeout=120000) as req:
            p.locator("textarea").press("Enter")
        p.locator(".reply").first.wait_for()
        assert req.value.json()["reason"] == row["reason"]
        p.wait_for_timeout(450)
        p.screenshot(path=out / f"gap{i}.png")
        print(i, row["reason"])
    p.get_by_role("button", name="Research lab", exact=True).first.click()
    panel = p.locator("section.panel").filter(has_text="Phase 7 · Safety")
    panel.get_by_text("23/24", exact=True).wait_for()
    assert "13/16" in panel.inner_text()
    panel.screenshot(path=out / "study.png")
    print("Verified dashboard")
    b.close()
