"""V2.1: visual and functional acceptance of the four targeted refinements."""
import functools,http.server,json,threading,hashlib
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright,expect
root=Path("_site").resolve()
audit=json.loads(Path("v21-verification.json").read_text())
assert audit["pages"]==122 and audit["missing"]==0
assert audit["verified_original_images"]==13 and audit["client_logo_count"]==6
assert len(audit["service_images"])==7
for entry in audit["service_images"]:
    assert hashlib.sha256((root/"assets/service-projects"/entry["asset"]).read_bytes()).hexdigest()==entry["sha256"]
    page=BeautifulSoup((root/"services"/entry["service"]/"index.html").read_text(),"html.parser")
    assert page.select_one(".route-image img")["src"].endswith(entry["asset"])
home=BeautifulSoup((root/"index.html").read_text(),"html.parser")
for svg in home.select(".atlas-v21 .rp-map"):
    assert not svg.find("pattern")
    assert svg.select(".v21-land")
    assert len(svg.select(".rp-marker"))==audit["countries"]
assert len(home.select("[data-innovation-image]"))==2
serve=Path("qa-v21-web").resolve();serve.mkdir(exist_ok=True)
link=serve/"tectonics-international-website"
if not link.exists():link.symlink_to(root,target_is_directory=True)
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(serve)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/tectonics-international-website/"
shots=Path("v21-qa");shots.mkdir(exist_ok=True);cases=[]
with sync_playwright() as p:
    for engine,w,h in [("chromium",1440,900),("chromium",390,844),("firefox",1440,900),("webkit",1440,900)]:
        b=getattr(p,engine).launch(headless=True);ctx=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce");page=ctx.new_page();errors=[];bad=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:bad.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        page.goto(base,wait_until="domcontentloaded")
        atlas=page.locator(".atlas-v21")
        assert atlas.locator(".rp-map-wrap").get_attribute("data-view")=="africa"
        assert atlas.locator(".rp-map-africa .v21-land").count()>100
        atlas.locator(".rp-country-controls [data-country-select='KEN']").click()
        expect(atlas.locator("[data-atlas-preview-name]")).to_have_text("Kenya")
        assert atlas.locator(".rp-country:visible").count()==1
        atlas.locator("[data-v21-africa]").click()
        expect(atlas.locator(".rp-map-africa")).to_be_visible()
        atlas.locator("[data-atlas-map-reset]").count()
        atlas.locator("[data-atlas-locality]").select_option("RWA-kigali")
        expect(atlas.locator("[data-atlas-preview-name]")).to_have_text("Kigali / Rwanda")
        if engine=="chromium":
            atlas.locator(".v21-map-surface").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"atlas-{w}.png"),animations="disabled")
        lab=page.locator(".v21-study")
        expect(lab.locator("[data-design-counter]")).to_have_text("05 / 05")
        lab.locator("[data-innovation-image='emurua-04.webp']").click()
        expect(lab.locator("[data-innovation-project]")).to_have_text("Emurrua Dikir.")
        page.wait_for_function("()=>{const i=document.querySelector('[data-innovation-feature] img');return i.complete&&i.naturalWidth>0}")
        if engine=="chromium":
            lab.locator("[data-innovation-feature]").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"innovation-{w}.png"),animations="disabled")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        page.goto(base+"services/",wait_until="domcontentloaded")
        assert page.locator(".v21-service").count()==7
        for i in range(7):
            im=page.locator(".v21-service .service-visual img").nth(i)
            im.scroll_into_view_if_needed()
            page.wait_for_function("(i)=>{const im=document.querySelectorAll('.v21-service .service-visual img')[i];return im.complete&&im.naturalWidth>0}",arg=i)
        if engine=="chromium":
            page.locator(".v21-service").first.scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"services-{w}.png"),animations="disabled")
        page.goto(base+"clients/",wait_until="domcontentloaded")
        assert page.locator(".v21-programme-ledger img").count()==4
        assert page.locator(".v21-client-logos img").count()==2
        assert page.locator(".v21-client-sector").count()==5
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        if engine=="chromium":
            page.locator(".v21-client-logos").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"clients-{w}.png"),animations="disabled")
        assert not errors,errors
        assert not bad,bad
        cases.append({"engine":engine,"width":w,"solid_map":"pass","country_and_city_selection":"pass","innovation_gallery":"pass","service_assets":"pass","client_directory":"pass"})
        ctx.close();b.close()
(shots/"verification.json").write_text(json.dumps({"status":"passed","cases":cases,"audit":audit},indent=2));print(json.dumps(cases,indent=2))
