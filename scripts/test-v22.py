"""V2.2 actual cinematic camera and responsive regression checks."""
import functools,http.server,json,threading,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from bs4 import BeautifulSoup
root=Path("_site").resolve()
m=json.loads((root/"assets/design-study/source.json").read_text())
assert "16-level" in m["model"]
assert hashlib.sha256((root/"assets/design-study/model.js").read_bytes()).hexdigest()==m["model_sha256"]
assert len(m["rendered_stills"])==5
assert len(list(root.rglob("*.html")))==122
assert BeautifulSoup((root/"index.html").read_text(),"html.parser").select_one(".tower-v22 [data-tower-cinema]")
serve=Path("qa-v22-web").resolve();serve.mkdir(exist_ok=True)
link=serve/"tectonics-international-website"
if not link.exists():link.symlink_to(root,target_is_directory=True)
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(serve)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/tectonics-international-website/"
out=Path("v22-qa");out.mkdir(exist_ok=True);cases=[]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--enable-webgl"])
    for w,h in [(320,720),(390,844),(768,1024),(844,390),(1440,900),(2560,1440)]:
        ctx=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce")
        page=ctx.new_page();errors=[];bad=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:bad.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        page.goto(base,wait_until="domcontentloaded")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),page.evaluate("""()=>[...document.querySelectorAll('body *')].filter(e=>{let r=e.getBoundingClientRect();return r.width>0&&r.right>innerWidth+3}).slice(0,15).map(e=>[e.tagName,e.className?.baseVal||e.className,e.getBoundingClientRect().right])""")
        lab=page.locator(".tower-v22")
        expect(lab.locator("[data-design-counter]")).to_have_text("05 / 05")
        lab.locator(".v20-viewport").scroll_into_view_if_needed()
        page.wait_for_function("()=>{const im=document.querySelector('[data-study-poster]');return im.complete&&im.naturalWidth>0}")
        if w in (390,1440):
            page.screenshot(path=str(out/f"tower-{w}.png"),animations="disabled")
        if w==1440:
            lab.locator("[data-tower-cinema]").click()
            expect(lab).to_have_attribute("data-study-ready","true",timeout=90000)
            canvas=lab.locator("canvas")
            expect(canvas).to_have_attribute("data-playing","true",timeout=30000)
            page.wait_for_function("()=>!!document.querySelector('.tower-v22 canvas')?.dataset.cameraAngle",timeout=30000)
            first=canvas.get_attribute("data-camera-angle")
            page.wait_for_function("(first)=>document.querySelector('.tower-v22 canvas')?.dataset.cameraAngle!==first",arg=first,timeout=30000)
            lab.locator("[data-tower-cinema]").click()
            expect(canvas).to_have_attribute("data-playing","false")
            expect(lab.locator("[data-tower-cinema]")).to_have_attribute("aria-pressed","false")
            lab.locator("[data-study-stage-picker]").select_option("3")
            expect(canvas).to_have_attribute("data-stage","3")
            lab.locator("[data-study-explode]").fill("85")
            lab.locator("[data-study-light]").select_option("dusk")
            expect(canvas).to_have_attribute("data-lighting","dusk")
            lab.locator("[data-study-finish]").select_option("graphite")
            expect(canvas).to_have_attribute("data-finish","graphite")
            lab.locator("[data-study-stage-picker]").select_option("4")
            lab.locator("[data-study-light]").select_option("day")
            lab.locator("[data-study-finish]").select_option("natural")
            lab.locator("[data-study-reset]").click()
            lab.locator(".v20-viewport").scroll_into_view_if_needed()
            page.screenshot(path=str(out/"tower-interactive.png"),animations="disabled")
        assert not errors,errors
        assert not bad,bad
        cases.append({"viewport":[w,h],"overflow":"none","poster":"loaded","cinematic":"pass" if w==1440 else "not exercised"})
        ctx.close()
    b.close()
(out/"verification.json").write_text(json.dumps({"status":"passed","model":m,"cases":cases},indent=2))
print(json.dumps(cases,indent=2))
