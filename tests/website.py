"""V2.3 visual, navigation, editorial and data regression tests."""
import os
import functools,http.server,json,threading,hashlib
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright,expect
from PIL import Image,ImageStat
ROOT=Path("site").resolve()
geo=json.loads((ROOT/"regional-portfolio.json").read_text())
assert geo["portfolio_total_records"]==107 and geo["eligible_records"]==97
font=json.loads((ROOT/"assets/fonts/source.json").read_text())
for name,sha in font["sha256"].items():assert hashlib.sha256((ROOT/"assets/fonts"/name).read_bytes()).hexdigest()==sha
for p in ROOT.rglob("*.html"):
    s=BeautifulSoup(p.read_text(),"html.parser")
    if s.select_one('meta[http-equiv="refresh"]'):
        assert p.parent.name in ('projects','expertise','contact')
        assert s.select_one('link[rel=canonical]') and s.select_one('a[href]')
        continue
    assert [a.get_text(" ",strip=True).split(" ↗")[0] for a in s.select("header #navigation a")]==["Practice","Project Portfolio","Management Structure","Services","Gallery","Contacts"], p
    assert not s.select_one(".v17-social") and "Official social links pending" not in s.get_text()
    assert s.select_one(".v17-footer-glass a[href$='#careers']")
    a=next((a for a in s.select(".v17-footer-glass a[href]") if a.get_text(" ",strip=True)=="Regional atlas"),None)
    assert a is not None,p
    pageurl="https://example.test/tectonics-international-website/"+p.relative_to(ROOT).as_posix()
    assert urljoin(pageurl,a["href"])=="https://example.test/tectonics-international-website/atlas/index.html",(p,a["href"])
