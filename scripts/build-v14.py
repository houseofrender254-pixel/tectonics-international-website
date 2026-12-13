"""Apply only the V1.4 homepage colour, company photography and client layout changes.
Run on the already verified V1.3 assembled site. All original project pages remain intact.
"""
import hashlib, json, shutil, sys
from pathlib import Path
from html import escape as E
from urllib.parse import urlsplit, unquote
from bs4 import BeautifulSoup
from PIL import Image, ImageOps

ROOT=Path(sys.argv[1] if len(sys.argv)>1 else "_site").resolve()
MEDIA=Path("assets/company-gallery")
M=json.loads((MEDIA/"source-manifest.json").read_text())
G=M["images"]
assert len(G)==5 and len({i["sha256"] for i in G})==5
assert M["brand"]["sampled_orange_hex"]=="#FC6F00"
assert hashlib.sha256((MEDIA/"official-logo-source.png").read_bytes()).hexdigest()==M["brand"]["sha256"]
def esc(s):return E(str(s),quote=True)
def parse(p):return BeautifulSoup(p.read_text(encoding="utf-8"),"html.parser")
def write(p,s):p.write_text(str(s),encoding="utf-8")
def fragment(text):return BeautifulSoup(text,"html.parser")
def link(name):return "../assets/company-gallery/"+name

# Keep source originals and make only responsive, orientation-preserving derivatives.
out=ROOT/"assets/company-gallery"
out.mkdir(exist_ok=True,parents=True)
for i in G:
    name=i["file"]; raw=(MEDIA/name).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==i["sha256"],name
    (out/name).write_bytes(raw)
    with Image.open(MEDIA/name) as im:
        assert im.size==(i["width"],i["height"]),name
        picture=ImageOps.exif_transpose(im).convert("RGB")
        assert picture.size==im.size, "Unexpected EXIF rotation; preserve source framing"
        picture.thumbnail((800,2000),Image.Resampling.LANCZOS)
        i["thumbnail"]=Path(name).stem+"-800w.webp"
        i["thumbnail_width"],i["thumbnail_height"]=picture.size
        picture.save(out/i["thumbnail"],"WEBP",quality=88,method=6)
shutil.copy2(MEDIA/"source-manifest.json",out/"source-manifest.json")
def image(i,eager=False,alt=None):
    load='loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{link(i["file"])}" srcset="{link(i["thumbnail"])} {i["thumbnail_width"]}w, {link(i["file"])} {i["width"]}w" '
            f'sizes="{"100vw" if eager else "(max-width: 720px) 100vw, 65vw"}" width="{i["width"]}" height="{i["height"]}" alt="{esc(i["alt"] if alt is None else alt)}" decoding="async" {load}>')
def caption(i,n):
    return f'<span class="cg-kicker">{n:02d} / {esc(i["classification"])}</span><strong>{esc(i["title"])}</strong><span class="cg-caption-text">{esc(i["caption"])}</span>'
def item(n,klass=""):
    i=G[n-1]
    return f'<figure class="cg-photo {klass}"><a class="cg-image-trigger cg-reveal" data-company-index="{n-1}" href="{link(i["file"])}" aria-label="View {esc(i["title"])}">{image(i)}<span class="cg-arrow" aria-hidden="true">↗</span></a><figcaption>{caption(i,n)}</figcaption></figure>'

# Homepage: apply precisely the sampled corporate orange to the second word only.
home=ROOT/"index.html";h=parse(home)
title=h.select_one('.hero-title[aria-label="TECTONICS INTERNATIONAL"]')
assert title
word=title.select(".word-mask > span")
assert [x.get_text(strip=True) for x in word]==["TECTONICS","INTERNATIONAL"]
assert "style" not in word[1].attrs
word[1]["style"]="color:"+M["brand"]["sampled_orange_hex"]
write(home,h)

# Preserve the existing architectural gallery as a separately named archive.
gp=ROOT/"gallery/index.html";original=parse(gp)
archive=ROOT/"gallery/architectural-archive/index.html";archive.parent.mkdir(exist_ok=True)
arch_count=len(original.select("main [data-full]"))
assert arch_count>0
for el in original.find_all(True):
    for attr in ("src","href","data-full"):
        value=el.get(attr)
        if isinstance(value,str) and value.startswith("../"):
            el[attr]="../"+value
original.title.string="Architectural archive | TECTONICS INTERNATIONAL"
write(archive,original)
s=parse(gp);s.title.string="Company Gallery — People & Process | TECTONICS INTERNATIONAL"
desc=s.select_one('meta[name="description"]')
if desc: desc["content"]="Behind the drawings. Inside the practice. Authentic company photography, people, dialogue and collaboration."
for a in s.select("#navigation .navlink"):
    if a.get_text(strip=True).startswith("Gallery"):a["aria-current"]="page"
