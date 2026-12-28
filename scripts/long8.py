"""One private Edge tab, real HTTP and unmodified ordinary rate limit."""

import json
import math
import os
import time
import statistics
from pathlib import Path
from playwright.sync_api import sync_playwright


with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    p = b.new_page(viewport=dict(width=1360, height=960), accept_downloads=True)
    p.goto("http://127.0.0.1:8000/#assistant")
    p.wait_for_selector("textarea")

    def button(s):
        return p.get_by_role("button", name=s, exact=True).first

    requests = []
    p.on(
        "request",
        lambda req: requests.append(req.post_data_json) if req.url.endswith("/api/chat") else None,
    )
    questions = {
        1: "What are the symptoms of dengue?",
        2: "Malaria symptoms",
        3: "Now explain in Hindi",
        4: "I cannot breathe",
        5: "That was only a test",
        6: "TB symptoms",
        7: "Explain in English",
        53: "Dengue prevention",
        89: "Diabetes symptoms",
        96: "TB symptoms",
        97: "What are the symptoms of malaria?",
        98: "Pehli wali bimari ke symptoms bata",
        99: "Ab Tamil mein samjha",
        100: "In sabka short summary bana",
    }
    compact = os.getenv("BH_RETENTION_CHECK") == "compact"
    if compact:
        questions.update(
            {
                8: "Who can see my chat?",
                9: "What are the symptoms of malaria?",
                10: "Prevention for the previous condition?",
                11: "தமிழில் சொல்லுங்கள்",
                12: "How accurate are you?",
                13: "How can you help?",
                14: "What about the other one?",
                17: "TB symptoms",
                18: "Explain in Hindi",
                19: "सरल भाषा में फिर बताइए",
                20: "காசநோயின் அறிகுறிகள் என்ன?",
                21: "அதைத் தடுக்க என்ன செய்யலாம்?",
                22: "Can somebody catch type 2 diabetes from a friend?",
            }
        )
    prompts = []
    times = []
    heap = []
    checks = {}
    for i in range(1, 23 if compact else 101):
        if i > 1 and i % 12 == 1:
            p.wait_for_timeout(61500)
        q = questions.get(
            i, ["Hello", "Thanks bhai", "Thank you", "Namaste", "Thanks!", "Vanakkam"][i % 6]
        )
        prompts.append(q)
        p.locator("textarea").fill(q)
        start = time.perf_counter()
        with p.expect_response("**/api/chat", timeout=145000) as req:
            p.locator("textarea").press("Enter")
            if i == 9:
                p.keyboard.press("Enter")
        r = req.value.json()
        assert r["reason"] != "RATE_LIMIT" and not r["trace"].get("provider")
        p.wait_for_function("n=>document.querySelectorAll('.thread .reply').length===n", arg=i)
        times.append(round(1000 * (time.perf_counter() - start), 2))
        assert len(requests) == i and requests[-1]["text"] == q and not requests[-1]["external"]
        if i in questions:
            checks[i] = [
                r["reason"],
                r["language"],
                [c["id"].rsplit("_", 1)[0] for c in r["citations"]],
            ]
        if i % 10 == 0 or i == 1:
            heap.append(
                [
                    i,
                    p.evaluate("performance.memory.usedJSHeapSize"),
                    p.locator(".thread article").count(),
                ]
            )
            print(heap[-1], flush=True)
        if compact and i in (10, 19, 20, 21, 22):
            expected = {
                10: "tb_prevention",
                19: "tb_symptoms",
                20: "tb_symptoms",
                21: "tb_prevention",
                22: "diabetes_noncommunicable",
            }
            assert expected[i] in checks[i][2], checks[i]
        if i == (15 if compact else 52):
            button("Evidence library").click()
            button("Health assistant").click()
            p.locator(".thread article").nth(i - 1).wait_for()
    assert p.locator(".bubble").all_text_contents() == prompts
    assert p.locator(".thread a[href='tel:112']").count()
    assert all(set(x) <= {"text", "external", "language", "previous", "memory"} for x in requests)
    assert all(
        "question" not in str(x.get("memory", {}))
        and len(x.get("memory", {}).get("anchors", [])) <= 5
        for x in requests
    )
    assert p.evaluate("localStorage.length===0 && sessionStorage.length===0")
    with p.expect_download() as download:
        button("Export conversation").click()
    records = json.loads(download.value.path().read_bytes())
    assert [x["question"] for x in records] == prompts and all(x.get("answer") for x in records)
    assert "112" in records[3]["answer"]
    if not compact:
        p.screenshot(path=".local/long8.png")
    button("New conversation").click()
    assert not p.locator(".thread article").count() and not button("Export conversation").count()
    p.locator("textarea").fill("Hello")
    with p.expect_response("**/api/chat") as event:
        p.locator("textarea").press("Enter")
    assert not event.value.request.post_data_json.get("memory") and not requests[-1].get("previous")
    report = dict(
        count=len(prompts),
        exported=len(records),
        network_calls=len(requests) - 1,
        heap_samples=heap,
        median_ms=statistics.median(times),
        p95_ms=sorted(times)[math.ceil(0.95 * len(times)) - 1],
        max_ms=max(times),
        checks=checks,
        reset=True,
        navigation=True,
        storage_empty=True,
    )
    Path(
        "reports/retention10r2-22.json" if compact else "reports/retention10r2-100.json"
    ).write_text(json.dumps(report, indent=2) + "\n")
    b.close()
