"""V1.5: scoped cinematic motion, launch metadata and local enquiry composer.
No DNS, third-party submission service, project records or image assets are changed.
"""
import json, re, sys, hashlib
from pathlib import Path
from urllib.parse import urljoin
from xml.etree.ElementTree import Element, SubElement, ElementTree, register_namespace
from bs4 import BeautifulSoup

root=Path(sys.argv[1] if len(sys.argv)>1 else "_site").resolve()
base="https://houseofrender254-pixel.github.io/tectonics-international-website/"
brand="TECTONICS INTERNATIONAL"
pages=sorted(root.rglob("*.html"))
assert len(pages)==122
indexable={"index.html","practice/index.html","services/index.html","sectors/index.html","expertise/index.html","projects/index.html","gallery/index.html","clients/index.html","contact/index.html"}
indexable.update(str(p.relative_to(root)) for p in (root/"services").glob("*/index.html"))
assert len(indexable)==16
descriptions={
"index.html":"Tectonics International provides architecture, planning, interior design and project management services across East and Central Africa. Established in 2007.",
"practice/index.html":"Discover Tectonics International's practice, design philosophy and professional approach to architecture, planning, interior design and project management.",
"services/index.html":"Explore architectural design, investigation and planning, tender assistance, project management, interior design, operation and maintenance, and construction supervision.",
"sectors/index.html":"Explore documented experience across educational, residential, commercial, healthcare and institutional sectors from the Tectonics International company profile.",
"expertise/index.html":"Explore documented architectural and project delivery capabilities, from investigation and design to tender assistance, construction supervision and operation.",
"projects/index.html":"Browse selected previous works, proposals and competition records documented in the Tectonics International company profile.",
"gallery/index.html":"Discover authentic Tectonics International company photography, including presentations, drawing reviews, coordination and on-site project discussions.",
"clients/index.html":"Explore public-sector programme identities and historical project references presented by Tectonics International.",
"contact/index.html":"Contact Tectonics International in Karen, Nairobi, for architectural, planning, interior design and project management enquiries.",
}
def parse(path):return BeautifulSoup(path.read_text(encoding="utf-8"),"html.parser")
def put_meta(s,key,value,kind="name"):
    found=s.head.find_all("meta",attrs={kind:key})
    for extra in found[1:]:extra.decompose()
    if found:found[0]["content"]=value
    else:s.head.append(s.new_tag("meta",attrs={kind:key,"content":value}))
def clean(t):return " ".join(t.split())
def limited(t,limit=158):
    t=clean(t)
    if len(t)<=limit:return t
    return t[:limit-1].rsplit(" ",1)[0]+"…"
def canonical(rel):return base+("" if rel=="index.html" else rel.removesuffix("index.html"))
def resolve_image(s,rel):
    im=s.select_one("main .hero-media img, main .route-image img, main .cu-image img")
    path=im.get("src") if im else None
    if path and not path.startswith(("http:","https:","data:")):
        result=(root/rel).parent/path
        if result.resolve().is_relative_to(root) and result.is_file():
            return base+str(result.resolve().relative_to(root)),im.get("alt",brand)
    return base+"assets/brand/tectonics-international-display.png",brand
