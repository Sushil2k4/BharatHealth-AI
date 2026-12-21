"""Private synthetic research, four fixed public educational tasks at most."""

import json
import os
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

retry_ta = sys.argv[1:] == ["--free-project", "--phase8", "--retry-tamil-503"]
phase8 = retry_ta or sys.argv[1:] == ["--free-project", "--phase8"]
if not phase8 and sys.argv[1:] != ["--free-project"]:
    raise SystemExit("Verify unbilled project and research eligibility first")
cases = [
    "What are the common symptoms of dengue?",
    "डेंगू के सामान्य लक्षण क्या हैं?",
    "Dengue ke symptoms kya hote hain?",
    "டெங்குவின் பொதுவான அறிகுறிகள் என்ன?",
    "Explain dengue in detail",
    "Compare dengue and malaria prevention",
    "Is diabetes contagious?",
    "Explain the previous answer in Hindi",
]
if phase8:
    cases[:4] = [
        "How can malaria be prevented?",
        "डेंगू के सामान्य लक्षण क्या हैं?",
        "TB kaise failta hai?",
        "டெங்குவின் பொதுவான அறிகுறிகள் என்ன?",
    ]
study = "provider8" if phase8 else "provider7"
if retry_ta:
    prior = json.loads(Path("reports/provider8.json").read_bytes())
    if len(prior) != 4 or prior[-1]["provider_status"] != 503 or prior[-1]["language"] != "ta":
        raise SystemExit("Requires a recorded Tamil 503")
    study = "provider8_retry"
out = Path(f"reports/{study}.json")
if out.exists():
    raise SystemExit("Preserve existing study")
rows = []
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    p = b.new_page(viewport=dict(width=1320, height=1200))
    p.goto("http://127.0.0.1:8000")
    health = p.request.get("http://127.0.0.1:8000/api/health").json()
    assert health["developer"] and health["provider"] == "gemini"
    p.get_by_role("button", name="Trust & safety", exact=True).first.click()
    p.get_by_role("button", name="I meet these conditions", exact=False).click(timeout=5000)
    p.get_by_role("button", name="Health assistant", exact=True).first.click()
    for i, q in enumerate(cases):
        if retry_ta and i != 3:
            continue
        if i != 7:
            p.get_by_role("button", name="New conversation", exact=True).first.click()
        p.locator("textarea").fill(q)
        assert not p.get_by_role("checkbox").count()
        start = time.monotonic()
        with p.expect_response("**/api/chat", timeout=120000) as req:
            p.locator("textarea").press("Enter")
        r = req.value.json()
        p.locator(".reply").last.wait_for()
        t = r["trace"]
        assert r["reason"] != "RATE_LIMIT"
        assert req.value.request.post_data_json["external"]
        row = dict(
            case=i + 1,
            language=r["language"],
            mode=r["mode"],
            reason=r["reason"],
            browser_ms=round((time.monotonic() - start) * 1000),
            ids=[c["id"] for c in r["citations"]],
            warning=bool(r["warning"]),
            **{
                k: t.get(k)
                for k in (
                    "provider",
                    "provider_status",
                    "provider_variant",
                    "provider_error",
                    "tokens",
                    "total_ms",
                    "generation_ms",
                    "eligibility",
                )
            },
        )
        rows.append(row)
        print(i + 1, row["mode"], row["provider_error"], row["tokens"], flush=True)
        out.write_text(json.dumps(rows, indent=2) + "\n", "utf8")
        if r["mode"] == "gemini":
            assert i < 4 and r["warning"] and "Gemini" in p.locator(".reply").last.inner_text()
        p.wait_for_timeout(500)
        p.screenshot(path=f".local/{study}-{i + 1}.png")
        if t.get("provider_error") in ("rate_limit", "credentials", "unavailable", "timeout"):
            break
        if i < 4:
            time.sleep(6)
    b.close()
