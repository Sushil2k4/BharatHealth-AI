"""Six alternating loopback samples in isolated contexts within one browser process."""

from playwright.sync_api import sync_playwright
import os
from pathlib import Path
import json

with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge" if os.name == "nt" else None)
    Path(".local/edition").mkdir(exist_ok=True, parents=True)
    records = []
    for width in [1440, 390, 1440, 390, 1440, 390]:
        p = b.new_page(viewport=dict(width=width, height=900 if width == 1440 else 842))
        p.add_init_script("""
window.perf={width:innerWidth,lcp:0,cls:0,long:[],webgl:[]}
for(let [type,cb] of [
["largest-contentful-paint",e=>perf.lcp=e.startTime],
["layout-shift",e=>{if(!e.hadRecentInput)perf.cls+=e.value}],
["longtask",e=>perf.long.push([Math.round(e.startTime),Math.round(e.duration)])]])
 new PerformanceObserver(r=>r.getEntries().forEach(cb)).observe({type,buffered:true})
for(let [proto,key] of [[HTMLCanvasElement.prototype,'getContext'],[WebGL2RenderingContext.prototype,'getProgramParameter']]){
 let old=proto[key]
 proto[key]=function(...args){let start=performance.now();let result=old.apply(this,args);perf.webgl.push([key,Math.round(performance.now()-start)]);return result}
}
""")
        p.goto("http://127.0.0.1:8000/")
        p.wait_for_selector(".pause")
        p.wait_for_timeout(2200)
        item = p.evaluate("perf")
        records.append(item)
        print(item, flush=True)
        p.close()
    Path(".local/edition/samples.json").write_text(json.dumps(records, indent=2))
    b.close()
