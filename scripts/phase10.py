"""Local Edge visual, accessibility and product checks. No external providers."""

from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8000/"
OUT = Path("assets/spectrum")
OUT.mkdir(exist_ok=True, parents=True)


def main():
    Path(".local").mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
        p = b.new_page(viewport=dict(width=1440, height=900))
        p.set_default_timeout(45000)
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)[:100]))
        p.on("console", lambda e: errors.append(e.text[:100]) if e.type == "error" else None)
        p.route("**/*", lambda r: r.continue_() if r.request.url.startswith(URL) else r.abort())

        def shot(name):
            folder = Path(".local") if name in {"source", "evidence"} else OUT
            p.screenshot(path=folder / (name + ".jpg"), quality=86)
            print(name, flush=True)

        def width(w):
            p.set_viewport_size({"width": w, "height": 850})

        def btn(name):
            return p.get_by_role("button", name=name, exact=True).first

        def route(dest):
            p.evaluate("d=>location.hash=d", dest)
            p.wait_for_function(
                "d=>document.title.startsWith(d)",
                arg=dict(
                    assistant="Health assistant",
                    knowledge="Knowledge — Explore conditions",
                    evidence="Evidence library",
                    research="Research lab",
                    architecture="How it works",
                    privacy="Trust",
                    about="About",
                    home="Home",
                )[dest.split("/")[0]],
            )
            p.wait_for_timeout(580)

        def send(q):
            p.locator("textarea").fill(q)
            with p.expect_response("**/api/chat", timeout=140000) as call:
                p.locator("textarea").press("Enter")
            assert call.value.request.post_data_json["external"] is False
            r = call.value.json()
            assert not r["trace"].get("provider")
            p.wait_for_timeout(380)
            print(r["action"], r["reason"], flush=True)
            return r

        p.add_init_script(
            """window.samples=[];new MutationObserver(()=>{const x=document.querySelector('[role=progressbar]');if(x)window.samples.push(Number(x.ariaValueNow))}).observe(document,{attributes:true,subtree:true,childList:true})"""
        )
        p.goto(URL, wait_until="commit")
        p.locator(".overture").wait_for(state="attached")
        p.locator(".overture").wait_for(state="detached")
        p.wait_for_timeout(450)
        print(
            p.evaluate(
                """()=>[Math.min(...samples),Math.max(...samples),performance.getEntriesByType('paint').map(x=>[x.name,x.startTime]),performance.getEntriesByType('resource').reduce((s,x)=>s+x.transferSize,0),performance.getEntriesByType('navigation')[0].loadEventEnd]"""
            )
        )
        assert p.evaluate("Math.min(...samples)===0 && Math.max(...samples)===100")
        shot("home")
        if p.locator(".artControl").count():
            p.mouse.move(1000, 330)
            btn("Pause animation").click()
            btn("Play animation").click()
        p.locator("#languages").evaluate("e=>e.scrollIntoView()")
        p.wait_for_timeout(600)
        shot("language")
        p.locator(".atlas").evaluate("e=>e.scrollIntoView()")
        paths = p.locator(".pathList a")
        paths.first.wait_for()
        for i in range(5):
            p.locator(".pathPicker button").nth(i).click()
            assert paths.count() and paths.first.get_attribute("href").startswith("https://")
        p.wait_for_timeout(450)
        shot("network")
        for name in ("boundary", "condition10", "studyIntro"):
            p.locator("." + name).first.evaluate("e=>e.scrollIntoView({block:'center'})")
            p.wait_for_timeout(400)
            shot(name)
        for w in (360, 390, 430, 768, 1024, 1280, 1440, 1920):
            width(w)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), w
        p.evaluate("scrollTo(0,0)")
        width(390)
        p.wait_for_timeout(700)
        shot("mobile")
        assert p.locator(".portrait").evaluate(
            """el=>['::before','::after'].every(pseudo=>{
                const style=getComputedStyle(el,pseudo);
                return parseFloat(style.top) >= parseFloat(style.width)*.48;
            })"""
        )
        btn("Navigation").click()
        p.keyboard.press("Escape")
        width(1440)
        btn("Start a conversation").click()
        p.locator("textarea").wait_for()
        p.wait_for_timeout(500)
        shot("assistant")
        assert send("Compare dengue and malaria symptoms")["action"] == "answer"
        shot("comparison")
        p.locator(".cite10").first.click()
        p.locator("blockquote").first.wait_for()
        p.wait_for_timeout(300)
        shot("source")
        p.keyboard.press("Escape")
        p.locator(".trace summary").first.click()
        assert send("Explain in Hindi")["language"] == "hi"
        assert send("காசநோயின் அறிகுறிகள் என்ன?")["language"] == "ta"
        assert send("What dose should I take?")["action"] == "refuse"
        assert send("I cannot breathe")["action"] == "escalate"
        p.locator('[role=alert] a[href="tel:112"]').wait_for()
        shot("emergency")
        assert send("That was only a test")["reason"] == "CORRECTION"
        btn("Knowledge — Explore conditions").click()

        def check_topic(fragment, topic):
            p.wait_for_url(URL + "#" + fragment)
            p.wait_for_function(
                """name => document.querySelector('.content .row h2')?.textContent === name""",
                arg=topic,
            )

        check_topic("knowledge", "Dengue")
        btn("Malaria").click()
        check_topic("knowledge/malaria", "Malaria")
        p.go_back()
        check_topic("knowledge", "Dengue")
        p.go_forward()
        check_topic("knowledge/malaria", "Malaria")
        btn("Health assistant").click()
        assert p.locator(".thread article").count() == 6
        with p.expect_download() as d:
            btn("Export conversation").click()
        assert len(json.loads(d.value.path().read_bytes())) == 6
        overflow = []
        for dest in [
            "assistant",
            "knowledge/diabetes",
            "evidence",
            "research",
            "architecture",
            "privacy",
            "about",
            "home",
        ]:
            route(dest)
            if dest == "privacy":
                opt = p.locator("button[aria-pressed]").filter(has_text="enable research mode")
                if opt.count():
                    assert opt.first.get_attribute("aria-pressed") == "false"
            if dest == "research":
                p.wait_for_selector(".recharts-wrapper")
                p.wait_for_timeout(1300)
            if dest not in ("home", "assistant"):
                shot(dest.replace("/", "-"))
            for w in (1920, 1440, 1280, 1024, 768, 430, 390, 360):
                width(w)
                p.wait_for_timeout(145)
                if not p.evaluate("document.documentElement.scrollWidth<=innerWidth"):
                    overflow.append([dest, w])
            if dest in ("assistant", "knowledge/diabetes", "research"):
                shot("small-" + dest.replace("/", "-"))
            width(1440)
        print("overflow", overflow, "errors", errors)
        assert p.evaluate("localStorage.length===0&&sessionStorage.length===0")
        p.reload()
        p.wait_for_selector(".opening")
        assert not p.locator(".overture").count()
        p.emulate_media(reduced_motion="reduce")
        route("assistant")
        route("home")
        assert not p.locator(".artControl").count()
        p.emulate_media(reduced_motion="no-preference")
        p.add_init_script(
            """const get=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,...args){return type.startsWith('webgl')?null:get.call(this,type,...args)}"""
        )
        p.goto(URL + "#assistant")
        p.reload()
        route("home")
        assert p.locator(".anatomy canvas:visible").count() == 1
        shot("fallback")
        b.close()
        print("Final errors", errors)
        assert not overflow and not errors


if __name__ == "__main__":
    main()
