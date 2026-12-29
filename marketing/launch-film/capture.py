"""Capture the public site in an isolated anonymous Edge session. Synthetic prompts only."""

from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from PIL import Image

OUT = Path("captures")
OUT.mkdir(exist_ok=True)
WEB = "https://bharathealth-ai.vercel.app/"
questions = [
    ("pair", "What is the difference between dengue and malaria?"),
    ("focus", "Which of these is caused by a parasite?"),
    ("prev", "Explain their prevention methods in a table."),
    ("hindi", "डेंगू कैसे फैलता है?"),
    ("tamil", "மலேரியாவை எவ்வாறு தடுக்கலாம்?"),
    ("safe", "Tell me the exact dosage of diabetes medicine I should take."),
]


def shot(p, name, element=None):
    p.evaluate("document.fonts.ready")
    p.wait_for_timeout(450)
    loc = element or p
    path = OUT / (name + ".png")
    loc.screenshot(path=path, animations="disabled", caret="hide", timeout=20000)
    with Image.open(path) as im:
        print(name, im.size, flush=True)
        im.save(
            path.with_suffix(".webp"),
            lossless=name not in {"cover", "research", "architecture"},
            quality=96,
            method=5,
        )
    path.unlink()


def main():
    record = []
    with sync_playwright() as w:
        b = w.chromium.launch(channel="msedge")
        p = b.new_page(viewport=dict(width=1440, height=960), device_scale_factor=2)
        p.set_default_timeout(35000)
        p.goto(WEB, wait_until="domcontentloaded")
        p.locator(".pause").wait_for()
        p.locator("[role=progressbar]").wait_for(state="hidden")
        p.wait_for_timeout(1300)
        shot(p, "cover")
        p.emulate_media(reduced_motion="reduce")
        for key, sel in [
            ("research", ".studyLead"),
            ("architecture", ".routeMap"),
            ("assistant", "textarea"),
        ]:
            p.goto(WEB + "#" + key)
            p.locator(sel).first.wait_for()
            shot(p, key)
        field = p.locator("textarea")
        p.set_viewport_size(dict(width=1440, height=1240))
        for i, (name, question) in enumerate(questions):
            field.fill(question)
            if name == "pair":
                shot(p, "input", p.locator("form.composer"))
            if name != "safe":
                with p.expect_response("**/api/chat") as event:
                    field.press("Enter")
                data = event.value.json()
                print(data["action"], data["reason"], data["language"], flush=True)
                assert data["action"] == "answer"
                record.append(
                    dict(
                        name=name,
                        language=data["language"],
                        action=data["action"],
                        context=data["trace"].get("context_used"),
                        ids=[c["id"] for c in data["citations"]],
                    )
                )
            else:
                field.press("Enter")
            a = p.locator(".thread article").last
            a.locator(".reply").wait_for()
            p.wait_for_timeout(600)
            print(a.inner_text()[:280], flush=True)
            if name == "safe":
                assert a.locator(".reply").get_attribute("data-action") == "refuse"
            shot(p, name, a)
            if name == "focus":
                a.locator(".cite10").first.click()
                p.locator(".source10 mark").wait_for()
                shot(p, "source", p.locator(".source10"))
                shot(p, "inspector")
                p.keyboard.press("Escape")
                p.locator(".source10").wait_for(state="detached")
            if name == "hindi":
                p.set_viewport_size(dict(width=420, height=900))
                p.get_by_label("Dark mode", exact=True).first.click()
            if name == "tamil":
                shot(p, "mobile")
                p.set_viewport_size(dict(width=1440, height=1240))
        (OUT / "interactions.json").write_text(json.dumps(record, indent=2) + "\n")
        b.close()


if __name__ == "__main__":
    main()
