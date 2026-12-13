"""Targeted V1.5 launch checks, in addition to the complete V1.4 browser suite."""
import json, threading, functools, http.server
from pathlib import Path
from xml.etree import ElementTree
from playwright.sync_api import sync_playwright, expect
from bs4 import BeautifulSoup
root=Path("_site").resolve()
serve=Path("qa-v15-web").resolve();serve.mkdir(exist_ok=True)
project=serve/"tectonics-international-website"
if not project.exists():project.symlink_to(root,target_is_directory=True)
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(serve)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/tectonics-international-website/"
live="https://houseofrender254-pixel.github.io/tectonics-international-website/"
urls=[e.text for e in ElementTree.parse(root/"sitemap.xml").getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
assert len(urls)==len(set(urls))==16
for url in urls:
    assert url.startswith(live)
    path=root/url[len(live):]/"index.html"
    s=BeautifulSoup(path.read_text(),"html.parser")
    assert s.select_one('link[rel="canonical"]')["href"]==url
    assert s.select_one('meta[name="robots"]')["content"].startswith("index,")
    assert s.select_one('meta[property="og:image"]')
    assert s.select_one('meta[property="og:description"]')
assert not (root/"CNAME").exists(),"Unapproved custom domain"
shots=Path("v15-qa");shots.mkdir(exist_ok=True)
report={"sitemap_urls":len(urls),"cases":[]}
with sync_playwright() as p:
    for engine,w,h in [("chromium",1440,900),("chromium",390,844),("firefox",1440,900),("webkit",1440,900)]:
        b=getattr(p,engine).launch(headless=True)
        ctx=b.new_context(viewport={"width":w,"height":h},accept_downloads=True)
        page=ctx.new_page();errors=[];failed=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:failed.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
        page.goto(base+"practice/",wait_until="domcontentloaded")
        expect(page.locator("html")).to_have_class(__import__("re").compile("v15-motion"))
        page.locator(".motion-toggle").click()
        expect(page.locator("html")).to_have_class(__import__("re").compile("reduced-motion"))
        assert not page.locator("html").evaluate("(e)=>e.classList.contains('v15-motion')")
        page.locator(".motion-toggle").click()
        expect(page.locator("html")).to_have_class(__import__("re").compile("v15-motion"))
        page.goto(base+"contact/",wait_until="domcontentloaded")
        f=page.locator("#contact-form")
        assert not f.evaluate("(f)=>f.checkValidity()")
        f.locator('[name="name"]').fill("QA Visitor")
        f.locator('[name="organisation"]').fill("Test Organisation")
        f.locator('[name="email"]').fill("qa@example.invalid")
        f.locator('[name="brief"]').fill("Synthetic acceptance test. Do not send.")
        f.locator('button[type="submit"]').click()
        expect(f.locator("[data-enquiry-draft]")).to_be_visible()
        preview=f.locator("#enquiry-preview")
        assert "qa@example.invalid" in preview.input_value()
        assert "To: info@tectonics.co.ke" in preview.input_value()
        expect(f.locator("[data-enquiry-open]")).to_have_attribute("href",__import__("re").compile("^mailto:info@tectonics\\.co\\.ke\\?"))
        assert "No enquiry has been sent." in f.locator("[data-form-status]").inner_text()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        if engine=="chromium":
            f.locator("[data-enquiry-draft]").scroll_into_view_if_needed()
            page.screenshot(path=str(shots/f"enquiry-{w}.png"),animations="disabled")
        with page.expect_download() as event:f.locator("[data-enquiry-download]").click()
        assert event.value.suggested_filename=="TECTONICS-enquiry-draft.txt"
        saved=Path(event.value.path()).read_text(encoding="utf-8")
        assert saved==preview.input_value()
        f.locator('[name="brief"]').fill("X"*2500)
        expect(f.locator("[data-enquiry-draft]")).to_be_hidden()
        f.locator('button[type="submit"]').click()
        expect(f.locator("[data-enquiry-draft]")).to_be_visible()
        expect(f.locator("[data-enquiry-open]")).to_be_hidden()
        assert "X"*2500 in preview.input_value()
        assert "too long" in f.locator("[data-draft-status]").inner_text()
        f.locator("[data-enquiry-copy]").click()
        expect(f.locator("[data-draft-status]")).to_have_text(__import__("re").compile("Draft (copied|selected)"))
        assert not errors,errors
        assert not failed,failed
        report["cases"].append({"engine":engine,"viewport":[w,h],"motion_toggle":"pass","local_enquiry_draft":"pass","long_message":"pass","copy_or_selection":"pass","download":"pass","no_submission":"pass","errors":errors})
        ctx.close();b.close()
report["status"]="passed"
(shots/"browser-launch-verification.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
