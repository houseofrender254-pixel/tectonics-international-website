import os
import functools,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from bs4 import BeautifulSoup
root=Path("site").resolve()
class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return super().translate_path(path.removeprefix("/tectonics-international-website"))
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0), functools.partial(Handler,directory=str(Path("site").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/tectonics-international-website/"
out=Path("v231-qa");out.mkdir(exist_ok=True)
cases=[]
with sync_playwright() as p:
    for engine,w,h in [("chromium",1440,900),("chromium",390,844),("chromium",320,720),("firefox",1440,900),("webkit",390,844)]:
        if os.getenv("CHROME_ONLY") and engine!="chromium":continue
        b=getattr(p,engine).launch(headless=True, executable_path=os.getenv("CHROME_PATH"));ctx=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce");page=ctx.new_page();errors=[];bad=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:bad.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        page.goto(base+"atlas/",wait_until="domcontentloaded")
        globe=page.locator("[data-globe]")
        labels=globe.locator(".geo-labels button:visible")
        expect(labels).to_have_count(6,timeout=15000)
        spin=globe.locator("[data-do=spin]")
        expect(spin).to_have_attribute("aria-label","Play globe rotation")
        if engine=="chromium" and w in (390,1440):
            page.emulate_media(reduced_motion="no-preference")
            expect(spin).to_have_attribute("aria-label","Pause globe rotation")
            label=labels.filter(has_text="Kenya")
            def check_rotation(moving):
                x=label.bounding_box()["x"]
                if moving:
                    page.wait_for_function("x=>Math.abs(document.querySelector('.geo-labels button[title^=Kenya]').getBoundingClientRect().x-x)>1",arg=x,timeout=10000)
                else:
                    page.wait_for_timeout(450)
                    assert label.bounding_box()["x"]==x
            check_rotation(True)
            spin.click()
            check_rotation(False)
            spin.press("Enter")
            check_rotation(True)
            page.emulate_media(reduced_motion="reduce")
            expect(spin).to_have_attribute("aria-label","Play globe rotation")
            check_rotation(False)
        assert globe.locator("[data-places] option").count()==33
        labels.filter(has_text="Kenya").click()
        expect(globe.locator("[data-countries]")).to_have_value("Kenya")
        globe.locator("[data-places]").select_option("Marigat")
        expect(globe.locator("h3")).to_have_text("Marigat Affordable Housing")
        globe.locator(".geo-card a").click()
        page.locator(".map-locate").click()
        expect(page.locator("[data-places]")).to_have_value("Marigat",timeout=15000)
        expect(page.locator(".geo-card img")).to_be_visible()
        globe.locator("[data-do=home]").click()
        globe.locator("[data-places]").select_option("Rhamu")
        expect(globe.locator("h3")).to_have_text("Rhamu Affordable Housing")
        globe.locator(".geo-card a").click()
        expect(page.locator(".gallery-image")).to_have_count(5)
        expect(page.locator(".site-pin")).to_have_attribute("href","https://www.google.com/maps/search/?api=1&query=3.9235377409747287,41.222650305557295")
        page.locator(".map-locate").click()
        expect(globe.locator("[data-places]")).to_have_value("Rhamu",timeout=15000)
        globe.locator("[data-do=home]").click()
        globe.locator("[data-places]").select_option("Kigali")
        prior=globe.locator("h3").inner_text()
        globe.locator('[aria-label="Next project"]').click()
        assert globe.locator("h3").inner_text()!=prior
        globe.locator("[data-do=home]").click()
        globe.locator("[data-do=expand]").click()
        expect(globe.locator("[data-do=expand]")).to_have_attribute("aria-expanded","true")
        page.keyboard.press("Escape")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")

        atlas=page.locator("[data-regional]")
        assert atlas.locator(".rp-directory").count()==0 and atlas.locator("[data-atlas-group]").count()==0
        expect(atlas.locator(".rp-map-africa")).to_be_visible()
        atlas.locator('.rp-country-controls [data-country-select="KEN"]').click()
        expect(atlas.locator("[data-atlas-preview-name]")).to_have_text("Kenya")
        expect(atlas.locator("[data-atlas-preview-link]")).to_have_attribute("href","../geographical-index/index.html?country=KEN")
        atlas.locator("[data-atlas-preview-link]").click()
        expect(page.locator("h1")).to_contain_text("Explore our work")
        idx=page.locator("[data-geographical-index]")
        assert idx.locator("[data-country-panel]:visible").count()==1
        assert idx.locator('[data-country-panel="KEN"] [data-atlas-group]:visible').count()==65
        idx.locator("[data-atlas-clear]").click()
        assert idx.locator("[data-atlas-group]:visible").count()==json.loads(Path("site/regional-portfolio.json").read_text())["mapped_reference_groups"]
        assert idx.locator("[data-atlas-unlocated]:visible").count()==10
        idx.locator("input[data-atlas-search]").fill("Johana Ngeno University")
        assert idx.locator("[data-atlas-group]:visible").count()==1
        idx.locator("[data-atlas-clear]").click()
        idx.locator("[data-atlas-precision]").select_option("unlocated")
        assert idx.locator("[data-atlas-group]:visible").count()==0 and idx.locator("[data-atlas-unlocated]:visible").count()==10
        idx.locator("[data-atlas-clear]").click()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        if engine=="chromium" and w in (390,1440):page.screenshot(path=str(out/f"directory-{w}.png"),animations="disabled")
        page.goto(base+"atlas/",wait_until="domcontentloaded")
        atlas=page.locator("[data-regional]")
        atlas.locator("[data-atlas-locality]").select_option("RWA-kigali")
        expect(atlas.locator("[data-atlas-preview-name]")).to_have_text("Kigali / Rwanda")
        expect(atlas.locator("[data-atlas-preview-link]")).to_have_attribute("href","../geographical-index/index.html?city=RWA-kigali")
        atlas.locator("[data-atlas-preview-link]").click()
        idx=page.locator("[data-geographical-index]")
        assert idx.locator("[data-atlas-group]:visible").count()==10
        expect(idx.locator("[data-atlas-locality]")).to_have_value("RWA-kigali")
        assert not errors,errors
        assert not bad,bad
        cases.append({"engine":engine,"viewport":[w,h],"atlas":"pass","country_handoff":"pass","city_handoff":"pass","search":"pass","additional_works":"pass"})
        ctx.close();b.close()
(out/"verification.json").write_text(json.dumps({"status":"passed","cases":cases},indent=2))
print(json.dumps(cases,indent=2))
