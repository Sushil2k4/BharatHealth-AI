"""Render an original sharing card with the edition's bundled print and type."""

from playwright.sync_api import sync_playwright

with sync_playwright() as w:
    b = w.chromium.launch(channel="msedge")
    p = b.new_page(viewport=dict(width=1200, height=630), reduced_motion="reduce")
    p.goto("http://127.0.0.1:4173/#assistant")
    p.locator(".exampleDesk").wait_for()
    p.evaluate("""async()=>{
    const cover = document.createElement('div');
    cover.style.cssText="position:fixed;inset:0;background:#f6f2e9;color:#201d18;padding:70px 78px;z-index:9999";
    cover.innerHTML=`<div style="display:flex;gap:15px;align-items:center;font:600 38px var(--display)"><img src="/mark.svg" width="48" alt="">BharatHealth AI</div>
    <div style="margin-top:85px;font:400 108px/.98 var(--display);letter-spacing:-.052em">Health, in<br><em style="color:#884316">your language.</em></div>
    <div style="position:absolute;bottom:76px;font:500 22px var(--mono);letter-spacing:3px">INTERACTIVE RESEARCH DEMO</div>
    <span class="print" style="position:absolute;right:72px;top:58px;width:345px;height:514px;background-position:100% center;border-radius:180px 180px 0 0"></span>`;
    document.body.append(cover);
    const a = new Image();a.src='/plates.webp';await a.decode();
    await document.fonts.ready;
    }""")
    p.screenshot(path="frontend/demo/preview.jpg", quality=93)
    b.close()
