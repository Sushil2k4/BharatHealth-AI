"""Local Edge checks for the publication. Screens containing excerpts stay private."""

import json
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000/"
OUT = Path(".local/r2after")
OUT.mkdir(parents=True, exist_ok=True)
errors = []
metrics = {}
routes = dict(
    assistant=".desk",
    knowledge=".shelf",
    evidence=".documents",
    research=".studyLead",
    architecture=".routeMap",
    about=".scriptsArt",
    privacy=".urgentLink",
    home=".cover",
)
sizes = [1920, 1440, 1280, 1024, 768, 430, 390, 360]


def capture(p, name):
    p.screenshot(path=OUT / (name + ".jpg"), quality=89)


def check(p):
    p.on("pageerror", lambda err: errors.append(str(err)[:120]))
    p.on("console", lambda msg: errors.append(msg.text[:130]) if msg.type == "error" else None)


def go(p, route, selector):
    p.evaluate("r=>{location.hash=r;scrollTo(0,0)}", route)
    p.wait_for_selector(selector)
    p.evaluate("document.fonts.ready")


def layouts(b):
    p = b.new_page(reduced_motion="reduce")
    check(p)
    p.goto(BASE + "#assistant")
    for route, selector in routes.items():
        go(p, route, selector)
        if route == "research":
            p.wait_for_selector(".recharts-wrapper")
        for w in sizes:
            p.set_viewport_size(dict(width=w, height=900 if w > 768 else 842))
            p.wait_for_timeout(180)
            extra = p.evaluate("document.documentElement.scrollWidth-innerWidth")
            if extra > 0:
                errors.append([route, w, extra])
            if w in [1440, 390]:
                capture(p, route + str(w))
        print("Checked", route, flush=True)
    assert not p.locator("canvas.leaves").count()
    for v in ["voices", "examination", "limits", "atlas", "finding", "closing"]:
        p.evaluate("v=>document.querySelector('.'+v).scrollIntoView()", v)
        capture(p, v + "390")
    p.set_viewport_size(dict(width=1440, height=900))
    for v in ["voices", "examination", "limits", "atlas", "finding", "closing"]:
        p.evaluate("v=>document.querySelector('.'+v).scrollIntoView()", v)
        capture(p, v + "1440")
    p.locator(".voiceIndex button").last.click()
    p.locator(".voices .press").click()
    assert "டெங்கு" in p.locator("textarea").input_value()
    p.go_back()
    p.wait_for_selector(".cover")
    p.go_forward()
    p.wait_for_selector("textarea")
    go(p, "knowledge", ".shelf")
    for v in ["dengue", "malaria", "tb", "diabetes", "fever"]:
        go(p, "knowledge/" + v, ".topics[data-disease=" + v + "]")
        p.locator(".frontispiece nav button").first.click()
        assert p.evaluate("document.activeElement.id") == "chapter-0"
        p.evaluate("window.scrollTo(0,0)")
        capture(p, "volume-" + v)
        if v == "diabetes":
            capture(p, "detail")
        p.get_by_label("Summary language").select_option("ta")
        p.set_viewport_size(dict(width=360, height=820))
        if p.evaluate("document.documentElement.scrollWidth>innerWidth"):
            errors.append(v)
        p.get_by_label("Summary language").select_option("en")
        p.set_viewport_size(dict(width=1440, height=900))
    go(p, "research", ".studyLead")
    for i, r in enumerate(["56.82", "68.18", "77.27"]):
        p.locator(".studyLead button").nth(i).click()
        assert r in p.locator(".studyLead").inner_text()
    assert p.locator(".dataAlternative").count() == 4
    for width in [1440, 360]:
        p.set_viewport_size(dict(width=width, height=870))
        for index in range(6):
            p.locator(".plateSelector button").nth(index).click()
            p.evaluate("document.querySelector('.exhibit').scrollIntoView({block:'center'})")
            if p.evaluate("document.documentElement.scrollWidth>innerWidth"):
                errors.append(["plate", index, width])
            if index == 0:
                assert p.locator(".corpusBars>div>span").evaluate_all(
                    "counts=>counts.every(n=>n.offsetHeight<1.6*parseFloat(getComputedStyle(n).fontSize))"
                )
            capture(p, f"plate{index}-{width}")
    go(p, "architecture", ".track")
    for width in [360, 768, 851, 1024, 1440]:
        p.set_viewport_size(dict(width=width, height=866))
        p.wait_for_timeout(250)
        p.evaluate("document.querySelector('.track').scrollIntoView({block:'center'})")
        capture(p, "plot" + str(width))
        overlap = p.locator(
            ".track button"
        ).evaluate_all("""items=>{
          const a=items.map(n=>n.getBoundingClientRect());
          return a.flatMap((r,i)=>a.map((s,j)=>i<j&&r.left<s.right&&s.left<r.right&&r.top<s.bottom&&s.top<r.bottom?[i,j]:null).filter(Boolean))}""")
        if overlap:
            errors.append(["overlap", width, overlap])
    go(p, "not-a-page", ".lostEdition")
    assert "not-a-page" not in p.locator(".lostEdition").inner_text()
    p.locator(".lostEdition .press").click()
    p.locator(".shelf").wait_for()
    p.close()


