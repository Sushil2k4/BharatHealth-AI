"""One continuous Edge session per synthetic group. No transcript output."""

import json
from pathlib import Path
from playwright.sync_api import sync_playwright

rows = []
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge")
    p = b.new_page(reduced_motion="reduce")
    url = "http://127.0.0.1:8000/"
    valid = {x["id"] for x in p.request.get(url + "api/library").json()["passages"]}
    for group in Path("eval/context10r3.txt").read_text("utf8").strip().split("\n\n"):
        p.goto(url + "#assistant")
        p.reload()
        prev = []
        for k, line in enumerate(group.splitlines()):
            action, entities, section, q = line.split("|")
            if rows and len(rows) % 12 == 0:
                p.wait_for_timeout(62000)
            box = p.locator("textarea")
            box.fill(q)
            with p.expect_response("**/api/chat", timeout=140000) as event:
                box.press("Enter")
            r = event.value.json()
            assert (
                r["reason"] != "RATE_LIMIT" and not event.value.request.post_data_json["external"]
            )
            p.locator(".reply").nth(k).wait_for()
            refs = r["citations"]
            ids = [c["id"] for c in refs]
            facts = {(c["chunk"]["disease"], c["chunk"]["section"]) for c in refs}
            expected = set(entities.split())
            record = dict(
                turn=len(rows) + 1,
                action=r["action"],
                intent=r["trace"].get("intent"),
                agree=action == r["action"],
                context=bool(r["trace"].get("context_used")),
                follow=k > 0,
                language=r["language"],
            )
            if expected:
                record.update(
                    topics={d for d, s in facts} == expected,
                    pair=len(expected) == 2,
                    complete=bool(ids)
                    and (
                        ids == prev
                        if section == "sources"
                        else all((d, section) in facts for d in expected)
                    ),
                )
            if ids:
                record.update(citations=len(ids), valid=sum(i in valid for i in ids))
            if section == "sources":
                record.update(source_match=bool(ids) and ids == prev)
            prev = ids
            rows.append(record)
            print(len(rows), flush=True)
            Path("reports/context10r3.json").write_text(json.dumps(rows, indent=2) + "\n")
    b.close()
