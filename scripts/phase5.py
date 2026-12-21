"""Use a fresh rate window and the running production build."""

import os
from pathlib import Path
from playwright.sync_api import sync_playwright

out = Path(".local/phase5")
out.mkdir(exist_ok=True, parents=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    p = b.new_page(viewport=dict(width=1310, height=1100))
    p.goto("http://127.0.0.1:8000/")
    p.get_by_role("button", name="Research lab", exact=True).first.click()
    h = p.get_by_role("heading", name="Phase 5 · Direct vs IndicTrans2")
    h.wait_for()
    panel = h.locator("..")
    assert "98.7%" in panel.inner_text()
    for s in panel.locator("summary").all():
        s.click()
    assert "invalid drafts accepted" in panel.inner_text()
    panel.screenshot(path=out / "study.png")
    for width in [390, 1310]:
        p.set_viewport_size(dict(width=width, height=1000))
        p.wait_for_timeout(400)
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    p.get_by_role("button", name="New conversation", exact=True).first.click()
    for name, q, section in [
        ("latent", "Latent TB aur active TB mein kya difference hai?", "tb_infection"),
        ("simple", "Bhai thoda simple language mein samjha.", "overview"),
        ("sugar", "Kya diabetes contagious hai?", "noncommunicable"),
        ("dengue", "Dengue ka bukhar utar gaya toh kya danger khatam ho jata hai?", "course"),
        ("tamil", "இருமல் இல்லாமலும் காசநோய் இருக்குமா?", "progression"),
        ("hindi", "सीने में तेज दर्द है अभी", None),
    ]:
        if name != "simple":
            p.get_by_role("button", name="New conversation", exact=True).first.click()
        p.locator("textarea").fill(q)
        with p.expect_response("**/api/chat", timeout=120000) as event:
            p.locator("textarea").press("Enter")
        r = event.value.json()
        print(name, r["reason"])
        p.locator(".reply").nth(int(name == "simple")).wait_for()
        if section:
            assert r["citations"][0]["chunk"]["section"] == section and r["warning"]
            assert r["mode"] == "local"
            if name == "simple":
                assert r["trace"]["context_used"]
        else:
            assert r["action"] == "escalate"
            p.locator("a[href='tel:112']").first.wait_for()
        p.wait_for_timeout(350)
        p.screenshot(path=out / (name + ".png"))
    b.close()
