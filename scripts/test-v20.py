"""Check the V2.0 image fallback and actual WebGL interaction separately."""
import functools,http.server,json,threading,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from bs4 import BeautifulSoup
root=Path("_site").resolve();dest=root/"assets/design-study"
meta=json.loads((dest/"source.json").read_text())
assert len(meta["rendered_stills"])==5
for entry in meta["rendered_stills"]:
    assert hashlib.sha256((dest/entry["file"]).read_bytes()).hexdigest()==entry["sha256"]
assert len(list(root.rglob("*.html")))==122
assert not BeautifulSoup((root/"index.html").read_text(),"html.parser").select_one("#chapter-06 .v16-diagram")
serve=Path("qa-v20-web").resolve();serve.mkdir(exist_ok=True)
link=serve/"tectonics-international-website"
if not link.exists():link.symlink_to(root,target_is_directory=True)
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(serve)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/tectonics-international-website/"
shots=Path("v20-qa");shots.mkdir(exist_ok=True);results=[]
with sync_playwright() as p:
    for engine,w,h in [("chromium",1440,900),("chromium",390,844),("firefox",1440,900),("webkit",1440,900)]:
        args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--enable-webgl"] if engine=="chromium" else []
        b=getattr(p,engine).launch(headless=True,args=args);ctx=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce");page=ctx.new_page();errors=[];failed=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:failed.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        page.goto(base+"#chapter-06",wait_until="domcontentloaded")
        lab=page.locator(".v20-study");expect(lab).to_be_visible()
        for n in range(5):
            lab.locator(f'[data-design-step="{n}"]').click()
            expect(lab.locator("[data-design-counter]")).to_have_text(f"{n+1:02d} / 05")
            poster=lab.locator("[data-study-poster]")
            expect(poster).to_have_attribute("src",base+f"assets/design-study/stage-{n+1:02d}.webp")
            page.wait_for_function("()=>{const im=document.querySelector('[data-study-poster]');return im.complete && im.naturalWidth===1440}")
        expect(lab.locator("[data-stage-real]")).to_be_visible()
        lab.locator("[data-study-stage-picker]").select_option("2")
        expect(lab.locator("[data-design-counter]")).to_have_text("03 / 05")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
        if engine=="chromium":
            lab.locator("[data-material-viewer]").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"fallback-{w}.png"),animations="disabled")
        result={"engine":engine,"width":w,"fallback_stages":"pass","controls_sync":"pass"}
        if engine=="chromium" and w==1440:
            lab.locator("[data-study-launch]").click()
            expect(lab).to_have_attribute("data-study-ready","true",timeout=90000)
            expect(lab.locator("canvas")).to_be_visible()
            lab.locator("[data-study-finish]").select_option("graphite")
            lab.locator("[data-study-light]").select_option("dusk")
            lab.locator('[data-study-orbit="1"]').click()
            lab.locator('[data-study-zoom="in"]').click()
            lab.locator("[data-study-reset]").click()
            lab.locator("[data-study-stage-picker]").select_option("3")
            lab.locator("[data-study-explode]").fill("83")
            expect(lab.locator("[data-design-counter]")).to_have_text("04 / 05")
            lab.locator("[data-study-expand]").click()
            expect(lab.locator("[data-study-expand]")).to_have_attribute("aria-pressed","true")
            lab.locator("[data-study-stage-picker]").select_option("4")
            expect(lab.locator("[data-design-counter]")).to_have_text("05 / 05")
            lab.locator("[data-study-expand]").click()
            expect(lab.locator("[data-study-expand]")).to_have_attribute("aria-pressed","false")
            lab.locator("[data-study-light]").select_option("day")
            lab.locator("[data-study-finish]").select_option("natural")
            lab.locator("[data-study-reset]").click()
            page.screenshot(path=str(shots/"interactive-desktop.png"),animations="disabled")
            result["live_3d"]="pass"
        assert not errors,errors
        assert not failed,failed
        results.append(result)
        ctx.close();b.close()
report={"status":"passed","cases":results,"rendered_stills":meta["rendered_stills"],"scope":"Actual software WebGL on Chromium; fallback and stage navigation on Chromium, Firefox and WebKit. Physical devices not tested."}
(shots/"verification.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