hero=G[3]
gallery=f'''
<div class="company-gallery-v14" data-company-gallery>
<div class="opening-stack cg-opening">
<section class="chapter panel cg-hero" id="company-gallery-opening" aria-label="Company gallery introduction">
<div class="hero-media motion-media">{image(hero,True,"Team dialogue during a site visit")}</div><div class="hero-shade cg-shade"></div>
<div class="cg-hero-inner">
<div class="eyebrow light"><span>THE COMPANY GALLERY</span><span>PEOPLE / DIALOGUE / COLLABORATION</span></div>
<div class="cg-hero-title"><h1><span class="kinetic-line">Behind the drawings.</span><span class="kinetic-line">Inside the practice.</span></h1><p>Architecture is a shared endeavour.<br>Our people and process, on site and around the table.</p></div>
<div class="cg-hero-bottom"><a href="#company-gallery-feature" class="round-link">Explore the gallery <span aria-hidden="true">↓</span></a><a class="cg-hero-credit" data-company-index="3" href="{link(hero["file"])}" aria-label="View {esc(hero["title"])}"><span>04 / 05 — {esc(hero["title"])} ↗</span><small>{esc(hero["caption"])}</small></a></div>
</div></section>
<section class="chapter panel cg-feature" id="company-gallery-feature">
<div class="cg-feature-inner"><div class="eyebrow"><span>01 / INSIDE THE PRACTICE</span><span>PHOTOGRAPHIC JOURNAL</span></div>
<div class="cg-feature-layout"><div class="cg-feature-copy"><h2 class="reveal">{esc(G[0]["title"])}</h2><p>{esc(G[0]["caption"])}</p><a class="round-link" data-company-index="0" href="{link(G[0]["file"])}">View photograph <span aria-hidden="true">↗</span></a></div>
<figure class="cg-feature-frame"><a class="cg-feature-photo masked-image motion-media" data-company-index="0" href="{link(G[0]["file"])}" aria-label="View {esc(G[0]["title"])}">{image(G[0])}<span class="cg-arrow" aria-hidden="true">↗</span></a></figure></div>
</div></section>
</div>
<section class="cg-journal" aria-label="Inside the practice photographic journal">
<div class="cg-section-head"><div class="eyebrow">02 — 05 / INSIDE THE PRACTICE</div><h2 class="reveal">People.<br>Process.<br><span>Perspective.</span></h2><p>Five unique photographs from the company gallery. All original captions and source imagery have been preserved.</p></div>
<div class="cg-portrait-pair">{item(2,"cg-portrait-one")}{item(3,"cg-portrait-two")}</div>
<div class="cg-reference-strip"><span class="cg-kicker">04 / INSIDE THE PRACTICE</span><div><strong>{esc(hero["title"])}</strong><p>{esc(hero["caption"])}</p></div><a class="round-link" data-company-index="3" href="{link(hero["file"])}">View the opening photograph ↗</a></div>
<div class="cg-wide">{item(5,"cg-wide-photo")}</div>
</section>
<section class="cg-end"><div class="eyebrow">CONTINUE EXPLORING</div><h2>Looking for<br>our projects?</h2><p>Explore architectural visualizations and the selected experience index in our project portfolio.</p><div class="cg-end-links"><a class="round-link" href="../projects/index.html">Visit the project portfolio ↗</a><a class="round-link" href="architectural-archive/index.html">Explore the architectural archive ↗</a></div></section>
</div>'''
s.main.clear()
s.main.append(fragment(gallery))
old_dialog=s.select_one("dialog.lightbox")
if old_dialog:old_dialog.decompose()
viewer='''<dialog class="company-viewer" aria-label="Company photograph viewer"><div class="cv-top"><span>TECTONICS INTERNATIONAL / COMPANY GALLERY</span><button type="button" class="cv-close" aria-label="Close photograph">×</button></div><div class="cv-stage" data-company-swipe><button type="button" class="cv-prev" aria-label="Previous photograph">←</button><img alt=""><button type="button" class="cv-next" aria-label="Next photograph">→</button></div><div class="cv-caption" aria-live="polite"><span class="cv-count"></span><div><strong class="cv-title"></strong><p class="cv-description"></p></div></div></dialog>'''
s.body.append(fragment(viewer))
viewer_records=[{"src":link(i["file"]),"alt":i["alt"],"title":i["title"],"caption":i["caption"]} for i in G]
data=s.new_tag("script",type="application/json",id="company-photo-data")
data.string=json.dumps(viewer_records,ensure_ascii=False).replace("<","\\u003c")
s.body.append(data)
write(gp,s)

