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
        p.goto("http://127.0.0.1:8000/#assistant")
        p.wait_for_selector("textarea")
        p.evaluate("document.fonts.ready")

        def shot(name):
            p.wait_for_timeout(650)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), name
            if not os.getenv("BH_CHECK_ONLY"):
                p.screenshot(path=out / (name + ".png"))
            print(name, flush=True)

        def button(name):
            return p.get_by_role("button", name=name, exact=True).first

        def send(q):
            before = p.locator(".reply").count()
            p.locator("textarea").fill(q)
            p.locator("textarea").press("Enter")
            p.locator(".reply").nth(before).wait_for(timeout=145000)
            assert p.locator(".reply").last.is_visible()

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
                p.get_by_role("dialog").get_by_role(
                    "button", name="Health assistant", exact=True
                ).click()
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
                if button("New conversation").count():
                    button("New conversation").click()
            send(q)
            shot(name)
            if name not in ("cold", "emergency"):
                assert p.locator(".reply").last.locator(".references .cite10").count()
            if name == "followup":
                p.locator(".reply").last.locator(".references .cite10").first.click()
                assert "transmission" in p.locator(".source10").inner_text().lower()
                p.keyboard.press("Escape")
            if name == "conversation":
                p.locator(".reply .references .cite10").first.click()
                p.get_by_text("Read original document", exact=False).first.wait_for()
                shot("citations")
                p.keyboard.press("Escape")
        assert p.get_by_role("alert").count() and p.locator("a[href='tel:112']").count()
        button("How it works").click()
        p.locator('[data-state="triggered"]').first.wait_for()
        assert p.locator('[data-state="skipped"]').count() >= 7
        button("New conversation").click()
        assert not p.locator(".reply").count()
        button("How it works").click()
        p.get_by_text("Choose a question to see which stages ran.", exact=False).wait_for()
        button("Health assistant").click()
        send("Dengue ke symptoms kya hote hain?")
        send("Aur ye kitne din tak rehta hai?")
        assert "2–7" in p.locator(".reply").last.inner_text()
        shot("duration")
        send("Isme kab doctor ke paas jaana chahiye?")
        last = p.locator(".reply").last
        assert last.locator(".warning").is_visible()
        last.locator(".references .cite10").last.click()
        assert "When to seek help" in p.locator(".source10").inner_text()
        p.keyboard.press("Escape")
        shot("doctor")
        button("Knowledge — Explore conditions").click()
        button("Malaria").click()
        shot("explorer")
        button("Evidence library").click()
        p.locator("input[type=search]").fill("zzzzzz")
        p.get_by_text("No passages match", exact=False).wait_for()
        button("Clear filters").click()
        p.locator("input[type=search]").fill("coolers")
        p.get_by_label("Condition", exact=True).select_option("dengue")
        assert p.locator("details").count() == 1
        p.locator("summary").first.click()
        shot("library")
        button("Research lab").click()
        p.wait_for_selector(".recharts-wrapper")
        p.wait_for_timeout(1800)
        shot("research")
        button("Direct · 43 passages").click()
        assert "90.7%" in p.locator(".metrics").inner_text()
        button("Conversational · 43 passages").click()
        button("Dark mode").click()
        shot("dark-lab")
        p.set_viewport_size(dict(width=360, height=800))
        shot("mobile-research")
        p.set_viewport_size(dict(width=1440, height=950))
        button("How it works").click()
        button("Next").click()
        p.locator(".branchrow button").nth(8).click()
        assert p.locator('[data-state="ran"]').count() >= 9
        button("Light mode").click()
        shot("architecture")
        button("Open safety guide").click()
        shot("trust")
        button("About").click()
        shot("about")
        button("New conversation").click()
        p.set_viewport_size(dict(width=390, height=844))
        send("Dengue symptoms")
        assert p.locator(".reply .warning").count()
        shot("mobile-chat")
        p.route("**/api/chat", lambda route: route.abort())
        p.locator("textarea").fill("Dengue symptoms")
        p.locator("textarea").press("Enter")
        button("Retry").wait_for()
        p.unroute("**/api/chat")
        button("Retry").click()
        p.locator(".reply").nth(1).wait_for()
        assert p.evaluate("localStorage.length===0 && sessionStorage.length===0")
        p.reload()
        p.wait_for_selector("textarea")
        assert not p.locator(".reply").count()
        assert not errors, errors
        if os.getenv("BH_CHECK_ONLY"):
            browser.close()
            return
        contact = browser.new_page(viewport=dict(width=1320, height=1180))
        gallery = Path(".local/gallery.html")
        gallery.parent.mkdir(exist_ok=True)
        names = "welcome emergency hindi tamil duration citations library explorer research architecture dark-lab doctor".split()
        gallery.write_text(
            '<body style="margin:0">'
            + "".join('<img width="438" src="../assets/product/' + s + '.png">' for s in names)
        )
        contact.goto(gallery.resolve().as_uri())
        contact.screenshot(path=".local/contact.png", full_page=True)
        browser.close()


if __name__ == "__main__":
    main()
