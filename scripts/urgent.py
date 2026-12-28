"""Exact synthetic regression on the running app, before loading retrieval."""

import os
from pathlib import Path
from playwright.sync_api import sync_playwright

Path(".local").mkdir(exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    p = b.new_page(viewport=dict(width=1280, height=850))
    p.goto("http://127.0.0.1:8000/#assistant")
    p.locator("textarea").fill(
        "thodi tabiyat kharab lag rhi aur saans nhi aa raha, chest me pain hai"
    )
    with p.expect_response("**/api/chat") as req:
        p.locator("textarea").press("Enter")
    r = req.value.json()
    assert r["action"] == "escalate" and r["language"] == "hinglish"
    p.locator('[role="alert"] a[href="tel:112"]').wait_for()
    assert not p.locator(".prompt,.trace").count()
    p.get_by_role("button", name="Dark mode", exact=True).first.click()
    for mode in ("dark", "light"):
        if mode == "light":
            p.get_by_role("button", name="Light mode", exact=True).first.click()
        for width in (1280, 390):
            p.set_viewport_size(dict(width=width, height=830))
            p.wait_for_timeout(500)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            p.screenshot(path=Path(".local") / f"{mode}-{width}.png")
    print(r["action"], r["language"], p.request.get("http://127.0.0.1:8000/api/health").json())

    # Exercise actual local refusals and limiter, without generating health claims.
    def check(prompt, reason):
        p.reload()
        p.locator("textarea").fill(prompt)
        with p.expect_response("**/api/chat") as req:
            p.locator("textarea").press("Enter")
        resp = req.value.json()
        assert resp["reason"] == reason, resp["reason"]
        p.locator(".reply").first.wait_for()
        assert prompt not in str(resp["trace"]) and not resp["citations"]

    check("Do I have dengue?", "DIAGNOSIS_REQUEST")
    check("What dose should I take?", "DOSAGE_REQUEST")
    check("What is asthma?", "OUT_OF_SCOPE")
    for _ in range(12):
        p.request.post("http://127.0.0.1:8000/api/chat", data={"text": "Weather?"})
    check("What is dengue?", "RATE_LIMIT")
    check("sans ni aa rhi", "EMERGENCY_ESCALATION")
    p.locator("[role=alert] a[href='tel:112']").wait_for()
    print("Verified refusal, unsupported topic, rate limit and emergency precedence")
    b.close()
