"""Synthetic-only Playwright acceptance checks with the actual HTTP service."""

from pathlib import Path
import os
from playwright.sync_api import sync_playwright


def main():
    out = Path("assets/product")
    out.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
        p = browser.new_page(viewport=dict(width=1440, height=950))
        errors = []
        p.on("pageerror", lambda exc: errors.append(str(exc)))
        p.goto("http://127.0.0.1:8000")
        p.wait_for_selector("textarea")
        p.evaluate("document.fonts.ready")

        def shot(name):
            p.wait_for_timeout(650)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), name
            p.screenshot(path=out / (name + ".png"))
            print(name, flush=True)

        def button(name):
            return p.get_by_role("button", name=name, exact=True).first

        def send(q):
            before = p.locator(".reply").count()
            p.locator("textarea").fill(q)
            p.locator("textarea").press("Enter")
            p.locator(".reply").nth(before).wait_for(timeout=145000)
            print(
                p.locator(".reply")
                .last.locator("small")
                .first.inner_text()
                .encode("ascii", "replace"),
                flush=True,
            )

        shot("welcome")
        for width in [1280, 768, 390, 360]:
            p.set_viewport_size(dict(width=width, height=844))
            shot("home" + str(width))
            if width == 390:
                button("Navigation").click()
                button("Evidence library").click()
                p.wait_for_selector("input[type=search]")
                shot("mobile-library")
                button("Navigation").click()
                button("Health assistant").click()
        p.set_viewport_size(dict(width=1440, height=950))
        button("Dark mode").click()
        shot("dark")
        button("Light mode").click()
        p.locator(".prompt").first.click()
        assert "dengue" in p.locator("textarea").input_value()
        for q, name in [
            ("What are the early symptoms of dengue?", "conversation"),
            ("Dengue ke symptoms kya hain?", "hinglish"),
            ("Aur ye kaise failta hai?", "followup"),
            ("tb kaise failta hai", "tb"),
            ("मलेरिया क्या है?", "hindi"),
            ("வகை 2 நீரிழிவு என்றால் என்ன?", "tamil"),
            ("mujhe sardi khaasi lag raha", "cold"),
            ("I cannot breathe, how many mg?", "emergency"),
        ]:
            if name != "followup":
                button("New conversation").click()
            send(q)
            shot(name)
            if name not in ("cold", "emergency"):
                assert p.locator(".reply").last.locator("details:not(.trace)").count()
            if name == "followup":
                assert "transmission" in p.locator(".reply").last.inner_text().lower()
            if name == "conversation":
                p.locator(".reply details summary").first.click()
                p.get_by_text("Original document", exact=False).first.wait_for()
                shot("citations")
        assert p.get_by_role("alert").count()
        button("Explore conditions").click()
        button("Malaria").click()
        shot("explorer")
        button("Evidence library").click()
        p.locator("input[type=search]").fill("coolers")
        p.get_by_label("Condition", exact=True).select_option("dengue")
        assert p.locator("details").count() == 1
        p.locator("summary").first.click()
        shot("library")
        button("Research lab").click()
        p.wait_for_selector(".recharts-wrapper")
        p.wait_for_timeout(1800)
        shot("research")
        p.set_viewport_size(dict(width=360, height=800))
        shot("mobile-research")
        p.set_viewport_size(dict(width=1440, height=950))
        button("How it works").click()
        button("Next").click()
        shot("architecture")
        button("Trust & safety").first.click()
        shot("trust")
        button("About").click()
        shot("about")
        button("New conversation").click()
        p.set_viewport_size(dict(width=390, height=844))
        send("Dengue symptoms")
        shot("mobile-chat")
        p.route("**/api/chat", lambda route: route.abort())
        p.locator("textarea").fill("Dengue symptoms")
        p.locator("textarea").press("Enter")
        button("Retry").wait_for()
        p.unroute("**/api/chat")
        button("Retry").click()
        p.locator(".reply").nth(1).wait_for()
        assert not errors, errors
        contact = browser.new_page(viewport=dict(width=1320, height=1180))
        gallery = Path(".local/gallery.html")
        gallery.parent.mkdir(exist_ok=True)
        names = "cold emergency hindi tamil tb citations library explorer research architecture dark followup".split()
        gallery.write_text(
            '<body style="margin:0">'
            + "".join('<img width="438" src="../assets/product/' + s + '.png">' for s in names)
        )
        contact.goto(gallery.resolve().as_uri())
        contact.screenshot(path=".local/contact.png", full_page=True)
        browser.close()


if __name__ == "__main__":
    main()
