"""V1.7 geographical integrity, interaction, footer and baseline lab checks."""
import json,threading,functools,http.server,hashlib,statistics,subprocess,sys
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright,expect
ROOT=Path("_site").resolve()
data=json.loads((ROOT/"regional-portfolio.json").read_text())
verified=json.loads(Path("v17-verification.json").read_text())
countries=data["countries"]
assert len(countries)==len({c["code"] for c in countries})
assert sum(c["count"] for c in countries)==data["mapped_reference_groups"]
assert verified["missing"]==0 and verified["social_links_active"]==0
assert set(c["name"] for c in countries)=={"Kenya","Rwanda","Tanzania","Uganda","Botswana","Egypt"}
index=BeautifulSoup((ROOT/"projects/index.html").read_text(),"html.parser")
public={a["href"].split("/")[2]:a for a in index.select("main .directory .work-card")}
for c in countries:
    assert c["count"]==len(c["groups"])
    for g in c["groups"]:
        assert g["display"] in g["records"]
        for r in g["records"]:
            a=public[r["id"]];assert a["data-country-verified"]==c["code"]
            assert a["data-engagement-id"]==g["id"]
            assert a["data-publication-status"]=="published"
            assert r["precision"]=="country" and r["location_evidence"]
            assert (ROOT/r["url"]).is_file()
            if r["image"]:assert (ROOT/r["image"]).is_file()
assert len(list(ROOT.rglob("*.html")))==122
for path in ROOT.rglob("*.html"):
    soup=BeautifulSoup(path.read_text(),"html.parser")
    footer=soup.select_one(".v17-footer-glass");assert footer,path
    assert len(footer.select(".v17-social span[role=img]"))==4
    assert len(footer.select(".v17-social a"))==0
    assert len(footer.select(".v17-social svg"))==4
    assert footer.select_one("a[href='mailto:info@tectonics.co.ke']")
    assert footer.select_one("a[href='tel:+254708085733']")
    assert footer.select_one("[data-copyright-year]")
    assert soup.select_one(".v16-glass-nav")
