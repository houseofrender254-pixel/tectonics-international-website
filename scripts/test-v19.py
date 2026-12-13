import json,functools,http.server,threading
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright,expect
root=Path("_site").resolve()
audit=json.loads(Path("v19-verification.json").read_text())
assert audit["pages_audited"]==122 and not audit["banned_phrases_remaining"] and not audit["missing_references"]
assert audit["editorial_changes"]
serve=Path("qa-v19-web").resolve();serve.mkdir(exist_ok=True)
link=serve/"tectonics-international-website"
if not link.exists():link.symlink_to(root,target_is_directory=True)
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(serve)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/tectonics-international-website/"
shots=Path("v19-qa");shots.mkdir(exist_ok=True)
cases=[]
with sync_playwright() as p:
    for engine,w,h in [("chromium",1440,900),("chromium",390,844),("firefox",1440,900),("webkit",1440,900)]:
        b=getattr(p,engine).launch(headless=True);ctx=b.new_context(viewport={"width":w,"height":h});page=ctx.new_page();errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(base,wait_until="domcontentloaded")
        for selector in [".v16-durable",".v16-philosophy-statement"]:
            e=page.locator(selector)
            assert e.evaluate("(e)=>getComputedStyle(e).backgroundColor")=="rgba(0, 0, 0, 0)"
            assert e.evaluate("(e)=>getComputedStyle(e).color")=="rgb(255, 255, 255)"
        area=page.locator("[data-regional]")
        area.locator('[data-map-view="world"]').click()
        original=area.locator(".rp-map-world").get_attribute("viewBox")
        area.locator('[data-atlas-zoom="in"]').click()
        assert area.locator(".rp-map-world").get_attribute("viewBox")!=original
        area.locator('[data-v19-fullscreen]').click()
        expect(area.locator('[data-v19-fullscreen]')).to_have_attribute("aria-pressed","true")
        area.locator('[data-v19-fullscreen]').click()
        expect(area.locator('[data-v19-fullscreen]')).to_have_attribute("aria-pressed","false")
        area.locator('[data-atlas-locality]').select_option("KEN-nairobi")
        area.locator('[data-v19-focus]').click()
        assert area.locator(".rp-map-wrap").get_attribute("data-view")=="locality"
        assert area.locator("[data-atlas-scale]").inner_text()!="1.0×"
        expect(area.locator("[data-atlas-preview-name]")).to_have_text("Nairobi / Kenya")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        if engine=="chromium":
            area.locator(".rp-map-top").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"atlas-{w}.png"),animations="disabled")
        page.locator(".v17-footer-glass a").filter(has_text="Careers").click()
        assert page.url.endswith("#careers")
        expect(page.locator("#careers h2")).to_have_text("Build your future.")
        assert page.locator("#careers a").get_attribute("href").startswith("mailto:info@tectonics.co.ke")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        assert not errors,errors
        cases.append({"engine":engine,"width":w,"height":h,"philosophy":"transparent","careers":"pass","fullscreen":"pass","focus":"pass","errors":errors})
        ctx.close();b.close()
(shots/"verification.json").write_text(json.dumps({"status":"passed","cases":cases,"audit":audit},indent=2))
print(json.dumps(cases,indent=2))
