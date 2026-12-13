"""End-to-end checks of the assembled V1.4 static site using real browser engines."""
import json, os, threading, functools, hashlib, http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path("_site").resolve()
serve=Path("qa-web").resolve()
serve.mkdir(exist_ok=True)
project=serve/"tectonics-international-website"
if not project.exists(): project.symlink_to(root,target_is_directory=True)
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(serve))
httpd=http.server.ThreadingHTTPServer(("127.0.0.1",0),handler)
threading.Thread(target=httpd.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{httpd.server_port}/tectonics-international-website/"
shots=Path("v14-qa")
shots.mkdir(exist_ok=True)
report={"cases":[],"errors":[]}
def visible_images(page,selector):
    items=page.locator(selector)
    for i in range(items.count()):
        im=items.nth(i)
        im.evaluate("(im)=>{im.loading='eager'}")
        im.evaluate("(im)=>im.decode()")
        assert im.evaluate("(im)=>im.complete && im.naturalWidth>0"),selector
    return items.count()
def no_overflow(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),page.url
def run_case(browser,engine,w,h,mobile=False,reduced=False):
    ctx=browser.new_context(viewport={"width":w,"height":h},has_touch=mobile,is_mobile=mobile if engine=="chromium" else False,reduced_motion="reduce" if reduced else "no-preference")
    page=ctx.new_page(); errors=[]; failed=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("response",lambda r:failed.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
    page.goto(base,wait_until="domcontentloaded")
    page.locator(".hero-title").wait_for()
    color=page.locator(".hero-title .word-mask:nth-child(2) > span").evaluate("(e)=>getComputedStyle(e).color")
    assert color=="rgb(252, 111, 0)",color
    assert page.locator(".hero-title .word-mask:first-child > span").evaluate("(e)=>getComputedStyle(e).color")!="rgb(252, 111, 0)"
    assert page.locator(".opening-stack>.panel").count()==4
    no_overflow(page)
    if engine=="chromium" and (w,h)==(1440,900):
        page.screenshot(path=str(shots/"homepage-desktop.png"),animations="disabled")
    page.goto(base+"gallery/",wait_until="domcontentloaded")
    page.locator(".cg-hero-title").wait_for()
    assert page.locator(".cg-opening>.panel").count()==2
    assert visible_images(page,".company-gallery-v14 img")==5
    no_overflow(page)
    if reduced:
        assert page.locator(".cg-opening>.panel").first.evaluate("(e)=>getComputedStyle(e).position")!="sticky"
    if engine=="chromium" and w in (1440,390):
        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
        page.screenshot(path=str(shots/f"gallery-hero-{w}.png"),animations="disabled")
    hero_link=page.locator(".cg-hero-credit")
    hero_link.click()
    assert page.locator(".company-viewer").evaluate("(d)=>d.open")
    assert page.locator(".cv-count").inner_text()=="04 / 05"
    page.locator(".company-viewer img").evaluate("(i)=>i.decode()")
    page.keyboard.press("ArrowRight")
    assert page.locator(".cv-count").inner_text()=="05 / 05"
    page.locator(".cv-next").click()
    assert page.locator(".cv-count").inner_text()=="01 / 05"
    page.locator(".cv-prev").click()
    assert page.locator(".cv-count").inner_text()=="05 / 05"
    # Dispatch touch events to test touch handler independently of the browser's mouse.
    if mobile:
        page.locator(".cv-stage").evaluate("""e=>{const start=new Touch({identifier:1,target:e,clientX:250,clientY:150});const end=new Touch({identifier:1,target:e,clientX:100,clientY:151});e.dispatchEvent(new TouchEvent('touchstart',{touches:[start],changedTouches:[start],bubbles:true}));e.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[end],bubbles:true}))}""")
        assert page.locator(".cv-count").inner_text()=="01 / 05"
    page.locator(".company-viewer img").evaluate("(i)=>i.decode()")
    if engine=="chromium" and w in (1440,390):
        page.screenshot(path=str(shots/f"gallery-viewer-{w}.png"),animations="disabled")
    page.keyboard.press("Escape")
    assert not page.locator(".company-viewer").evaluate("(d)=>d.open")
    assert page.locator(".cg-hero-credit").evaluate("(e)=>document.activeElement===e")
    page.locator(".cg-portrait-pair").scroll_into_view_if_needed()
    if engine=="chromium" and w in (1440,390):
        page.screenshot(path=str(shots/f"gallery-editorial-{w}.png"),animations="disabled")
    page.goto(base+"clients/",wait_until="domcontentloaded")
    assert page.locator(".cu-ledger img").count()==4
    assert page.locator(".cu-history .client-logo img").count()==2
    assert page.locator("[data-client-showcase]").count()==0
    assert visible_images(page,".cu-ledger img,.cu-history .client-logo img")==6
    assert page.locator(".cu-ledger img").evaluate_all("(a)=>a.every(i=>getComputedStyle(i).objectFit==='contain'&&getComputedStyle(i).filter==='none')")
    no_overflow(page)
    if engine=="chromium" and w in (1440,390):
        page.locator(".cu-identity-section").scroll_into_view_if_needed()
        page.screenshot(path=str(shots/f"clients-{w}.png"),animations="disabled")
    page.goto(base+"gallery/architectural-archive/",wait_until="domcontentloaded")
    assert page.locator("main [data-full]").count()>0
    no_overflow(page)
    if w<=760:
        assert page.locator(".menu").is_visible()
        page.locator(".menu").click()
        assert page.locator("#navigation").evaluate("(e)=>e.classList.contains('open')")
        page.keyboard.press("Escape")
        assert not page.locator("#navigation").evaluate("(e)=>e.classList.contains('open')")
    else:
        assert page.locator("#navigation").is_visible()
        assert page.locator("#navigation .navlink").count()==6
    page.goto(base+"contact/",wait_until="domcontentloaded")
    assert page.locator("#contact-form").count()==1
    assert not page.locator("#contact-form").evaluate("(f)=>f.checkValidity()")
    no_overflow(page)
    assert not errors,errors
    assert not failed,failed
    report["cases"].append(dict(engine=engine,width=w,height=h,mobile=mobile,reduced_motion=reduced,homepage_color=color,company_photos=5,client_logos=6,lightbox="navigation, wrap, escape, focus return"+(", synthetic swipe" if mobile else ""),overflow="none",status="passed"))
    ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    for args in [(1440,900,False,False),(768,1024,False,False),(390,844,True,False),(2560,1440,False,False),(844,390,True,False),(390,844,True,True)]:
        run_case(b,"chromium",*args)
    b.close()
    for name in ("firefox","webkit"):
        b=getattr(p,name).launch(headless=True)
        run_case(b,name,1440,900)
        b.close()
report["status"]="passed"
(shots/"browser-verification.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