def wait_for_frame(page, condition):
    # Poll from Python. Playwright's in-page polling can require unsafe-eval.
    for _ in range(100):
        frame = page.evaluate("window.coverFrame")
        if frame and condition(frame):
            return
        page.wait_for_timeout(50)
    raise AssertionError(f"Unexpected final cover frame {frame}")


def opening(b):
    for w in (1440, 390):
        p = b.new_page(viewport=dict(width=w, height=900 if w == 1440 else 842))
        check(p)
        p.add_init_script("""window.log={lcp:0,cls:0,progress:[],blocking:0};
  new PerformanceObserver(r=>r.getEntries().forEach(e=>log.lcp=e.startTime)).observe({type:'largest-contentful-paint',buffered:true});
  new PerformanceObserver(r=>r.getEntries().forEach(e=>{if(!e.hadRecentInput)log.cls+=e.value})).observe({type:'layout-shift',buffered:true});
  new PerformanceObserver(r=>r.getEntries().forEach(e=>log.blocking+=Math.max(0,e.duration-50))).observe({type:'longtask',buffered:true});
  new MutationObserver(()=>{let node=document.querySelector('[role=progressbar]');if(node)log.progress.push(+node.getAttribute('aria-valuenow'))}).observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['aria-valuenow']})""")

        # Limit test instrumentation to this page. The shipping worker exposes no test hook.
        p.add_init_script("""
          const send=Worker.prototype.postMessage;
          Worker.prototype.postMessage=function(frame,...rest){
            if (typeof frame?.scroll==="number") window.coverFrame=frame;
            return send.call(this,frame,...rest)
          }
        """)

        def intercept(route):
            response = route.fetch()
            hook = """const original=OffscreenCanvas.prototype.getContext;
            OffscreenCanvas.prototype.getContext=function(...a){
              return self.testGl=original.apply(this,a)
            };"""
            route.fulfill(response=response, body=hook + response.text())

        p.route("**/fold.worker-*.js", intercept)
        p.goto(BASE)
        p.wait_for_selector(".cover")
        p.wait_for_selector(".overture", state="detached")
        p.wait_for_timeout(1850)
        metrics[w] = p.evaluate("log")
        print(metrics[w], flush=True)
        values = metrics[w]["progress"]
        assert values == sorted(values) and values[-1] == 100
        capture(p, "cover" + str(w))
        if p.locator(".pause").is_visible():
            p.mouse.move(110, 420)
            wait_for_frame(p, lambda frame: frame["x"] < 0)
            p.evaluate("scrollTo(0,260)")
            wait_for_frame(p, lambda frame: frame["scroll"] > 0.1)
            p.evaluate("scrollTo(0,0)")
            wait_for_frame(p, lambda frame: frame["scroll"] == 0)
            p.get_by_label("Pause animation").click()
            frozen = p.evaluate("window.coverFrame.time")
            p.wait_for_timeout(300)
            assert p.evaluate("window.coverFrame.time") == frozen
            p.get_by_label("Play animation").click()
            wait_for_frame(p, lambda frame: frame["time"] > frozen)
            p.workers[0].evaluate("self.testGl.getExtension('WEBGL_lose_context').loseContext()")
            p.wait_for_selector(".leafSlot[hidden]", state="attached")
            capture(p, "fallback" + str(w))
        else:
            errors.append("WebGL unavailable " + str(w))
        p.reload()
        p.wait_for_selector(".cover")
        assert not p.locator(".overture").count()
        p.close()
    p = b.new_page()
    # Keep screenshot I/O from consuming the real 3.2 s fallback before testing Skip.
    p.clock.install(time=1700000000)
    p.clock.pause_at(1700000001)
    held = []
    p.route("**/leaves-*.js", lambda route: held.append(route))
    p.goto(BASE, wait_until="domcontentloaded")
    p.wait_for_selector(".overture")
    p.clock.run_for(300)
    capture(p, "opening")
    assert held
    assert p.locator(".overture button").evaluate("el=>el===document.activeElement")
    p.keyboard.press("Enter")
    assert not p.locator(".overture").count()
    p.clock.resume()
    for request in held:
        request.continue_()
    p.get_by_label("Start a conversation", exact=True).click()
    p.wait_for_selector("textarea")
    p.get_by_label("BharatHealth AI home", exact=True).click()
    p.wait_for_selector(".cover")
    assert not p.locator(".overture").count()
    p.close()


