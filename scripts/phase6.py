"""Reproduce the owner's development examples through the local interface."""

import json
import sys
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

questions = """Bhai mujhe dengue ke baare mein sab kuch bata
Kya dengue hone ke baad immunity aa jaati hai?
TB aur latent TB same cheez hai kya?
Kya bina symptoms ke diabetes ho sakti hai?
Malaria aur dengue mein symptoms aur prevention ka kya difference hai?
Mujhe chest pain nahi hai aur saans lene mein bhi koi dikkat nahi hai
Bukhar utar gaya lekin pet mein bahut dard hai
Achha ab ye sab simple Hindi mein samjha
Bhai tu baar baar same cheez kyu bata raha hai?
Diabetes ke patients ko kya kya precautions lene chahiye?""".splitlines()
before = "--before" in sys.argv
out = Path(".local") / ("before6" if before else "after6")
out.mkdir(exist_ok=True, parents=True)
rows = []
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    p = b.new_page(viewport=dict(width=1320, height=1500))
    p.goto("http://127.0.0.1:8000/")
    for name, q in zip("ABCDEFGHIJKL", questions + [questions[0], questions[7]], strict=True):
        follow = name in ("H", "L")
        if not follow:
            p.get_by_role("button", name="New conversation", exact=True).first.click()
        p.locator("textarea").fill(q)
        if not before:
            assert not p.get_by_role("checkbox").count()
        with p.expect_response("**/api/chat", timeout=120000) as event:
            p.locator("textarea").press("Enter")
        r = event.value.json()
        p.locator(".reply").nth(int(follow)).wait_for()
        print(name, r["reason"], r["language"], len(r["citations"]), flush=True)
        assert r["reason"] != "RATE_LIMIT"
        rows.append(
            dict(
                name=name,
                query=q,
                request=event.value.request.post_data_json,
                **{
                    k: r[k]
                    for k in ("language", "reason", "action", "text", "warning", "trace", "mode")
                },
                ids=[c["id"] for c in r["citations"]],
            )
        )
        (out / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), "utf8")
        p.wait_for_timeout(330)
        p.screenshot(path=out / (name + ".png"))
    b.close()
