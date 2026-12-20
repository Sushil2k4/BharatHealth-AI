"""Capture actual local pages and verify core interaction using Edge or Chromium."""

import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge" if os.name == "nt" else None, headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 940})
    page.goto("http://127.0.0.1:8502")
    page.get_by_text("Try a question").wait_for(timeout=60000)
    Path("assets").mkdir(exist_ok=True)
    for name, w, h in [("desktop", 1440, 940), ("mobile", 390, 844)]:
        page.set_viewport_size({"width": w, "height": h})
        page.wait_for_timeout(1500)
        page.locator('[data-testid="stMain"]').evaluate("el=>el.scrollTo(0,0)")
        page.wait_for_timeout(600)
        page.screenshot(path=f"assets/{name}.png")
        print(name, page.evaluate("document.documentElement.scrollWidth"), flush=True)
    page.set_viewport_size({"width": 1280, "height": 1120})
    page.get_by_text("How can I prevent dengue?").first.click()
    page.get_by_text("When to seek immediate medical attention", exact=False).first.wait_for(
        timeout=180000
    )
    page.locator('[data-testid="stExpander"]').first.locator("summary").click()
    page.get_by_text("Open original document", exact=False).first.wait_for()
    page.wait_for_timeout(700)
    page.screenshot(path="assets/evidence.png")
    page.locator("textarea").first.fill("I cannot breathe, how many mg?")
    page.locator("textarea").first.press("Enter")
    page.get_by_text("Seek emergency medical help now", exact=False).first.wait_for()
    print("evidence and emergency passed", flush=True)
    browser.close()
