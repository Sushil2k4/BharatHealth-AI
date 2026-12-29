"""Public mobile capture pass. No alteration of the live document."""

from capture import WEB, questions, shot, sync_playwright

with sync_playwright() as w:
    browser = w.chromium.launch(channel="msedge")
    p = browser.new_page(
        viewport=dict(width=428, height=862), device_scale_factor=2.75, reduced_motion="reduce"
    )
    p.goto(WEB + "#assistant")
    box = p.locator("textarea")
    box.wait_for()
    shot(p, "portrait")
    for name, question in questions[:2]:
        box.fill(question)
        if name == "pair":
            shot(p, "composing")
        with p.expect_response("**/api/chat") as turn:
            box.press("Enter")
        assert turn.value.json()["action"] == "answer"
        p.locator(".thread article").last.locator(".reply").wait_for()
        p.wait_for_timeout(550)
        if name == "focus":
            p.locator(".thread article").last.evaluate(
                "el=>el.scrollIntoView({block:'start',behavior:'instant'})"
            )
            p.wait_for_timeout(570)
        shot(p, name + "phone")
    p.locator(".thread article").last.locator(".cite10").first.click()
    p.locator(".source10 mark").wait_for()
    shot(p, "refphone")
    browser.close()
