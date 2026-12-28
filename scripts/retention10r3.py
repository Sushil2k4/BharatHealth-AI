"""UI stress replay of private synthetic captures from scripts/reading.py after."""

import json
from pathlib import Path
from playwright.sync_api import sync_playwright

folder = Path(".local/r3/after")
records = json.loads((folder / "trace.json").read_text())
with sync_playwright() as w:
    b = w.chromium.launch(channel="msedge")
    p = b.new_page(
        viewport=dict(width=1280, height=860), accept_downloads=True, reduced_motion="reduce"
    )
    sent = []
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("console", lambda e: errors.append(e.text) if e.type == "error" else None)
    sequence = records[:14] + [records[4]] * 85 + [records[-1]]

    def serve(route):
        req = route.request.post_data_json
        expected = sequence[len(sent)]
        assert req["text"] == expected[1]["text"] and not req["external"]
        sent.append(req)
        route.fulfill(json=expected[2])

    p.route("**/api/chat", serve)
    p.goto("http://127.0.0.1:8000/#assistant")
    field = p.locator("textarea")

    def snap(name):
        p.screenshot(path=folder / (name + ".jpg"))

    for n, (_, req, r) in enumerate(sequence, 1):
        field.fill(req["text"])
        field.press("Enter")
        if n == 5:
            field.press("Enter")
        p.locator(".reply").nth(n - 1).wait_for()
        if n in [5, 7, 8, 9, 12, 13]:
            p.locator("article").last.evaluate("a=>a.scrollIntoView()")
            p.wait_for_timeout(180)
            snap("read" + str(n))
        if n == 9:
            assert p.locator("article").last.locator(".bibliography li").count() == 2
            assert p.locator("article").last.locator(".cite10").count() == 4
        if n == 99:
            p.set_viewport_size(dict(width=390, height=844))
            p.locator(".readingIndex button").first.click()
            p.locator(".turnList button:not(.icon)").nth(7).click()
            p.wait_for_timeout(250)
            assert p.locator("article").nth(7).evaluate("a=>a===document.activeElement")
            snap("mobile")

            # Sample actual computed text and background colors in each theme.
            def palette():
                return p.evaluate("""() => {
                const b=document.querySelector('.bubble'), nav=document.querySelector('.readingIndex')
                const css=getComputedStyle(nav)
                return [getComputedStyle(b).color,css.backgroundColor,getComputedStyle(nav.querySelector('button')).color]
                }""")

            print("Light", palette())
            p.get_by_label("Dark mode").first.click()
            p.locator(".readingIndex button").first.click()
            p.wait_for_timeout(350)
            snap("index")
            print("Dark", palette())
            p.keyboard.press("Escape")
            ref = p.locator("article").nth(7).locator(".references button").nth(1)
            ref.click()
            assert (
                p.locator(".source10 mark").inner_text()
                == records[7][2]["citations"][1]["chunk"]["text"]
            )
            p.keyboard.press("Escape")
            assert ref.evaluate("r=>r===document.activeElement")
            p.locator(".readingIndex button").last.click()
            field.fill("line\n" * 12)
            assert field.evaluate("el=>el.offsetHeight>65 && el.offsetHeight<=170")
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            p.get_by_label("Light mode").first.click()
    assert len(sent) == 100 and p.locator(".thread article").count() == 100
    assert sent[7]["memory"]["comparison"] == [x["id"] for x in records[5][2]["citations"]]
    p.locator("[role=alert] a[href='tel:112']").wait_for()
    p.wait_for_timeout(300)
    snap("emergency100")
    with p.expect_download() as event:
        p.get_by_role("button", name="Export conversation").first.click()
    data = json.loads(event.value.path().read_bytes())
    assert len(data) == 100
    for entry, (_, req, r) in zip(data, sequence, strict=True):
        assert entry["answer"] == r["text"] and entry["question"] == req["text"]
        assert [x["id"] for x in entry["sources"]] == [x["id"] for x in r["citations"]]
    assert p.evaluate("localStorage.length===0 && sessionStorage.length===0")
    assert not errors, errors
    print(
        "100 simulated replies, export, ordered sources, keyboard focus, theme and emergency passed"
    )
    b.close()
