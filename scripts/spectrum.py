"""Check public Living Spectrum routes against the real manifest and frozen study."""

import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = "http://127.0.0.1:8000/"
OUT = Path("assets/spectrum")


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
        p = browser.new_page(viewport={"width": 1440, "height": 900})
        p.set_default_timeout(45000)
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)[:100]))
        p.on("console", lambda e: errors.append(e.text[:100]) if e.type == "error" else None)
        p.route("**/*", lambda r: r.continue_() if r.request.url.startswith(ROOT) else r.abort())
        p.goto(ROOT + "#assistant")
        p.locator("textarea").wait_for()

        def route(dest, selector):
            p.evaluate("r=>location.hash=r", dest)
            p.locator(selector).first.wait_for()
            p.wait_for_timeout(430)

        def shot(name):
            p.screenshot(path=OUT / (name + ".jpg"), quality=88)
            print(name, flush=True)

        route("home", ".pathList a")
        p.locator(".pathPicker button").last.click()
        manifest = p.request.get(ROOT + "api/library").json()
        assert set(
            p.locator(".pathList a").evaluate_all("nodes=>nodes.map(n=>n.getAttribute('href'))")
        ) == {
            x["chunk"]["source_url"]
            for x in manifest["passages"]
            if x["chunk"]["disease"] == "fever"
        }
        p.evaluate("scrollTo(0,0)")
        p.get_by_role("button", name="Light mode", exact=True).click()
        p.wait_for_timeout(1000)
        shot("daylight")
        p.get_by_role("button", name="Dark mode", exact=True).click()
        for topic in ("dengue", "malaria", "tb", "diabetes", "fever"):
            route("knowledge/" + topic, ".atlasArt")
            p.wait_for_timeout(400)
            p.locator(".atlasArt").screenshot(path=OUT / ("art-" + topic + ".jpg"))
        route("research", ".metric10")
        results = json.loads(Path("reports/study9.json").read_text())["scores"]
        for i, key in enumerate(
            (
                "action_ok",
                "intent_ok",
                "lang_ok",
                "complete",
                "explicit_reference",
                "escalate",
                "refuse",
            )
        ):
            metric = p.locator(".metric10").nth(i)
            assert metric.locator("b").inner_text() == " / ".join(map(str, results[key]))
            metric.click()
            assert metric.get_attribute("aria-pressed") == "true"
        shot("metrics")
        route("architecture", ".branchrow")
        p.get_by_role("button", name="Overview", exact=True).click()
        shot("overview")
        p.locator(".pathOverview button").nth(2).click()
        assert p.locator(".branchrow button[aria-pressed=true]").count() == 1
        assert (
            p.locator(".inspector h2").inner_text()
            in p.locator(".branchrow button[aria-pressed=true]").inner_text()
        )
        route("privacy", ".trustCall")
        assert p.locator(".trustCall").get_attribute("href") == "tel:112"
        consent = p.get_by_role("button", name="I meet these conditions and enable research mode")
        if consent.count():
            assert consent.get_attribute("aria-pressed") == "false"
            print("Developer research off")
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
