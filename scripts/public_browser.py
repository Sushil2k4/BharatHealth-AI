"""Isolated Edge sessions. No personal prompts, stored auth or external link clicks."""

import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

base = (
    "https://bharathealth-ai.vercel.app/"
    if "--production" in sys.argv
    else "http://127.0.0.1:4173/"
)
out = Path(".local/public12") / urlsplit(base).hostname
out.mkdir(parents=True, exist_ok=True)
bad = re.compile(
    r"mishra|divyansh|robinsha|research team|university|faculty guide|registration number|student id|final.year project|localhost|live example",
    re.I,
)
live = "--live" in sys.argv
if live:
    out = Path(".local/live121/site")
    out.mkdir(exist_ok=True, parents=True)
routes = dict(
    home=".cover",
    assistant="textarea" if live else ".exampleDesk",
    knowledge=".shelf",
    evidence=".documents",
    research=".studyLead",
    architecture=".routeMap",
    privacy=".urgentLink",
    about=".lastLeaf",
)


def run(b, width, height):
    p = b.new_page(viewport=dict(width=width, height=height))
    p.set_default_timeout(20000)
    errors = []
    seen = set()
    p.on("pageerror", lambda e: errors.append(str(e)[:155]))
    p.on("console", lambda m: errors.append(m.text[:155]) if m.type == "error" else None)
    p.on(
        "request",
        lambda r: errors.append(urlsplit(r.url).path[:100])
        if r.method != "GET" or (not r.url.startswith((base, "data:", "blob:"))) or "/api/" in r.url
        else seen.add(urlsplit(r.url).path),
    )
    p.on(
        "response",
        lambda r: errors.append((r.status, urlsplit(r.url).path)) if r.status >= 400 else None,
    )

    def check(label):
        p.evaluate("document.fonts.ready")
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), label
        if not live:
            assert not p.locator("textarea").count()
        assert not bad.search(p.locator("body").inner_text()), label
        assert not errors, errors

    def shot(label):
        p.wait_for_timeout(350)
        p.screenshot(path=out / f"{label}-{width}.jpg", quality=90)

    response = p.goto(base)
    assert response and response.ok
    if base.startswith("https:"):
        assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
        assert response.headers["x-frame-options"] == "DENY"
    assert (
        p.locator("link[rel=canonical]").get_attribute("href")
        == "https://bharathealth-ai.vercel.app/"
    )
    p.locator(".cover").wait_for()
    p.locator("[role=progressbar]").wait_for(state="hidden")
    p.locator(".pause").wait_for(timeout=15000)
    p.locator(".leafSlot canvas").wait_for()
    print(width, "animated cover", p.locator(".pause").is_visible(), flush=True)
    shot("home")
    p.emulate_media(reduced_motion="reduce")
    p.locator(".caseDesk .press").click()
    p.locator(".proof mark").wait_for()
    for route, selector in routes.items():
        p.goto(base + "#" + route)
        p.reload()
        p.locator(selector).first.wait_for()
        if route == "knowledge":
            assert p.locator(".shelf button").count() == 5
            for i in range(5):
                p.locator(".shelf button").nth(i).click()
                p.locator(".volumeReading").wait_for()
                check("volume" + str(i))
                p.locator(".volumeText .rule").first.click()
        if route == "research":
            p.locator(".studyLead .tabs button").last.click()
            p.get_by_text("Reproduce this run").wait_for()
            assert p.locator(".recharts-wrapper").count()
            assert "unavailable" not in p.locator("#mainContent").inner_text().lower()
            shot("research")
        if route == "evidence":
            p.locator("input").first.fill("dengue")
            p.locator(".documents summary").first.click()
            p.locator(".detail a").first.wait_for()
        if route == "architecture":
            for button in p.locator(".examples button").all():
                button.click()
            assert "unavailable" not in p.locator(".routeMap").inner_text().lower()
        if route == "about":
            p.locator(".lastLeaf").scroll_into_view_if_needed()
            shot("about")
        check(route)
        print(width, route, flush=True)
    p.goto(base + "#assistant")
    if live:
        p.locator("textarea").wait_for()
        assert not p.locator("[data-scene]").count()
        shot("composer")
        p.get_by_label("Dark mode").first.click()
        check("live")
        assert all(
            any(s.endswith(ext) for s in seen) for ext in [".woff2", ".css", ".js", ".webp", ".svg"]
        )
        p.close()
        return
    p.locator(".exampleDesk").wait_for()
    shot("demo")
    p.get_by_label("Dark mode").first.click()
    assert p.evaluate("document.documentElement.classList.contains('dark')")
    keys = p.locator("[data-scene]").evaluate_all("els=>els.map(e=>e.dataset.scene)")
    assert len(keys) == 10
    total = 0
    citations = 0
    for key in keys:
        p.locator(f'[data-scene="{key}"]').click()
        while True:
            p.locator(".continueDemo").wait_for()
            check(key)
            total += 1
            article = p.locator(".thread article").last
            if key == "emergency":
                assert article.locator('.emergency a[href="tel:112"]').count() == 1
                assert "Simulated emergency" in article.inner_text()
            else:
                article.locator(".trace summary").click()
                article.locator(".trace summary").click()
            refs = article.locator(".cite10")
            for button in refs.all():
                button.focus()
                button.press("Enter")
                source = p.locator(".source10")
                source.wait_for()
                assert button.get_attribute("data-passage") in source.inner_text()
                assert source.locator("mark").inner_text() and source.locator("a").get_attribute(
                    "href"
                ).startswith("https://")
                citations += 1
                p.keyboard.press("Escape")
                source.wait_for(state="detached")
            if key == "compare" and p.locator("article").count() == 3:
                article.locator("table").wait_for()
                article.evaluate("el=>el.scrollIntoView()")
                shot("comparison")
                p.locator(".readingIndex button").first.click()
                p.locator(".turnList button:not(.icon)").first.click()
                p.locator(".readingIndex button").last.click()
            if not p.locator("[data-next]").count():
                break
            p.locator("[data-next]").click()
        p.locator(".continueDemo .rule").click()
    assert total == 19
    check("end")
    assert all(
        any(s.endswith(ext) for s in seen) for ext in [".woff2", ".css", ".js", ".webp", ".svg"]
    )
    print(width, total, citations, len(seen), "resources", flush=True)
    p.close()


with sync_playwright() as w:
    browser = w.chromium.launch(channel="msedge")
    for dimensions in [(1440, 900), (390, 844)]:
        run(browser, *dimensions)
    browser.close()