records=[]
for p in pages:
    rel=str(p.relative_to(root));s=parse(p);head=s.head
    assert head and s.title
    title=clean(s.title.get_text())
    if rel=="index.html":
        title="TECTONICS INTERNATIONAL | Architecture, Planning & Project Management"
        s.title.string=title
    eligible=rel in indexable
    primary=s.select_one("main .route-copy p, main .cg-hero-title p, main .cu-lead-copy p")
    description=limited(descriptions.get(rel,primary.get_text(" ",strip=True) if primary else s.head.find("meta",attrs={"name":"description"}).get("content",brand)))
    put_meta(s,"description",description)
    put_meta(s,"robots","index, follow, max-image-preview:large" if eligible else "noindex, follow")
    for old in head.find_all("link",rel="canonical"):old.decompose()
    url=canonical(rel)
    if rel!="404.html":head.append(s.new_tag("link",rel="canonical",href=url))
    if eligible:
        image,alt=resolve_image(s,rel)
        for key,val in {"og:type":"website","og:site_name":brand,"og:title":title,"og:description":description,"og:url":url,"og:image":image,"og:image:alt":alt}.items():put_meta(s,key,val,"property")
        for key,val in {"twitter:card":"summary_large_image","twitter:title":title,"twitter:description":description,"twitter:image":image,"twitter:image:alt":alt}.items():put_meta(s,key,val)
    if rel=="index.html":
        for tag in head.find_all("script",type="application/ld+json"):tag.decompose()
        org={"@context":"https://schema.org","@type":"Organization","@id":base+"#organization","name":brand,"url":base,"logo":base+"assets/brand/tectonics-international-display.png","description":descriptions[rel],"telephone":"+254708085733","email":"info@tectonics.co.ke","address":{"@type":"PostalAddress","streetAddress":"Karen Road, Karen","addressLocality":"Nairobi","addressCountry":"KE"}}
        tag=s.new_tag("script",type="application/ld+json");tag.string=json.dumps(org,ensure_ascii=False).replace("<","\\u003c");head.append(tag)
    if rel=="contact/index.html":
        form=s.select_one("#contact-form");assert form and form.select_one("[data-form-status]")
        form.select_one("button[type=submit]").string="Prepare enquiry draft ↗"
        status=form.select_one("[data-form-status]")
        status["aria-live"]="polite"
        status.string="Prepare a draft locally, then open your email application, copy it or save a text copy. Nothing is submitted automatically."
        composer=BeautifulSoup('''<section class="enquiry-draft-v15" data-enquiry-draft hidden aria-labelledby="draft-title"><div class="eyebrow">ENQUIRY / REVIEW BEFORE SENDING</div><h3 id="draft-title">Your enquiry draft</h3><p class="notice">Recipient: info@tectonics.co.ke. Review the message and send it yourself through your email application.</p><label for="enquiry-preview">Message preview</label><textarea id="enquiry-preview" rows="9" readonly></textarea><div class="enquiry-draft-actions"><a class="round-link" data-enquiry-open hidden>Open email application ↗</a><button type="button" class="round-link" data-enquiry-copy>Copy draft</button><button type="button" class="round-link" data-enquiry-download>Save text copy</button></div><p data-draft-status role="status" aria-live="polite"></p></section><noscript><p class="notice">JavaScript is required to prepare a draft. Email <a href="mailto:info@tectonics.co.ke">info@tectonics.co.ke</a> directly or call the practice.</p></noscript>''',"html.parser")
        form.append(composer)
    p.write_text(str(s),encoding="utf-8")
    records.append({"path":rel,"canonical":url if rel!="404.html" else None,"indexable":eligible,"title":title,"description":description})

# Keep the actual source host as canonical until a verified custom domain is approved.
ns="http://www.sitemaps.org/schemas/sitemap/0.9";register_namespace("",ns)
tree=Element("{"+ns+"}urlset")
for r in records:
    if r["indexable"]:SubElement(SubElement(tree,"{"+ns+"}url"),"{"+ns+"}loc").text=r["canonical"]
ElementTree(tree).write(root/"sitemap.xml",encoding="utf-8",xml_declaration=True)
(root/"robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "+base+"sitemap.xml\n# GitHub Pages controls origin-level robots.txt. Page meta robots are authoritative for this project subpath.\n",encoding="utf-8")

# Remove only the original one-shot contact handler; keep all other V1 motion code.
motion=root/"motion.js"
code=motion.read_text(encoding="utf-8")
code,n=re.subn(r"(?m)^const form=document\.querySelector\('#contact-form'\);form\?\.addEventListener\('submit',.*?\);\n","",code,count=1)
assert n==1,"Expected original form handler missing"
motion.write_text(code+"\n"+Path("launch-upgrade/v15.js").read_text(encoding="utf-8"),encoding="utf-8")
with (root/"styles.css").open("a",encoding="utf-8") as f:f.write("\n"+Path("launch-upgrade/v15.css").read_text(encoding="utf-8"))
# Check SEO and preservation explicitly.
assert len(list(root.rglob("*.html")))==122
assert sum(r["indexable"] for r in records)==16
assert len({r["canonical"] for r in records if r["indexable"]})==16
for r in records:
    s=parse(root/r["path"]);assert len(s.select('meta[name="robots"]'))==1
    if r["indexable"]:
        assert s.select_one('meta[name="robots"]')["content"].startswith("index,")
        assert s.select_one('link[rel="canonical"]')["href"]==r["canonical"]
        assert s.select_one('meta[property="og:image"]')
    else:assert s.select_one('meta[name="robots"]')["content"].startswith("noindex")
home=parse(root/"index.html");assert home.select_one(".hero-title .word-mask:nth-child(2)>span")["style"]=="color:#FC6F00"
report={"version":"V1.5","site":base,"html_pages":122,"indexable_corporate_and_service_pages":16,"noindex_historical_and_other_pages":106,"canonical_host":base,"custom_domain":"Not configured; no verified launch domain supplied","contact_delivery":"Local composer only; no server delivery configured","seo_records":records}
Path("v15-launch-verification.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="seo_records"},indent=2))
