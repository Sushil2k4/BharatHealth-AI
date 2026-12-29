"""Shape all copy with Chromium and the edition's licensed fonts."""

import base64
import hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright

folder = Path("work/type")
fonts = Path("../../frontend/live/assets")


def key(text, style):
    return folder / (hashlib.sha1((text + style).encode()).hexdigest() + ".png")


def shape(items):
    folder.mkdir(exist_ok=True, parents=True)
    paths = dict(
        dm="dm-sans-latin-wght",
        roman="newsreader-latin-standard-normal",
        italic="newsreader-latin-standard-italic",
        hi="noto-sans-devanagari-devanagari",
        ta="noto-sans-tamil-tamil",
    )
    css = ""
    for font, prefix in paths.items():
        src = next(fonts.glob(prefix + "*.woff2"))
        css += f"@font-face{{font-family:{font};src:url('{src.resolve().as_uri()}');font-weight:100 900}}"
    page = folder / "plates.html"
    page.write_text(
        '<meta charset="utf-8"><style>'
        + css
        + '</style><canvas></canvas><img src="'
        + (
            "data:image/svg+xml;base64,"
            + base64.b64encode(Path("../../frontend/public/mark.svg").read_bytes()).decode()
        )
        + '">'
    )
    with sync_playwright() as w:
        b = w.chromium.launch(channel="msedge")
        p = b.new_page()
        p.goto(page.resolve().as_uri())
        p.evaluate("Promise.all([...document.fonts].map(f=>f.load()))")
        for text, style in sorted(items):
            path = key(text, style)
            if path.exists():
                continue
            code = p.evaluate(
                """([t,style])=>{
                const c=document.querySelector("canvas"),x=c.getContext("2d")
                const f=({b:'roman',label:'dm',body:'dm',brand:'roman'})[style]||style
                const size=(f=='dm'?120:252),gap=({label:.155,body:-.015,brand:-.063,roman:-.046,italic:-.047,hi:0,ta:0})[style]||0
                function setup(){x.font=(style=='label'?680:style=='brand'?740:style=='body'?510:style=='roman'?460:420)+' '+size+'px '+f
                    x.textBaseline='alphabetic';x.fillStyle='white';x.letterSpacing=gap*size+'px'}
                setup()
                let m=x.measureText(t),l=Math.max(0,m.actualBoundingBoxLeft)
                c.width=Math.ceil(l+m.actualBoundingBoxRight)+12
                c.height=Math.ceil(m.actualBoundingBoxAscent+m.actualBoundingBoxDescent)+12
                setup()
                x.fillText(t,l+6,m.actualBoundingBoxAscent+6)
                if(style=="mark"){c.width=c.height=768;x.drawImage(document.querySelector('img'),0,0,768,768)}
                return c.toDataURL().split(',')[1]
            }""",
                [text, style],
            )
            path.write_bytes(base64.b64decode(code))
        b.close()
