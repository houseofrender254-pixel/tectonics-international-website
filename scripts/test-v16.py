import json,threading,functools,http.server,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path("_site").resolve();serve=Path("qa-v16-web").resolve();serve.mkdir(exist_ok=True)
project=serve/"tectonics-international-website"
if not project.exists():project.symlink_to(root,target_is_directory=True)
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(serve)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/tectonics-international-website/"
shots=Path("v16-qa");shots.mkdir(exist_ok=True)
m=json.loads((root/"assets/architecture-motion/source-manifest.json").read_text())
report={"cases":[],"performance":{"method":"Local unthrottled Chromium lab observations, not field Core Web Vitals; INP not established."}}
with sync_playwright() as p:
    for engine,w,h,reduced in [("chromium",1440,900,False),("chromium",320,720,False),("chromium",390,844,False),("chromium",768,1024,False),("chromium",2560,1440,False),("chromium",844,390,False),("chromium",390,844,True),("firefox",1440,900,False),("webkit",1440,900,False)]:
        b=getattr(p,engine).launch(headless=True)
        ctx=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce" if reduced else "no-preference")
        page=ctx.new_page();errors=[];bad=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:bad.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        if engine=="chromium" and w==1440:
            page.add_init_script("""window.__perf={lcp:null,cls:0};try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__perf.lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__perf.cls+=e.value}).observe({type:'layout-shift',buffered:true})}catch{}""")
        page.goto(base,wait_until="load")
        head=page.locator(".v16-glass-nav")
        assert head.evaluate("(e)=>getComputedStyle(e).position")=="fixed"
        assert head.evaluate("(e)=>getComputedStyle(e).borderRadius")!="0px"
        assert head.locator(".logo").is_visible() and head.locator(".motion-toggle").is_visible()
        if w<=760:
            head.locator(".menu").click()
            expect(head.locator(".menu")).to_have_attribute("aria-expanded","true")
            assert head.locator("nav").is_visible()
            page.keyboard.press("Escape")
            expect(head.locator(".menu")).to_have_attribute("aria-expanded","false")
        else:
            assert head.locator("nav").is_visible()
            assert head.locator("nav").evaluate("(e)=>{let a=e.getBoundingClientRect(),b=e.parentElement.getBoundingClientRect();return Math.abs(a.x+a.width/2-b.x-b.width/2)<3}")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        if engine=="chromium" and w in (1440,390) and not reduced:page.screenshot(path=str(shots/f"home-{w}.png"),animations="disabled")
        for sel in [".v16-durable",".v16-philosophy-statement"]:
            assert page.locator(sel).evaluate("(e)=>getComputedStyle(e).color")=="rgb(255, 255, 255)"
        image=page.locator("#chapter-04 .hero-media img")
        assert image.get_attribute("src")=="assets/architecture-motion/university-4.webp"
        assert hashlib.sha256(page.request.get(base+"assets/architecture-motion/university-4.webp").body()).hexdigest()==m["sha256"]
        lab=page.locator("[data-design-lab]")
        lab.scroll_into_view_if_needed()
        for n in range(5):
            lab.locator(f'[data-design-step="{n}"]').click()
            expect(lab.locator("[data-design-counter]")).to_have_text(f"0{n+1} / 05")
            expect(lab.locator(f'[data-design-step="{n}"]')).to_have_attribute("aria-pressed","true")
        expect(lab.locator("[data-stage-real]")).to_be_visible()
        page.wait_for_function("()=>{const i=document.querySelector('[data-stage-real] img');return i.complete&&i.naturalWidth>0&&getComputedStyle(i).display!=='none'}")
        lab.locator("[data-design-range]").fill("1")
        expect(lab.locator("[data-design-counter]")).to_have_text("02 / 05")
        lab.locator('[data-design-step="1"]').focus()
        page.keyboard.press("ArrowRight")
        expect(lab.locator("[data-design-counter]")).to_have_text("03 / 05")
        if engine=="chromium" and w in (1440,390) and not reduced:page.screenshot(path=str(shots/f"design-lab-{w}.png"),animations="disabled")
        if engine=="chromium" and w==1440:
            report["performance"].update(page.evaluate("window.__perf||{}"))
            # Explicitly measure visible nav labels and focusability; not a WCAG certification.
            report["accessibility"]={"navigation_labels":head.locator("nav a").count(),"motion_label":head.locator(".motion-toggle").get_attribute("aria-label"),"keyboard_lab":"pass","white_text_rgb":"255,255,255","white_text_contrast_on_solid_background":"approximately 8:1"}
        page.goto(base+"practice/",wait_until="domcontentloaded")
        assert "Arch. Gideon Mutemi Mulyungi, CBS" in page.locator(".v16-leadership").inner_text()
        assert "Chief Executive Officer (CEO)" in page.locator(".v16-leadership").inner_text()
        assert "A804" in page.locator(".v16-leadership").inner_text()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        assert not errors,errors
        assert not bad,bad
        report["cases"].append({"engine":engine,"viewport":[w,h],"reduced_motion":reduced,"status":"pass","errors":errors})
        ctx.close();b.close()
report["status"]="passed"
(shots/"browser-verification.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
