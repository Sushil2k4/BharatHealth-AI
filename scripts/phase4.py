"""Development only. Capture the visible body of nine synthetic browser turns."""

from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
import os
import json

questions = """sugar ki bimari kya hoti hai
aur isse kaise bach sakte hain
bhai dengue kaise hota hai
malaria aur dengue mein kya fark hai
dengue machhar din mein kaat ta hai ya raat mein
kya dengue ek insaan se dusre insaan ko failta hai
TB ke baare mein detail mein batao
common cold kya hota hai
saans nhi aa rhi aur chest me pain hai""".splitlines()
tag = "before" if "--before" in sys.argv else "after"
out = Path(".local") / tag
out.mkdir(parents=True, exist_ok=True)
rows = []
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    p = b.new_page(viewport=dict(width=1360, height=960))
    p.goto("http://127.0.0.1:8000")
    for name, q in zip("ABCDEFGHI", questions, strict=True):
        if name != "B":
            p.get_by_role("button", name="New conversation", exact=True).first.click()
        p.locator("textarea").fill(q)
        with p.expect_response("**/api/chat", timeout=145000) as req:
            p.locator("textarea").press("Enter")
        r = req.value.json()
        p.locator(".reply").nth(int(name == "B")).wait_for()
        assert r["reason"] != "RATE_LIMIT"
        print(name, r["reason"], r["mode"], len(r["citations"]), flush=True)
        rows.append(
            dict(
                case=name,
                reason=r["reason"],
                text=r["text"],
                warning=r["warning"],
                ids=[x["id"] for x in r["citations"]],
            )
        )
        (out / "answers.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), "utf8")
        p.wait_for_timeout(350)
        height = p.evaluate("document.body.scrollHeight")
        p.set_viewport_size({"width": 1360, "height": max(height + 100, 960)})
        p.wait_for_timeout(250)
        p.screenshot(path=out / (name + ".png"), full_page=True)
        p.set_viewport_size({"width": 1360, "height": 960})
    b.close()
