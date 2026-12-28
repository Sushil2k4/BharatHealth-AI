"""Replay locally captured synthetic answers in installed browser engines."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import json
import os

folder = Path(".local/release11")
axe = Path(".local/qa11/node_modules/axe-core/axe.min.js")
output = {}
with sync_playwright() as w:
    for name in ["msedge", "chrome", "chromium"]:
        if name == "chromium":
            shell = next(
                (Path(os.environ["LOCALAPPDATA"]) / "ms-playwright").rglob(
                    "chrome-headless-shell.exe"
                )
            )
            b = w.chromium.launch(executable_path=str(shell))
        else:
            b = w.chromium.launch(channel=name)
        p = b.new_page(viewport=dict(width=390, height=844), reduced_motion="reduce")
        p.set_default_timeout(25000)
        result = {"version": b.version}
        output[name] = result
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        records = [json.loads((folder / f"{i}.json").read_text()) for i in range(6)]
        questions = Path("eval/turns10r3.txt").read_text("utf8").splitlines()
        answers = iter(records)
        p.route("**/api/chat", lambda route: route.fulfill(json=next(answers)))
        p.goto("http://127.0.0.1:8000/#assistant")
        field = p.locator("textarea")
        field.wait_for()
        if name == "msedge":
            p.evaluate(axe.read_text(encoding="utf8"))

        def scan(key):
            if name == "msedge":
                result[key] = p.evaluate(
                    """async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes.length,v.nodes[0].target])"""
                )

        scan("opening")
        for i, q in enumerate(questions[5:9] + questions[11:13]):
            field.fill(q)
            field.press("Enter")
            p.locator(".reply").nth(i).wait_for()
        for mode in ("Light", "Dark"):
            p.set_viewport_size(dict(width=390, height=844))
            if mode == "Dark":
                p.get_by_label("Dark mode").first.click()
            p.evaluate("document.fonts.ready")
            p.wait_for_timeout(600)
            assert p.locator('button[aria-label="Copy response"]').evaluate_all(
                "els=>els.length===6 && els.every(el=>el.offsetWidth>=24 && el.offsetHeight>=24)"
            )
            # Check actual hit testing with each control brought into the reading area.
            for button in p.locator('button[aria-label="Copy response"]').all():
                button.evaluate("el=>el.scrollIntoView({behavior:'instant',block:'center'})")
                button.click(trial=True)
            scan(mode)
            p.set_viewport_size(dict(width=1440, height=900))
            scan(mode + "Desktop")
            p.set_viewport_size(dict(width=390, height=844))
            for width in (360, 390, 430, 768, 1024, 1280, 1440, 1920):
                p.set_viewport_size(dict(width=width, height=844))
                p.wait_for_timeout(90)
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
        p.set_viewport_size(dict(width=390, height=844))
        p.locator(".readingIndex button").first.click()
        p.locator(".turnList").wait_for()
        scan("drawer")
        assert p.locator(".turnList button:not(.icon)").count() == 6
        p.locator(".turnList button:not(.icon)").nth(1).click()
        p.wait_for_timeout(300)
        assert p.locator("article").nth(1).evaluate("el=>document.activeElement===el")
        btn = p.locator("article").nth(1).locator(".education>p .cite10")
        btn.click()
        assert (
            p.locator(".source10 mark").inner_text() == records[1]["citations"][0]["chunk"]["text"]
        )
        scan("source")
        p.keyboard.press("Escape")
        p.locator(".source10").wait_for(state="detached")
        p.locator(".readingIndex button").last.click()
        p.wait_for_timeout(220)
        p.screenshot(path=folder / (name + "-dark.jpg"))
        p.evaluate("()=>{navigator.clipboard.writeText=()=>Promise.reject(new Error())}")
        p.get_by_label("Copy response").last.click()
        p.get_by_text("Copy unavailable").last.wait_for()
        with p.expect_download() as d:
            p.get_by_role("button", name="Export conversation").first.click()
        rows = json.loads(d.value.path().read_bytes())
        assert [x["id"] for x in rows[1]["sources"]] == [x["id"] for x in records[1]["citations"]]
        p.get_by_role("button", name="New conversation", exact=True).first.click()
        assert not p.locator(".readingIndex").count()
        p.unroute("**/api/chat")
        p.route("**/api/chat", lambda route: route.fulfill(json={"invalid": "response"}))
        field.fill("Hello")
        field.press("Enter")
        p.locator(".failedTurn").wait_for()
        assert not errors, errors
        print(name, result, flush=True)
        (folder / "access.json").write_text(json.dumps(output, indent=2))
        b.close()
        assert not any(value for key, value in result.items() if key != "version"), result
