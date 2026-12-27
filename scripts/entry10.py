"""Exercise the static shell and interrupt the animated opening in local Edge."""

import os

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8000/"


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
        static = browser.new_page(java_script_enabled=False)
        static.goto(URL)
        for href in ("tel:112", "#assistant"):
            assert static.locator(f'.boot a[href="{href}"]').is_visible()
        static.close()
        p = browser.new_page(viewport=dict(width=1440, height=900))
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.goto(URL, wait_until="commit")
        p.locator(".overture button").press("Escape")
        p.locator(".overture").wait_for(state="detached")
        p.wait_for_load_state()
        pause = p.get_by_role("button", name="Pause animation")
        pause.click()
        p.get_by_role("button", name="Play animation").click()
        assert pause.is_visible()
        print(
            p.evaluate("""()=>({
          paint:performance.getEntriesByType('paint').map(x=>[x.name,x.startTime]),
          resources:performance.getEntriesByType('resource').reduce((s,x)=>s+x.transferSize,0),
          load:performance.getEntriesByType('navigation')[0].loadEventEnd
        })""")
        )
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