sync=json.loads(Path("v17-sync-verification.json").read_text())
assert sync["pass"] and sync["excluded_country"]=="UGA"
serve=Path("qa-v17-web").resolve();serve.mkdir(exist_ok=True)
for name,source in [("tectonics-international-website",ROOT),("baseline",Path("_site_v14_baseline").resolve())]:
    link=serve/name
    if not link.exists():link.symlink_to(source,target_is_directory=True)
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(serve)))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f"http://127.0.0.1:{server.server_port}/";base=origin+"tectonics-international-website/"
shots=Path("v17-qa");shots.mkdir(exist_ok=True)
report={"cases":[],"static":{"country_counts":verified["country_counts"],"groups":verified["mapped_reference_groups"],"source_records":verified["mapped_records"],"unresolved":verified["unresolved_records"],"internal_references":verified["references_checked"]},"synchronization":sync,"performance":{"method":"Three fresh-context unthrottled local Chromium desktop samples per build; median LCP and CLS. Not field Core Web Vitals. INP not established."}}
with sync_playwright() as p:
    for engine,w,h,reduced in [("chromium",1440,900,False),("chromium",320,720,False),("chromium",390,844,False),("chromium",768,1024,False),("chromium",2560,1440,False),("chromium",844,390,False),("chromium",390,844,True),("firefox",1440,900,False),("webkit",1440,900,False)]:
        b=getattr(p,engine).launch(headless=True)
        ctx=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce" if reduced else "no-preference")
        page=ctx.new_page();errors=[];failed=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:failed.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        page.goto(base,wait_until="domcontentloaded")
        area=page.locator("[data-regional]")
        assert area.count()==1 and page.locator(".rp-marker").count()==2*len(countries)
        assert page.locator(".rp-country-controls button").count()==len(countries)
        page.locator(".rp-intro").scroll_into_view_if_needed()
        if engine=="chromium" and w in (1440,390) and not reduced:
            page.locator(".rp-map-wrap").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"regional-map-{w}.png"),animations="disabled")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        modes=area.locator("[data-map-view]")
        modes.filter(has_text="World").click()
        assert area.locator(".rp-map-world").is_visible()
        modes.filter(has_text="Africa detail").click()
        assert area.locator(".rp-map-africa").is_visible()
        chosen=area.locator('.rp-country-controls [data-country-select="RWA"]')
        chosen.click()
        expect(chosen).to_have_attribute("aria-pressed","true")
        expect(area.locator('[data-country-panel="RWA"]')).to_be_visible()
        assert area.locator(".rp-country:visible").count()==1
        assert area.locator('[data-country-panel="RWA"] .rp-record').count()==next(c["count"] for c in countries if c["code"]=="RWA")
        # Test the actual SVG keyboard link and focus transfer.
        marker=area.locator('.rp-map-africa [data-country-select="UGA"]')
        marker.focus()
        page.keyboard.press("Enter")
        expect(area.locator('[data-country-panel="UGA"]')).to_be_visible()
        assert area.locator(".rp-country:visible").count()==1
        assert page.evaluate("document.activeElement.closest('[data-country-panel]')?.dataset.countryPanel")=="UGA"
        region=next(c["region"] for c in countries if c["code"]=="EGY")
        area.locator(f'[data-region-filter="{region}"]').click()
        assert area.locator(".rp-country:visible").count()==sum(c["region"]==region for c in countries)
        area.locator("[data-map-reset]").click()
        assert area.locator(".rp-country:visible").count()==len(countries)
        # Open a verified source project link and return through real browser history.
        chosen.click()
        record=area.locator('[data-country-panel="RWA"] .rp-record h4 a').first
        target=record.get_attribute("href");record.click()
        assert page.url.endswith(target)
        page.go_back(wait_until="domcontentloaded")
        assert page.locator("[data-regional]").count()==1
        footer=page.locator(".v17-footer-glass")
        footer.scroll_into_view_if_needed()
        word=footer.locator(".closing-brand")
        assert word.evaluate("(e)=>[...e.children].every(s=>s.scrollWidth<=e.clientWidth+2)")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        assert footer.locator(".v17-social svg").count()==4
        if engine=="chromium" and w in (1440,390) and not reduced:
            page.screenshot(path=str(shots/f"footer-{w}.png"),animations="disabled")
        # Footer regional link works from deep project pages.
        page.goto(base+target,wait_until="domcontentloaded")
        page.locator(".v17-footer-glass a").filter(has_text="Regional presence").click()
        assert page.url.endswith("#regional-presence")
        assert page.locator("#regional-presence").is_visible()
        assert not errors,errors
        assert not failed,failed
        report["cases"].append({"engine":engine,"viewport":[w,h],"reduced_motion":reduced,"map_selection":"pass","keyboard_marker":"pass","region_filter":"pass","reset":"pass","source_navigation":"pass","footer":"pass","overflow":"none","errors":errors})
        ctx.close();b.close()
    # Without JavaScript the same data and source links remain accessible.
    b=p.chromium.launch(headless=True)
    ctx=b.new_context(java_script_enabled=False)
    page=ctx.new_page();page.goto(base,wait_until="domcontentloaded")
    assert page.locator(".rp-country:visible").count()==len(countries)
    assert page.locator(".rp-record h4 a").count()==data["mapped_reference_groups"]
    ctx.close()
    report["no_js_directory"]="pass"
    for label,url in [("baseline_v14",origin+"baseline/"),("v17",base)]:
        samples=[]
        for _ in range(3):
            ctx=b.new_context(viewport={"width":1440,"height":900})
            page=ctx.new_page()
            page.add_init_script("""window.lab={lcp:null,cls:0};try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.lab.lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.lab.cls+=e.value}).observe({type:'layout-shift',buffered:true})}catch{}""")
            page.goto(url,wait_until="load")
            page.wait_for_timeout(1000)
            samples.append(page.evaluate("window.lab"))
            ctx.close()
        valid=[x["lcp"] for x in samples if x["lcp"] is not None]
        report["performance"][label]={"samples":samples,"median_lcp_ms":round(statistics.median(valid),1) if valid else None,"median_cls":round(statistics.median(x["cls"] for x in samples),4)}
    b.close()
report["status"]="passed"
(shots/"browser-verification.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