class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return super().translate_path(path.removeprefix("/tectonics-international-website"))
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0), functools.partial(Handler,directory=str(Path("site").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/tectonics-international-website/"
out=Path("v23-qa");out.mkdir(exist_ok=True);cases=[]
with sync_playwright() as p:
    for engine,w,h in [("chromium",320,720),("chromium",390,844),("chromium",768,1024),("chromium",1440,900),("chromium",2560,1440),("firefox",1440,900),("webkit",390,844)]:
        if os.getenv("CHROME_ONLY") and engine!="chromium":continue
        browser=getattr(p,engine).launch(headless=True, executable_path=os.getenv("CHROME_PATH"))
        ctx=browser.new_context(viewport={"width":w,"height":h},reduced_motion="reduce")
        page=ctx.new_page();errors=[];bad=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:bad.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        def no_overflow():
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),page.evaluate("""()=>[...document.querySelectorAll('body *')].filter(e=>{let r=e.getBoundingClientRect();return r.width&&r.right>innerWidth+3}).slice(0,8).map(e=>[e.tagName,e.className?.baseVal||e.className,e.getBoundingClientRect().right])""")
        page.goto(base,wait_until="domcontentloaded")
        page.evaluate("document.fonts.ready")
        assert page.evaluate("document.fonts.check('400 16px \"Inter Variable\"')")
        assert page.locator(".opening-stack>.panel").count()==4
        assert page.locator(".rp-directory").count()==0
        im=page.locator("#chapter-01 .hero-media img");im.evaluate("(i)=>i.decode()")
        assert im.evaluate("(img)=>{const r=img.getBoundingClientRect();return r.left<=1 && r.right>=innerWidth-1}")
        assert page.evaluate("""()=>{const a=document.querySelector('#chapter-01 .image-credit').getBoundingClientRect(),b=document.querySelector('.chapter-nav').getBoundingClientRect();return !b.width||a.bottom<=b.top||a.right<=b.left}"""),w
        assert "naivasha-" in im.get_attribute("src")
        assert im.evaluate("(i)=>getComputedStyle(i).objectFit")=="cover"
        assert page.locator("#chapter-03 .v16-durable").evaluate("(e)=>getComputedStyle(e).backgroundColor")=="rgba(0, 0, 0, 0)"
        assert page.locator("#chapter-03").evaluate("(e)=>getComputedStyle(e).backgroundColor")=="rgb(184, 77, 12)"
        no_overflow()
        if engine=="chromium" and w in (390,1440):page.screenshot(path=str(out/f"home-{w}.png"),animations="disabled")
        if w<=760:
            expect(page.locator(".film button")).to_have_count(4)
            expect(page.locator("#chapter-01.playing")).to_have_count(0)
            page.locator(".menu").click()
            expect(page.locator("#navigation.open")).to_be_visible()
            assert page.locator("main").evaluate("m=>m.inert")
            page.keyboard.press("Escape")
            expect(page.locator("#navigation")).to_be_hidden()
            for i in [1,2,3,0]:
                button=page.locator(".film button").nth(i)
                button.click()
                expect(button).to_have_attribute("aria-pressed","true")
                assert page.locator("#chapter-01 .hero-media img").last.evaluate("im=>im.complete && im.naturalWidth>0")
            no_overflow()
        works=page.locator("#chapter-05")
        works.scroll_into_view_if_needed()
        assert works.locator(".switch-tabs").count()==0
        for name in ["Emurua Dikirr Affordable Housing","Marigat Affordable Housing","Rhamu Affordable Housing","Shelter Afrique headquarters","Johana Ngeno University"]:
            works.locator("[data-next]").click()
            expect(works.locator("[data-title]")).to_have_text(name)
            assert works.locator(".featured-media img").last.evaluate("e=>e.naturalWidth>0")
            no_overflow()
        assert page.locator("footer .closing-brand span").last.evaluate("el=>getComputedStyle(el).color")=="rgb(252, 111, 0)"
        page.locator("#regional-presence").scroll_into_view_if_needed()
        expect(page.locator("#chapter-name")).to_have_text("Regional presence")
        page.locator("#regional-presence a.round-link").click()
        assert page.url.endswith("atlas/index.html")
        atlas=page.locator("[data-regional]")
        expect(atlas.locator(".rp-map-africa")).to_be_visible()
        atlas.locator('.rp-country-controls [data-country-select="KEN"]').click()
        expect(atlas.locator("[data-atlas-preview-name]")).to_have_text("Kenya")
        atlas.locator('[data-atlas-locality]').select_option("RWA-kigali")
        expect(atlas.locator("[data-atlas-preview-name]")).to_have_text("Kigali / Rwanda")
        no_overflow()
        if engine=="chromium" and w in (390,1440):
            atlas.locator(".v21-map-surface").scroll_into_view_if_needed()
            page.screenshot(path=str(out/f"atlas-{w}.png"),animations="disabled")
        page.goto(base+"project-portfolio/",wait_until="domcontentloaded")
        expect(page.locator(".plate")).to_have_count(5)
        page.locator(".plate-tools button").last.click()
        expect(page.locator(".plate:visible h2")).to_have_text("Johana Ngeno University")
        page.locator(".views button").last.click()
        expect(page.locator(".directory .as-list")).to_be_visible()
        page.locator(".views button").first.click()
        assert page.locator(".directory .work-card").count()==107
        assert page.locator(".directory .work-card:visible").count()==18
        page.locator("[data-v23-more]").click()
        assert page.locator(".directory .work-card:visible").count()==36
        page.locator("[data-search-input]").fill("Johana Ngeno University")
        assert page.locator(".directory .work-card:visible").count()==1
        page.locator(".directory .work-card:visible").click()
        assert "johana-ngeno-university" in page.url
        expect(page.locator("h1")).to_have_text("Johana Ngeno University")
        assert page.locator(".v23-case-gallery .gallery-image").count()==9
        no_overflow()
        if engine=="chromium" and w in (390,1440):page.screenshot(path=str(out/f"case-study-{w}.png"),animations="disabled")
        page.goto(base+"design-intelligence/",wait_until="domcontentloaded")
        lab=page.locator(".tower-v22")
        poster=lab.locator("[data-study-poster]");poster.scroll_into_view_if_needed();page.wait_for_function("()=>{const im=document.querySelector('[data-study-poster]');return im.complete&&im.naturalWidth>0}");poster.evaluate("(i)=>i.decode()")
        expect(poster).to_be_visible()
        assert poster.evaluate("(i)=>i.naturalWidth>0 && getComputedStyle(i).visibility==='visible' && Number(getComputedStyle(i).opacity)>.9")
        # Verify the painted image, not only the loaded asset.
        pic=out/f"painted-study-{engine}-{w}.png";poster.screenshot(path=str(pic),animations="disabled")
        with Image.open(pic) as im:assert max(ImageStat.Stat(im.convert("RGB")).stddev)>12,"Blank study viewport"
        lab.locator('[data-design-step="2"]').click()
        expect(lab.locator("[data-design-counter]")).to_have_text("03 / 05")
        page.wait_for_function("()=>{const im=document.querySelector('[data-study-poster]');return im.complete&&im.naturalWidth>0}");poster.evaluate("(i)=>i.decode()");expect(poster).to_be_visible()
        no_overflow()
        page.goto(base+"services/",wait_until="domcontentloaded")
        page.locator(".model-image").evaluate("img=>img.decode()")
        no_overflow()
        page.goto(base+"services/architecture/",wait_until="domcontentloaded")
        assert page.locator(".v21-service-credit strong").inner_text()=="Johana Ngeno University"
        assert page.locator(".route-caption").count()==0
        page.goto(base+"practice/",wait_until="domcontentloaded")
        hero=page.locator(".practice-sunset")
        hero.locator("img").evaluate("img=>img.decode()")
        scene=hero.locator(".sunset-scene")
        expect(scene).to_have_css("animation-name","none")
        page.emulate_media(reduced_motion="no-preference")
        expect(scene).to_have_css("animation-play-state","running")
        expect(scene).to_have_css("animation-name","glass-drift")
        if engine=="chromium":
            assert hero.locator(".sunset-light").evaluate("el=>getComputedStyle(el,'::before').animationName")=="glass-reflection"
        page.locator(".motion-toggle").click()
        expect(scene).to_have_css("animation-name","none")
        page.locator(".motion-toggle").click()
        expect(scene).to_have_css("animation-name","glass-drift")
        page.emulate_media(reduced_motion="reduce")
        expect(scene).to_have_css("animation-name","none")
        no_overflow()
        page.goto(base+"management-structure/",wait_until="domcontentloaded")
        expect(page.locator("#founder img")).to_have_count(0)
        expect(page.locator("#founder h2")).to_contain_text("Mulyungi")
        assert page.locator(".discipline").count()==10
        page.locator("#civil summary").click()
        expect(page.locator("#civil figure")).to_be_visible()
        expect(page.locator("#director figure")).to_be_hidden()
        no_overflow()
        page.goto(base+"clients/",wait_until="domcontentloaded")
        assert page.locator(".identity-mark img").count()==14
        no_overflow()
        page.goto(base+"contacts/",wait_until="domcontentloaded")
        assert page.locator(".v23-enquiry-choice a[href^='mailto:']").count()==1
        assert page.locator("#careers").count()==1
        assert not errors,errors
        assert not bad,bad
        cases.append({"engine":engine,"viewport":[w,h],"font":"loaded","homepage":"pass","atlas":"pass","portfolio":"pass","painted_study":"pass","services":"pass","clients":"pass","contact":"pass","overflow":"none"})
        ctx.close();browser.close()
(out/"verification.json").write_text(json.dumps({"status":"passed","cases":cases},indent=2));print(json.dumps(cases,indent=2))