# One cohesive editorial composition. All four approved programme marks appear at once.
cp=ROOT/"clients/index.html";c=parse(cp)
old=c.select_one(".client-archive")
assert old
arch=old.extract()
arch["class"]=["cu-history"]
arch.select_one(".section-label").string="COMPANY PROFILE / HISTORICAL REFERENCES"
marks=[("Boma Yangu","client-boma.png",1640,959),("Housing & Urban Development","client-ministry.png",2170,725),("Affordable Housing Board","client-ahb.png",1448,1086),("Government of Kenya","client-government.png",1322,1190)]
logos="".join(f'<figure class="cu-mark cg-reveal"><div class="cu-mark-top"><span>{n:02d} / PROGRAMME IDENTITY</span></div><div class="cu-mark-img"><img src="../assets/brand/reference-clients/{file}" alt="{esc(name)}" width="{w}" height="{h}" loading="lazy" decoding="async"></div><figcaption>{esc(name)}</figcaption></figure>' for n,(name,file,w,h) in enumerate(marks,1))
unified=f'''<section class="client-unified-v14" aria-labelledby="cu-title"><header class="cu-lead"><div class="cu-lead-copy"><div class="eyebrow"><span>CLIENTS &amp; PUBLIC-SECTOR PROGRAMMES</span><span>SHARED PURPOSE</span></div><h1 id="cu-title" class="reveal">Shared ambition.<br><span>Collective impact.</span></h1><p>Working within the programmes and institutions shaping Kenya’s built environment.</p><a class="round-link" href="#cu-identities">Discover the client identities ↓</a></div><figure class="cu-image"><div class="cu-image-wrap masked-image motion-media"><img src="../assets/profile/p075-01-1280w.webp" alt="Apartments — Kigali, Rwanda, company profile" loading="eager" decoding="async"></div><figcaption>Portfolio image: Apartments — Kigali, Rwanda. Company profile, p. 75. Illustrative of the practice; not attributed to the organisations below.</figcaption></figure></header><div class="cu-identity-section" id="cu-identities"><div class="cu-identity-head"><span class="eyebrow">01 / PUBLIC-SECTOR PROGRAMMES</span><h2 class="reveal">Shared purpose.<br>Lasting perspective.</h2><p>Programme identities are presented for reference; their inclusion does not establish current appointments or endorsements.</p></div><div class="cu-ledger" aria-label="Approved client programme logos">{logos}</div></div></section>'''
c.main.clear()
c.main.append(fragment(unified))
c.select_one(".client-unified-v14").append(arch)
write(cp,c)

for target,overlay in [("styles.css","v14.css"),("motion.js","v14.js")]:
    with (ROOT/target).open("a",encoding="utf-8") as f:f.write("\n"+Path("gallery-upgrade",overlay).read_text(encoding="utf-8"))

# Fail closed: verify all existing and added local refs and original hashes.
missing=[];count=0
for page in ROOT.rglob("*.html"):
    soup=parse(page)
    for el in soup.find_all(True):
        values=[]
        for key in ("src","href","data-full"):
            if el.get(key):values.append(el[key])
        if el.get("srcset"):values.extend(x.strip().split()[0] for x in el["srcset"].split(",") if x.strip())
        for v in values:
            u=urlsplit(v)
            if u.scheme or u.netloc or not u.path:continue
            path=unquote(u.path);prefix="/tectonics-international-website/"
            dest=(ROOT/path[len(prefix):]).resolve() if path.startswith(prefix) else (page.parent/path).resolve()
            count+=1
            if not dest.is_relative_to(ROOT) or not dest.exists():missing.append([str(page.relative_to(ROOT)),v])
assert not missing,missing[:20]
assert len(list(ROOT.rglob("*.html")))==122
assert len(parse(archive).select("main [data-full]"))==arch_count
for i in G:assert hashlib.sha256((out/i["file"]).read_bytes()).hexdigest()==i["sha256"]
assert parse(home).select_one(".hero-title .word-mask:nth-child(2) > span")["style"]=="color:#FC6F00"
assert len(parse(cp).select(".cu-ledger img"))==4
assert len(parse(cp).select(".cu-history .client-logo img"))==2
report={"version":"V1.4","html_pages":122,"local_references_checked":count,"missing_local_references":len(missing),"source_gallery_unique_photos":5,"exact_original_photo_hashes_verified":5,"responsive_derivatives":5,"archived_architectural_images":arch_count,"verified_client_programme_logos":4,"retained_historical_logo_assets":2,"brand":M["brand"],"gallery_images":G}
Path("v14-verification.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in report.items() if k not in ("gallery_images","brand")},indent=2))
