"""V1.8 acceptance: source completeness, geographical provenance and real browser interactions."""
import json,threading,functools,http.server,hashlib
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright,expect
ROOT=Path("_site").resolve()
data=json.loads((ROOT/"regional-portfolio.json").read_text())
verified=json.loads(Path("v18-verification.json").read_text())
assert verified["source_hash_verified"] and verified["source_entries_preserved_in_order"]
assert verified["original_classifications"]==13 and verified["missing_references"]==0
mapped={r["id"]:r for c in data["countries"] for g in c["groups"] for r in g["records"]}
unmapped={r["id"]:r for r in data["unlocated_records"]}
assert not set(mapped)&set(unmapped)
assert len(mapped)+len(unmapped)==data["portfolio_total_records"]
assert len(mapped)==verified["mapped_records"]
assert data["country_only_records"]+data["locality_linked_records"]==len(mapped)
places=json.loads(Path("geography/populated-places-v5.1.1.json").read_text())
for l in data["locality_references"]:
    assert any(p["country"]==l["country"] and p["name"]==l["name"] and p["coordinates"]==[l["longitude"],l["latitude"]] for p in places),l
    assert all(r in mapped and mapped[r]["country"]==l["country"] for r in l["records"])
    assert l["count"]==len(l["groups"])
    assert all(any(x["id"]==l["id"] for x in mapped[r]["locality_references"]) for r in l["records"])
source=BeautifulSoup(Path("portfolio-evidence/experience-source.html").read_text(),"html.parser")
index=BeautifulSoup((ROOT/"projects/index.html").read_text(),"html.parser")
assert [x.get_text(" ",strip=True) for x in source.select(".source-project-items li")]==[x.get_text(" ",strip=True) for x in index.select(".atlas-experience-body>ul>li")]
assert len(index.select(".atlas-experience-record"))==13
assert len(index.select("main .directory .work-card"))==data["portfolio_total_records"]
serve=Path("qa-v18-web").resolve();serve.mkdir(exist_ok=True)
project=serve/"tectonics-international-website"
if not project.exists():project.symlink_to(ROOT,target_is_directory=True)
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(serve)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/tectonics-international-website/"
shots=Path("v18-qa");shots.mkdir(exist_ok=True)
report={"static":verified,"cases":[]}
with sync_playwright() as p:
    for engine,w,h,reduced in [("chromium",1440,900,False),("chromium",320,720,False),("chromium",390,844,False),("chromium",768,1024,False),("chromium",2560,1440,False),("chromium",390,844,True),("firefox",1440,900,False),("webkit",1440,900,False)]:
        browser=getattr(p,engine).launch(headless=True)
        ctx=browser.new_context(viewport={"width":w,"height":h},reduced_motion="reduce" if reduced else "no-preference")
        page=ctx.new_page();errors=[];bad=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:bad.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        page.goto(base+"#regional-presence",wait_until="domcontentloaded")
        area=page.locator("[data-regional]")
        assert area.locator(".atlas-locality-marker").count()==len(data["locality_references"])
        assert area.locator("[data-atlas-unlocated]").count()==len(unmapped)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        if engine=="chromium" and w in (1440,390) and not reduced:
            area.locator(".rp-intro").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"atlas-intro-{w}.png"),animations="disabled")
        area.locator('[data-map-view="world"]').click()
        world=area.locator(".rp-map-world")
        original=world.get_attribute("viewBox")
        area.locator('[data-atlas-zoom="in"]').click()
        assert world.get_attribute("viewBox")!=original
        assert area.locator("[data-atlas-scale]").inner_text()!="1.0×"
        area.locator("[data-atlas-pan]").click()
        before=world.get_attribute("viewBox")
        area.locator('[data-atlas-direction="right"]').click()
        assert world.get_attribute("viewBox")!=before
        area.locator("[data-atlas-pan]").click()
        area.locator("[data-atlas-camera-reset]").click()
        assert world.get_attribute("viewBox")==original
        if engine=="chromium" and w in (1440,390) and not reduced:
            area.locator(".rp-map-top").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"atlas-map-{w}.png"),animations="disabled")
        area.locator('[data-map-view="locality"]').click()
        area.locator('[data-atlas-locality]').select_option("RWA-kigali")
        assert area.locator(".rp-country:visible").count()==1
        expect(area.locator("[data-atlas-preview-name]")).to_have_text("Kigali / Rwanda")
        assert area.locator(".rp-record:visible").count()==next(l["count"] for l in data["locality_references"] if l["id"]=="RWA-kigali")
        assert area.locator(".rp-map-wrap").get_attribute("data-view")=="locality"
        area.locator('[data-atlas-locality]').select_option("KEN-nairobi")
        expect(area.locator("[data-atlas-preview-name]")).to_have_text("Nairobi / Kenya")
        if engine=="chromium" and w in (1440,390) and not reduced:
            area.locator(".rp-map-top").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"atlas-city-{w}.png"),animations="disabled")
        area.locator("[data-atlas-clear]").click()
        area.locator("input[data-atlas-search]").fill("Hospital Hill")
        assert area.locator(".rp-record:visible").count()==1
        assert "Hospital Hill" in area.locator(".rp-record:visible").inner_text()
        area.locator("[data-atlas-clear]").click()
        area.locator("[data-atlas-precision]").select_option("unlocated")
        assert area.locator(".rp-country:visible").count()==0
        assert area.locator("[data-atlas-unlocated]:visible").count()==len(unmapped)
        area.locator("input[data-atlas-search]").fill("Kenya Revenue Authority")
        assert area.locator("[data-atlas-unlocated]:visible").count()==1
        area.locator("[data-atlas-clear]").click()
        assert area.locator(".rp-country:visible").count()==len(data["countries"])
        assert area.locator("[data-atlas-unlocated]:visible").count()==len(unmapped)
        page.goto(base+"projects/#experience",wait_until="domcontentloaded")
        assert page.locator(".atlas-experience-record").count()==13
        article=page.locator("#experience-universities")
        article.locator("details>summary").first.click()
        assert article.locator(".atlas-experience-body>ul>li:visible").count()==len(source.select("#universities .source-project-items li"))
        assert "Kenyatta University" in article.inner_text()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        if engine=="chromium" and w in (1440,390) and not reduced:
            page.locator("#experience").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"experience-{w}.png"),animations="disabled")
        assert not errors,errors
        assert not bad,bad
        report["cases"].append({"engine":engine,"viewport":[w,h],"reduced_motion":reduced,"zoom":"pass","pan_controls":"pass","city_selection":"pass","portfolio_search":"pass","unlocated_filter":"pass","experience_source":"pass","overflow":"none","errors":errors})
        ctx.close();browser.close()
    browser=p.chromium.launch(headless=True)
    ctx=browser.new_context(java_script_enabled=False)
    page=ctx.new_page();page.goto(base+"#regional-presence",wait_until="domcontentloaded")
    assert page.locator(".rp-record h4 a").count()==data["mapped_reference_groups"]
    assert page.locator("[data-atlas-unlocated] h4 a").count()==len(unmapped)
    page.goto(base+"projects/#experience",wait_until="domcontentloaded")
    page.locator("#experience-universities details>summary").first.click()
    assert page.locator("#experience-universities .atlas-experience-body>ul>li:visible").count()>0
    ctx.close();browser.close()
report["no_js_fallback"]="pass"
report["status"]="passed"
(shots/"browser-verification.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