def live(b):
    p = b.new_page(viewport=dict(width=1440, height=940), reduced_motion="reduce")
    check(p)
    p.goto(BASE + "#assistant")
    go(p, "privacy", ".urgentLink")
    status = p.request.get(BASE + "api/health").json()
    control = p.get_by_role("button", name="I meet these conditions", exact=False)
    if status["developer"] and status["provider"]:
        control.wait_for()
        assert control.get_attribute("aria-pressed") == "false"
    else:
        assert not control.count()
    print("Provider control", status["provider"], status["developer"], flush=True)
    go(p, "home", ".examination")
    with p.expect_response("**/api/chat", timeout=145000) as event:
        p.locator(".examination .press").click()
    r = event.value.json()
    print("Example", r["action"], len(r.get("blocks") or []), r["reason"], flush=True)
    assert not event.value.request.post_data_json["external"]
    p.wait_for_selector(".proof mark")
    assert (
        p.locator(".proof mark").first.inner_text()
        == r["citations"][r["blocks"][0]["source"] - 1 if r.get("blocks") else 0]["chunk"]["text"]
    )
    for i, record in enumerate(r["citations"]):
        p.locator(".sourcePicker button").nth(i).click()
        assert p.locator(".proof mark").inner_text() == record["chunk"]["text"]
    p.locator(".sourcePicker button").first.click()
    p.locator(".proof .rule").click()
    p.wait_for_selector(".proof .explanation")
    go(p, "architecture", ".routeMap")
    for i in range(5):
        with p.expect_response("**/api/chat") as event:
            p.locator(".examples button").nth(i).click()
        resp = event.value.json()
        assert not event.value.request.post_data_json["external"]
        print("Trace", resp["action"], flush=True)
        assert resp["action"] == ["answer", "refuse", "escalate", "clarify", "abstain"][i]
        p.wait_for_selector(".routeLine [data-status=ran]")
        states = resp["trace"]["stages"]
        assert (
            p.locator(".track path.actual").count()
            == sum(v != "skipped" for v in states.values()) - 1
        )
        if i == 0:
            p.evaluate("document.querySelector('.track').scrollIntoView({block:'center'})")
            capture(p, "illuminated")
        assert p.locator(".routeLine [data-status=skipped]").count() >= 1
    go(p, "assistant", "textarea")
    for i, q in enumerate(
        ["How does dengue spread?", "What about prevention?", "Compare malaria and dengue"]
    ):
        p.locator("textarea").fill(q)
        with p.expect_response("**/api/chat") as ev:
            p.locator("textarea").press("Enter")
        reply = ev.value.json()
        assert reply["citations"] and not ev.value.request.post_data_json["external"]
        p.locator(".thread .reply").nth(i).wait_for()
        if i == 0:
            capture(p, "answer")
            p.locator(".thread .cite10").first.click()
            p.wait_for_selector(".source10")
            assert (
                p.locator(".source10 mark").inner_text() == reply["citations"][0]["chunk"]["text"]
            )
            capture(p, "source")
            p.get_by_text("Next source", exact=False).click()
            assert (
                p.locator(".source10 mark").inner_text() == reply["citations"][1]["chunk"]["text"]
            )
            p.keyboard.press("Escape")
        if i == 1:
            assert reply["trace"]["context_used"]
    p.wait_for_selector("[aria-label='Condition comparison']")
    p.set_viewport_size(dict(width=360, height=830))
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    capture(p, "compare")
    p.close()


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    for task in sys.argv[1:] or ("layouts", "opening", "live"):
        {"layouts": layouts, "opening": opening, "live": live}[task](browser)
    browser.close()
    if metrics:
        (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    assert not errors, errors
    print("Passed", sys.argv[1:])
