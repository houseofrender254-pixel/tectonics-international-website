"""Verify the actual hero image, responsive cover and preserved opening layout."""
import functools,http.server,threading,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path("_site").resolve()
record=json.loads(Path("home-hero-verification.json").read_text())
assert record["source_hash_verified"] and record["other_html_pages_unchanged"]==121
assert record["stylesheet_unchanged"] and record["motion_script_unchanged"]
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
out=Path("home-hero-qa");out.mkdir(exist_ok=True)
cases=[]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    for w,h in [(1440,900),(768,1024),(390,844),(320,720)]:
        ctx=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce")
        page=ctx.new_page();page.goto(base,wait_until="domcontentloaded")
        im=page.locator("#chapter-01 .hero-media img")
        im.evaluate("(i)=>i.decode()")
        result=im.evaluate("""i=>({width:i.naturalWidth,height:i.naturalHeight,fit:getComputedStyle(i).objectFit,position:getComputedStyle(i).objectPosition,source:i.currentSrc,loading:i.loading,priority:i.fetchPriority,rect:i.getBoundingClientRect().toJSON()})""")
        assert result["width"]==2048 and result["height"]==1144,result
        assert result["fit"]=="cover" and result["position"]=="50% 50%",result
        assert result["loading"]=="eager" and result["priority"]=="high"
        assert result["source"].endswith(record["new_hero"])
        assert page.locator("#chapter-01 .hero-shade").count()==1
        assert page.locator("#chapter-01 .hero-title").inner_text().strip().replace("\n"," ")=="TECTONICS INTERNATIONAL"
        page.screenshot(path=str(out/f"hero-{w}.png"),animations="disabled")
        cases.append({"viewport":[w,h],"fit":result["fit"],"position":result["position"],"source":result["source"]})
        ctx.close()
    b.close()
(out/"verification.json").write_text(json.dumps({"status":"passed","cases":cases},indent=2))
print(json.dumps(cases,indent=2))
