"""V2.3 architectural editorial consolidation.
Reproducible overlay on the verified V2.2.1 website. Keep all legacy URLs and authentic media.
"""
from pathlib import Path
from bs4 import BeautifulSoup
from collections import Counter
from urllib.parse import urlsplit,unquote,urljoin
from html import escape as E
from PIL import Image
import copy,hashlib,json,os,re,shutil,subprocess,runpy,io,xml.etree.ElementTree as ET

ROOT=Path("_site").resolve()
BASE="https://houseofrender254-pixel.github.io/tectonics-international-website/"
PREFIX="/tectonics-international-website/"
def read(p):return BeautifulSoup(p.read_text(encoding="utf-8"),"html.parser")
def save(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(str(s),encoding="utf-8")
def frag(v):return BeautifulSoup(v,"html.parser")
def esc(v):return E(str(v),quote=True)
def clean(v):return " ".join(v.split())
def rel(p,target):return os.path.relpath(ROOT/target,p.parent).replace(os.sep,"/")
def txt(e):return clean(e.get_text(" ",strip=True)) if e else ""
def settext(e,value):e.clear();e.append(value)
def resolve(p,href):return (p.parent/urlsplit(href).path).resolve()
def meta(s,key,value,attr="name"):
    t=s.head.find("meta",attrs={attr:key})
    if t is None:t=s.new_tag("meta",attrs={attr:key});s.head.append(t)
    t["content"]=value
def seo(s,p,title,desc,image=None,index=None):
    s.title.string=title+" | TECTONICS INTERNATIONAL"
    meta(s,"description",desc)
    meta(s,"og:title",title+" | TECTONICS INTERNATIONAL","property")
    meta(s,"og:description",desc,"property")
    meta(s,"twitter:title",title+" | TECTONICS INTERNATIONAL")
    meta(s,"twitter:description",desc)
    url=BASE+p.relative_to(ROOT).as_posix().replace("index.html","")
    if s.head.find("link",rel="canonical"):s.head.find("link",rel="canonical")["href"]=url
    else:s.head.append(s.new_tag("link",rel="canonical",href=url))
    meta(s,"og:url",url,"property")
    if image:
        meta(s,"og:image",BASE+image,"property");meta(s,"twitter:image",BASE+image)
    if index is not None:meta(s,"robots","index, follow, max-image-preview:large" if index else "noindex, follow")
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source_asset(path,alt,p,loading="lazy"):
    q=ROOT/path
    with Image.open(q) as im:w,h=im.size
    return f'<img src="{esc(rel(p,path))}" alt="{esc(alt)}" width="{w}" height="{h}" loading="{loading}" decoding="async">'
def sanitize_copy(t):
    t=re.sub(r",?\s+as (?:identified|documented|listed|recorded) in (?:the|our) company profile\b","",t,flags=re.I)
    t=re.sub(r"\s*[—·,]\s*(?:company )?profile,?\s*p\.\s*\d+(?:[–-]\d+)?\.?$","",t,flags=re.I)
    t=t.replace("Architectural illustration or photograph reproduced with the company profile’s original caption.","")
    t=t.replace("Also listed as an open international competition in the company profile.","Open international competition.")
    t=t.replace("Explore record","View project").replace("Pictorial archive","Project imagery")
    return clean(t)

baseline=read(ROOT/"index.html")
original_home_size=(ROOT/"index.html").stat().st_size
original_home_elements=len(baseline.find_all(True))
assert baseline.select_one("#chapter-01 .hero-title") and baseline.select_one(".tower-v22") and baseline.select_one("#regional-presence")
original_pages={p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.html")}
assert len(original_pages)==122
old_geo=json.loads((ROOT/"regional-portfolio.json").read_text())
assert old_geo["portfolio_total_records"]==103
# Licensed, pinned variable font. No third-party font requests at runtime.
subprocess.run(["npm","install","--prefix",".v23-fonts","--no-package-lock","--ignore-scripts","--no-audit","--no-fund","@fontsource-variable/inter@5.2.6"],check=True)
pkg=Path(".v23-fonts/node_modules/@fontsource-variable/inter")
package=json.loads((pkg/"package.json").read_text())
assert package["version"]=="5.2.6" and package["license"]=="OFL-1.1"
fonts=ROOT/"assets/fonts";fonts.mkdir(exist_ok=True)
for name in ("inter-latin-wght-normal.woff2","inter-latin-ext-wght-normal.woff2"):
    shutil.copy2(pkg/"files"/name,fonts/name)
license_file=next(p for p in pkg.iterdir() if p.name.upper().startswith("LICENSE"))
shutil.copy2(license_file,fonts/"Inter-OFL.txt")
(fonts/"source.json").write_text(json.dumps({"family":"Inter Variable","package":"@fontsource-variable/inter","version":package["version"],"license":package["license"],"sha256":{p.name:digest(p) for p in fonts.glob("*.woff2")}},indent=2))

# Preserve the exact already acquired project galleries. Marigat imagery is accepted only
# when a matching named project page from the approved reference contains the actual gallery.
service=json.loads((ROOT/"assets/service-projects/source.json").read_text())
def gallery(group):
    return [{**i,"asset":"assets/service-projects/"+i["file"]} for i in service[group]["images"]]
university=gallery("university");emurua=gallery("emurua")
marigat=[];marigat_source=None;marigat_note="No independently matched Marigat gallery asset available."
try:
    fetch=runpy.run_path("scripts/fetch-client-logos.py")["fetch"]
    ref="https://tectonics-international.netlify.app/"
    candidates=[]
    for page in (ref,ref+"projects/"):
        try:raw,url=fetch(page,8*1024*1024)
        except Exception:continue
        d=BeautifulSoup(raw,"html.parser")
        for a in d.select("a[href]"):
            href=urljoin(url,a["href"])
            if "/project/" not in urlsplit(href).path:continue
            hint=(href+" "+txt(a)+" "+txt(a.parent)).lower()
            if "marigat" in hint and href not in candidates:candidates.append(href)
    for candidate in candidates:
        raw,url=fetch(candidate,8*1024*1024);d=BeautifulSoup(raw,"html.parser")
        if not d.h1 or "marigat" not in txt(d.h1).lower():continue
        items=d.select(".project-collection .gallery-grid button.gallery-item")
        if not items:continue
        target=ROOT/"assets/flagship";target.mkdir(exist_ok=True)
        for i,item in enumerate(items,1):
            im=item.select_one("img")
            if not im:continue
            raw,actual=fetch(urljoin(url,im["src"]),40*1024*1024)
            with Image.open(io.BytesIO(raw)) as pic:
                w,h=pic.size;kind=pic.format;pic.verify()
            if w<600 or h<400:continue
            ext={"WEBP":"webp","JPEG":"jpg","PNG":"png"}[kind]
            name=f"marigat-{i:02d}.{ext}";(target/name).write_bytes(raw)
            marigat.append({"file":name,"asset":"assets/flagship/"+name,"position":i,"label":txt(item.select_one("strong")) or "Architectural visualisation","alt":im.get("alt") or "Marigat Affordable Housing architectural visualisation","width":w,"height":h,"source_url":actual,"sha256":hashlib.sha256(raw).hexdigest()})
        if marigat:marigat_source=url;marigat_note="Exact named original gallery acquired.";break
except Exception as e:
    marigat_note="Original gallery acquisition could not be completed: "+type(e).__name__
# Public institutional corroboration is only for the named geography; no appointment,
# construction status, unit count or exact site coordinates are inferred.
new=[
 {"id":"johana-ngeno-university","title":"Johana Ngeno University","category":"Educational universities","location":"Emurua Dikirr, Narok County, Kenya","description":"A university campus design proposal exploring the relationship between academic buildings, arrival, open space and campus identity.","image":university[2]["asset"],"images":university,"source":service["university"]["source_page"],"location_source":"https://www.kenyanews.go.ke/government-earmarks-sh750-for-proposed-johanna-ngeno-university-campus/","status":"Campus design visualisations","design":"The visualisations show a coordinated campus composition, a curved facade, defined entrance elevations and a masterplan. The sequence explores architectural rhythm and the relationship between buildings and their landscape."},
 {"id":"emurua-dikir-affordable-housing","title":"Emurua Dikirr Affordable Housing","category":"Housing","location":"Emurua Dikirr, Narok County, Kenya","description":"A residential design proposal exploring apartment buildings, landscaped open spaces, circulation and the relationship between housing and its setting.","image":emurua[3]["asset"],"images":emurua,"source":service["emurua"]["source_page"],"location_source":"https://tenders.go.ke/tenders/310889","status":"Residential design visualisations","design":"The project visualisations examine residential frontage, landscape, pedestrian and vehicle circulation, and the overall arrangement of the development."},
 {"id":"marigat-affordable-housing","title":"Marigat Affordable Housing","category":"Housing","location":"Marigat, Baringo County, Kenya","description":"A residential development in Marigat, Baringo County, within Kenya’s affordable housing programme.","image":marigat[0]["asset"] if marigat else None,"images":marigat,"source":marigat_source or "User-approved project name from the original portfolio direction","location_source":"https://www.bomayangu.go.ke/project/160","status":"Architectural portfolio reference","design":"The project forms part of the practice’s housing portfolio. Further architectural particulars are available from our office."}
]
for n in new:n.update(country="KEN",url="project/"+n["id"]+"/index.html",group=n["id"],precision="country",locality_references=[])
(ROOT/"assets/flagship").mkdir(exist_ok=True)
(ROOT/"assets/flagship/source.json").write_text(json.dumps({"projects":new,"marigat_media_note":marigat_note},ensure_ascii=False,indent=2))
# One editorial record per existing route; original archival wording is preserved in source register.
project_index=ROOT/"projects/index.html";directory=read(project_index)
cards=directory.select("main .directory .work-card")
assert len(cards)==103
old_titles=Counter(txt(c.h3) for c in cards)
records=[];legacy=0
for c in cards:
    p=resolve(project_index,c["href"]);assert p.is_relative_to(ROOT) and p.is_file()
    doc=read(p);title=txt(doc.main.h1)
    paragraphs=doc.main.select(".route-copy>p")
    desc=sanitize_copy(txt(paragraphs[0])) if paragraphs else ""
    category=c["data-category"]
    if old_titles[title]>1:
        # Use only the existing description to distinguish commissions.
        suffix=re.sub(r"^"+re.escape(title)+r"\s*[—–:,;-]*\s*","",desc,flags=re.I)
        suffix=suffix.split(";")[0].strip(" .")
        if suffix and suffix.casefold()!=title.casefold():
            short=suffix[:92].rsplit(" ",1)[0] if len(suffix)>92 else suffix
            title=title+" — "+short
            settext(doc.main.h1,title);settext(c.h3,title)
    if not desc or desc.casefold()==title.casefold():
        desc=""
    # Remove duplicate copy, not distinct project details. Keep precise captions and historic evidence.
    intro=doc.main.select_one(".route-copy>p:not(.atlas-source-reference)")
    if intro:
        if desc:settext(intro,desc)
        else:intro.decompose()
    for e in list(doc.main.select("p.notice")):
        if txt(e)=="Selected works, design proposals and competition entries from our architectural practice.":e.decompose()
    for e in list(doc.main.select(".editorial p")):
        t=sanitize_copy(txt(e))
        if not t or (desc and t==desc and e.find_parent("section") is not None):e.decompose()
        elif t!=txt(e) and not e.find("a"):settext(e,t)
    for e in doc.main.select("img[alt],button[data-caption]"):
        key="alt" if e.name=="img" else "data-caption"
        e[key]=sanitize_copy(e[key])
    for e in doc.main.select(".route-caption,.gallery-image>span"):
        t=sanitize_copy(txt(e)).rstrip(" ↗")
        if t:settext(e,t)
    im=c.select_one("img")
    image=resolve(project_index,im["src"]).relative_to(ROOT).as_posix() if im else None
    loc=next((txt(e).removeprefix("Location:").strip() for e in doc.main.select("p") if txt(e).startswith("Location:")),"")
    record={"id":p.parent.name,"title":title,"description":desc or title,"category":category,"country":c.get("data-country-verified"),"group":c.get("data-engagement-id",p.parent.name),"image":image,"url":p.relative_to(ROOT).as_posix(),"location":loc}
    records.append(record)
    c["data-search"]=" ".join([title,desc,category,loc])
    if c.select_one(".work-info span"):settext(c.select_one(".work-info span"),"View project ↗")
    c["class"].append("v23-project-card")
    if not im:c["class"].append("v23-text-record")
    seo(doc,p,title,((desc or title+" — "+category+" in our architectural portfolio.").strip())[:185],image)
    doc.body["class"]=["v23-project-page","v23-archive-record"]
    save(p,doc);legacy+=1
# Create the three approved new flagship routes, derived from the same verified shell.
shell=read(ROOT/"project/kigali-apartments/index.html")
def card(record,p,search=False):
    name=record["title"];category=record["category"];image=record.get("image")
    media=f'<div class="card-media">{source_asset(image,name,p)}</div>' if image else ''
    attrs=""
    if search:attrs=f' data-search="{esc(name+" "+record["description"]+" "+record.get("location","")+" "+category)}" data-category="{esc(category)}" data-country-verified="{esc(record.get("country") or "")}" data-engagement-id="{esc(record["group"])}" data-publication-status="published"'
    return f'<a class="work-card v23-project-card{" v23-text-record" if not image else ""}" href="{esc(rel(p,record["url"]))}"{attrs}>{media}<div class="work-info"><small>{esc(category)}</small><h3>{esc(name)}</h3><span>View project ↗</span></div></a>'
for n in new:
    p=ROOT/n["url"];assert not p.exists()
    doc=copy.deepcopy(shell)
    doc.body["class"]=["v23-project-page","v23-case-study"]
    hero=source_asset(n["image"],n["title"]+" — architectural visualisation",p,"eager") if n["image"] else ""
    gallery_markup="".join(f'<button class="gallery-image" type="button" data-full="{esc(rel(p,i["asset"]))}" data-caption="{esc(i["label"])}">{source_asset(i["asset"],i["alt"],p)}<span>{esc(i["label"])} <b>↗</b></span></button>' for i in n["images"])
    doc.main.clear()
    doc.main.append(frag(f'''<section class="route-hero {"with-image" if hero else ""} v23-case-hero"><div class="route-copy"><span class="eyebrow">SELECTED WORKS / {esc(n["category"].upper())}</span><h1>{esc(n["title"])}</h1><p>{esc(n["description"])}</p></div>{f'<div class="route-image">{hero}</div>' if hero else ""}</section><section class="editorial v23-project-facts"><div class="section-label eyebrow">PROJECT PARTICULARS</div><div><dl><div><dt>Location</dt><dd>{esc(n["location"])}</dd></div><div><dt>Typology</dt><dd>{esc(n["category"])}</dd></div><div><dt>Presentation</dt><dd>{esc(n["status"])}</dd></div></dl><h2>Design and context.</h2><p>{esc(n["design"])}</p></div></section>{f'<section class="editorial v23-case-gallery"><div class="eyebrow">VISUAL STORY</div><div><h2>Architecture in detail.</h2><div class="gallery-grid">{gallery_markup}</div></div></section>' if gallery_markup else ""}<section class="editorial v23-related"><div class="eyebrow">RELATED WORKS</div><div><h2>Continue exploring.</h2><div class="work-grid"></div><a class="arrow" href="../../projects/index.html">Explore all works ↗</a></div></section>'''))
    seo(doc,p,n["title"],n["description"],n["image"],bool(n["images"]))
    save(p,doc)
    directory.select_one("main .directory .work-grid").insert(0,frag(card(n,project_index,True)))
    records.append(n)
assert len(records)==106
by_id={r["id"]:r for r in records}
# Meaningful related projects rather than a default global pair. Never manufacture a relationship.
related_report={}
for r in records:
    p=ROOT/r["url"];doc=read(p)
    section=next((e for e in doc.main.select("section.editorial") if "RELATED WORKS" in txt(e.select_one(".eyebrow")).upper()),None)
    if section:
        grid=section.select_one(".work-grid")
        if grid:
            scored=[]
            for q in records:
                if q["id"]==r["id"] or q["group"]==r["group"]:continue
                same_cat=q["category"]==r["category"]
                same_country=bool(r.get("country") and q.get("country")==r.get("country"))
                if not (same_cat or same_country):continue
                score=(5 if same_cat else 0)+(2 if same_country else 0)+(1 if q.get("image") else 0)
                scored.append((-score,q["title"],q))
            chosen=[q for _,__,q in sorted(scored,key=lambda x:(x[0],x[1]))[:3]]
            grid.clear()
            for q in chosen:grid.append(frag(card(q,p)))
            related_report[r["id"]]=[q["id"] for q in chosen]
            if not chosen:grid.decompose()
    save(p,doc)
# A distinct visual editorial collection and a searchable, progressively disclosed archive.
featured=[new[0],new[1],new[2],by_id["shelter-afrique"]]
directory.main.select_one(".directory").insert_before(frag(f'<section class="v23-featured-works"><div class="v23-heading"><div class="eyebrow">CURATED PORTFOLIO</div><h2>Selected works.</h2><p>Architecture across education, housing and the civic realm.</p></div><div class="v23-featured-grid">{"".join(card(n,project_index) for n in featured)}</div></section>'))
settext(directory.select_one(".directory>.eyebrow"),"EXPERIENCE ARCHIVE")
settext(directory.select_one(".directory h2"),"Explore all projects.")
settext(directory.select_one(".directory p"),"Browse our architectural portfolio and historical experience by project or sector.")
directory.select_one(".filters label").contents[0].replace_with("Search projects")
directory.select_one(".directory .work-grid").insert_after(frag('<div class="v23-pagination" hidden data-v23-pagination><button class="round-link" type="button" data-v23-more>Show more projects ↓</button></div>'))
save(project_index,directory)
# Extend the existing authoritative geographic record structure, retaining every original group,
# and keeping the new entries at country level (named county in particulars, no approximate pin).
geo=old_geo;ken=next(c for c in geo["countries"] if c["code"]=="KEN")
for c in geo["countries"]:
    for g in c["groups"]:
        for r in g["records"]:
            if r["id"] in by_id:
                d=by_id[r["id"]];r.update(title=d["title"],description=d["description"])
        g["display"]=next(r for r in g["records"] if r["id"]==g["display"]["id"])
for r in geo["unlocated_records"]:
    if r["id"] in by_id:r.update(title=by_id[r["id"]]["title"],description=by_id[r["id"]]["description"])
for n in new:
    record={k:n[k] for k in ("id","group","country","title","description","category","url","image","precision","source","status","locality_references")}
    record.update(location_evidence=n["location"]+" | "+n["location_source"])
    ken["groups"].insert(0,{"id":n["id"],"display":record,"records":[record]})
ken["count"]=len(ken["groups"])
geo["eligible_records"]=sum(len(g["records"]) for c in geo["countries"] for g in c["groups"])
geo["mapped_reference_groups"]=sum(c["count"] for c in geo["countries"])
geo["portfolio_total_records"]=len(records)
geo["country_only_records"]=geo["eligible_records"]-geo["locality_linked_records"]
assert geo["eligible_records"]+len(geo["unlocated_records"])==len(records)
(ROOT/"regional-portfolio.json").write_text(json.dumps(geo,ensure_ascii=False,indent=2))
# A consolidated data index supplies names, URLs, typology and location for future updates.
(ROOT/"portfolio.json").write_text(json.dumps({"records":records,"total":len(records),"source":"Existing approved portfolio plus verified flagship references"},ensure_ascii=False,indent=2))

# Move the detailed atlas and immersive model off the initial homepage into dedicated routes.
home=read(ROOT/"index.html");area=home.select_one("#regional-presence")
stats=area.select(".atlas-stats strong");assert len(stats)==4
stats[1].clear();stats[1].append(str(geo["eligible_records"]));stats[1].append(frag(f'<span> / {len(records)}</span>'))
panel=area.select_one('[data-country-panel="KEN"]')
settext(panel.select_one("header>span"),f'{ken["count"]} portfolio references')
for n in new:
    media=source_asset(n["image"],n["title"],ROOT/"index.html") if n["image"] else ""
    panel.select_one(".rp-record-grid").insert(0,frag(f'<article class="rp-record v21-record" data-atlas-group="{n["id"]}" data-atlas-localities="" data-atlas-record-count="1" data-atlas-search="{esc("Kenya "+n["title"]+" "+n["description"]+" "+n["location"]+" "+n["category"])}">{media}<div><small>{esc(n["category"])} / {esc(n["location"])}</small><h4><a href="{n["url"]}">{esc(n["title"])} ↗</a></h4><p>{esc(n["description"])}</p></div></article>'))
for item in area.select("[data-atlas-group]"):
    g=next((g for c in geo["countries"] for g in c["groups"] if g["id"]==item["data-atlas-group"]),None)
    if not g:continue
    r=g["display"];a=item.select_one("h4 a")
    if a:settext(a,r["title"]+" ↗")
    country_info=next(c for c in geo["countries"] if c["code"]==r["country"])
    item["data-atlas-search"]=" ".join([country_info["name"],country_info["region"],r["category"]]+[q["title"]+" "+q["description"]+" "+str(q.get("location_evidence",""))+" "+", ".join(x["name"] for x in q.get("locality_references",[])) for q in g["records"]])
for item in area.select(".atlas-unpinned-record"):
    a=item.select_one("h4 a");r=next((r for r in geo["unlocated_records"] if a and r["url"]==a["href"]),None)
    if r:settext(a,r["title"]+" ↗");item["data-atlas-search"]=r["title"]+" "+r["description"]+" "+r["category"]
for b in area.select('.rp-country-controls [data-country-select="KEN"]'):
    settext(b.select_one("span"),str(ken["count"]))
for a in area.select('.rp-marker[data-country-select="KEN"]'):
    settext(a.title,f'Kenya — {ken["count"]} portfolio references')
    a["aria-label"]=f'Explore Kenya — {ken["count"]} portfolio references'
    label=a.select_one(".v21-cluster-text");settext(label,re.sub(r"\d+$",str(ken["count"]),txt(label)))
am=json.loads(area.select_one("#atlas-meta").string)
for c in am["countries"]:
    if c["code"]=="KEN":c.update(count=ken["count"],record_count=sum(len(g["records"]) for g in ken["groups"]),image=new[0]["image"])
area.select_one("#atlas-meta").string=json.dumps(am,ensure_ascii=False)
settext(area.select_one(".rp-intro-grid h2"),"Architecture across borders.")
area.select_one(".rp-cta").clear()
area.select_one(".rp-cta").append(frag('<a class="round-link" href="#regional-directory">Find projects ↓</a><a class="round-link" href="projects/index.html">All works ↗</a>'))
settext(area.select_one(".rp-directory-head p"),"Explore our architectural experience by country, city and sector.")
area["class"].append("v23-full-atlas")
# Relative URL rebasing is performed only on new nested routes; hashes stay local.
def nest(doc):
    for e in doc.find_all(True):
        for k in ("href","src","data-full","poster"):
            v=e.get(k)
            if not v:continue
            u=urlsplit(v)
            if not u.scheme and not u.netloc and u.path and not u.path.startswith("/"):e[k]="../"+v
        if e.get("srcset"):
            e["srcset"]=", ".join("../"+x.strip() if not urlsplit(x.strip().split()[0]).scheme else x.strip() for x in e["srcset"].split(","))
    for e in doc.select("[data-chapter]"):e.attrs.pop("data-chapter",None)
    nav=doc.select_one(".chapter-nav")
    if nav:nav.decompose()
    doc.body["class"]=["v23-specialist-page"]
def specialist(section,p,title,desc,image):
    doc=copy.deepcopy(home);doc.main.clear();doc.main.append(copy.deepcopy(section))
    nest(doc)
    seo(doc,p,title,desc,image,True)
    return doc
atlas_path=ROOT/"atlas/index.html";atlas=specialist(area,atlas_path,"Regional atlas","Explore Tectonics International’s architectural portfolio by country, city and sector.",new[0]["image"])
ad=atlas.select_one("#atlas-meta");data=json.loads(ad.string)
for c in data["countries"]:
    if c["image"]:c["image"]="../"+c["image"]
ad.string=json.dumps(data,ensure_ascii=False)
save(atlas_path,atlas)
# Static, solid map preview: no duplicate interactive controller or giant archive on homepage.
svg=copy.deepcopy(area.select_one(".rp-map-africa"))
for a in list(svg.select("a")):a.decompose()
for g in list(svg.select(".atlas-locality-layer")):g.decompose()
svg.attrs.pop("data-original-viewbox",None);svg["aria-hidden"]="true";svg["class"]=["v23-region-map"]
preview=frag(f'<section id="regional-presence" data-chapter="8" class="chapter v23-region-preview"><span id="chapter-08"></span><div class="eyebrow"><span>08 / REGIONAL PRESENCE</span><span>AFRICA</span></div><div class="v23-region-grid"><div><h2>Architecture<br>across borders.</h2><p>Our experience spans institutions, housing, civic buildings and commercial developments across Africa.</p><div class="v23-region-numbers"><div><strong>06</strong><span>Countries</span></div><div><strong>{geo["eligible_records"]}</strong><span>Portfolio references</span></div></div><p class="v23-country-names">{" · ".join(c["name"] for c in geo["countries"])}</p><a class="round-link" href="atlas/index.html">Explore the interactive atlas ↗</a></div><a class="v23-map-preview-link" aria-label="Open the interactive regional atlas" href="atlas/index.html"></a></div></section>').section
preview.select_one(".v23-map-preview-link").append(svg)
area.replace_with(preview)
# Dedicated design intelligence route retains actual interactive tower and all controls.
innovation=home.select_one("#chapter-06")
study_path=ROOT/"design-intelligence/index.html"
study= specialist(innovation,study_path,"Design intelligence","Explore architectural form, materials, technical coordination and cinematic design studies.",new[0]["image"])
image_data=study.select_one("#v21-innovation-images")
if image_data:
    data=json.loads(image_data.string)
    for v in data.values():v["src"]="../"+v["src"]
    image_data.string=json.dumps(data,ensure_ascii=False)
# The prior render was sometimes visually blank despite loaded bytes: make the poster a
# normal-flow image, with live canvas over the same stable viewport, and no obscuring mask.
study.select_one(".v20-study")["class"].append("v23-study")
poster=study.select_one("[data-study-poster]")
poster["loading"]="eager";poster["decoding"]="sync";poster["fetchpriority"]="high"
# The stage image is the primary study visual, not a deferred decorative image.
assert poster["src"]=="../assets/design-study/stage-05.webp"
assert (ROOT/"assets/design-study/stage-05.webp").is_file()
save(study_path,study)
innovation.clear()
innovation.append(frag(f'''<div class="eyebrow"><span>06 / INNOVATION &amp; TECHNOLOGY</span><span>MATERIAL &amp; METHOD</span></div><div class="v23-intelligence-grid"><div><h2 class="display">Ideas take<br>material form.</h2><p>Design intelligence connects architectural thinking, material expression and technical coordination. Digital tools help us explore these relationships with clarity, from concept to visualisation.</p><a class="round-link" href="design-intelligence/index.html">Explore design intelligence ↗</a></div><a class="v23-intelligence-image" href="design-intelligence/index.html">{source_asset("assets/design-study/stage-05.webp","Interactive planted tower — original architectural concept",ROOT/"index.html")}<span>INTERACTIVE ARCHITECTURAL STUDY ↗</span></a></div>'''))
# Curated feature switcher preserves the existing functioning keyboard/touch logic.
sw=home.select_one("[data-switcher]")
f=[n for n in featured if n.get("image")]
slides=[{"title":n["title"],"category":n["category"],"location":n.get("location") or "Nairobi, Kenya","desc":n["description"],"src":n["image"],"alt":n["title"]+" — architectural visualisation","url":n["url"]} for n in f]
first=slides[0]
for im in sw.select(".switch-visual img"):im["src"]=first["src"];im["alt"]=first["alt"];im["loading"]="lazy"
for key in ("title","category","location","desc"):settext(sw.select_one("[data-"+key+"]"),first[key])
sw.select_one("[data-project-link]")["href"]=first["url"]
settext(sw.select_one(".switch-num"),f'01 / {len(slides):02d}')
tabs=sw.select_one(".switch-tabs");tabs.clear()
for i,v in enumerate(slides):
    tabs.append(frag(f'<button aria-pressed="{"true" if i==0 else "false"}" data-slide="{i}">{source_asset(v["src"],v["alt"],ROOT/"index.html")}<span>{i+1:02d} / {esc(v["title"])}</span></button>'))
sw.select_one("[data-switch-data]").string=json.dumps(slides,ensure_ascii=False)
settext(home.select_one("#chapter-04 .image-credit"),"Johana Ngeno University — campus architecture.")
practice=home.select_one("#chapter-02")
first,second=practice.select("h2 .kinetic-line")
settext(first,"From skyline")
settext(second,"to street level.")
settext(practice.select_one(".panel-copy p"),"A tower can change a skyline. The shade it casts can change how people use a street. Across East and Central Africa, Tectonics International brings architects, planners, interior designers and project managers together to shape both scales, from the first site visit to handover.")
settext(practice.select_one(".panel-end span:last-child"),"Architectural visualisation — street view")
tower="practice-towers.webp"
shutil.copyfile(Path("consolidation-v23")/tower,ROOT/"assets"/tower)
image=practice.select_one(".masked-image img")
image.attrs.update(src="assets/"+tower,alt="A tree-lined street between towers and low stone buildings in warm light",width="1672",height="941")
image.attrs.pop("srcset",None)
# Keep the original orange wordmark, approved aerial image and sticky architecture.
hero=home.select_one("#chapter-01 .hero-media img")
original=ROOT/"assets/home-hero/approved-aerial-2048.webp"
for w in (768,1280):
    with Image.open(original) as im:
        h=round(im.height*w/im.width)
        im.resize((w,h),Image.Resampling.LANCZOS).save(original.with_name(f"approved-aerial-{w}.webp"),"WEBP",quality=93,method=6)
hero["srcset"]=", ".join(f"assets/home-hero/approved-aerial-{w}.webp {w}w" for w in (768,1280,2048))
hero["sizes"]="100vw"
# New ninth chapter with accurate active-state navigation.
home.footer["id"]="chapter-09";home.footer["data-chapter"]="9"
nav=home.select_one(".chapter-nav");settext(nav.select_one(".chapter-current small"),"/ 09")
dots=nav.select_one(".chapter-dots");last=dots.select_one('a[href="#chapter-08"]')
last["aria-label"]="Chapter 8: Regional presence";last["href"]="#regional-presence"
dots.append(frag('<a aria-label="Chapter 9: The next chapter" href="#chapter-09"><span>09</span></a>'))
home.body["class"]=["v23-home"]
save(ROOT/"index.html",home)

# All seven service captions now identify the actual image. Editorial arrangement and
# copy remain connected to the service scope rather than suggesting a different commission.
service_fixes=0
for p in (ROOT/"services").glob("*/index.html"):
    d=read(p);credit=d.select_one(".v21-service-credit")
    if credit:
        label=txt(credit.strong)+" — "+txt(credit.small)
        cap=d.select_one(".route-caption")
        if cap:settext(cap,label)
        # The glass caption already provides attribution; retain one visible caption.
        if cap:cap.decompose()
        service_fixes+=1
    d.body["class"]=["v23-service-detail"];save(p,d)
p=ROOT/"services/index.html";d=read(p)
d.body["class"]=["v23-services-page"]
for i,panel in enumerate(d.select(".service-panel")):panel["class"].append("v23-service-alternate" if i%2 else "v23-service-wide")
save(p,d)
# Consolidate overlapping expertise prose into an overview and seven service destinations.
p=ROOT/"expertise/index.html";d=read(p)
sections=d.main.find_all("section",recursive=False)
for e in sections[1:]:e.decompose()
services_index=read(ROOT/"services/index.html")
links=[]
for e in services_index.select(".service-panel"):
    a=e.select_one("a.round-link")
    h=e.find(["h2","h3"])
    if a and h:
        href=resolve(ROOT/"services/index.html",a["href"]).relative_to(ROOT).as_posix()
        links.append(f'<a class="v23-expertise-link" href="{rel(p,href)}">{esc(txt(h))} <span>↗</span></a>')
d.main.append(frag(f'<section class="editorial"><div class="eyebrow">OUR EXPERTISE</div><div><h2>From investigation to operation.</h2><p>Our professional services connect research, design, documentation and project delivery. Explore each discipline in detail.</p><div class="v23-expertise-links">{"".join(links)}</div></div></section>'))
save(p,d)
# Clients: one strong editorial story, distinct client and programme identities.
p=ROOT/"clients/index.html";d=read(p)
d.select_one("#cu-title").clear();d.select_one("#cu-title").append(frag("Shared ambition.<br><span>Lasting impact.</span>"))
client=d.select_one(".v21-client-references");ident=d.select_one(".cu-identity-section")
ident.insert_before(client.extract())
settext(client.select_one(".v21-client-head h2"),"Selected clients.")
settext(ident.select_one(".cu-identity-head h2"),"Public-sector programmes.")
settext(client.select_one(".v21-client-label"),"SELECTED CLIENT ORGANISATIONS")
for e in d.select(".cu-mark-top"):e.decompose()
d.body["class"]=["v23-client-page"];save(p,d)
# Professional registration has its own meaningful anchor, not the leadership anchor.
p=ROOT/"practice/index.html";d=read(p)
registration=next(e for e in d.main.select("section.editorial") if txt(e.h2)=="Professional registration")
registration["id"]="professional-registration"
save(p,d)
# Contact remains honest until an authorised server-side mail endpoint is provisioned.
# No false 'sent' state or public credentials. Clear direct email alternative.
p=ROOT/"contact/index.html";d=read(p)
form=d.select_one("#contact-form");form.insert_before(frag('<div class="v23-enquiry-choice"><h3>Discuss your project.</h3><p>Email our office directly, or prepare your brief using the form below and send it through your email application.</p><a class="round-link" href="mailto:info@tectonics.co.ke?subject=Project%20enquiry">Email the practice ↗</a></div>'))
settext(form.select_one('[data-form-status]'),"Prepare and review your message before sending it through your email application.")
save(p,d)
p=ROOT/"privacy/index.html";d=read(p)
d.main.clear();d.main.append(frag('''<section class="route-hero"><div class="route-copy"><span class="eyebrow">TECTONICS INTERNATIONAL / INFORMATION</span><h1>Privacy information</h1><p>Information about how this website handles project enquiries.</p></div></section><section class="editorial"><div class="eyebrow">ENQUIRIES AND WEBSITE USE</div><div><h2>Contacting our practice.</h2><p>The enquiry form prepares a message in your browser. It does not send or store your message on our website server. You may send it through your own email provider or contact our office directly.</p><p>Our website is hosted on GitHub Pages; the hosting service may process technical information needed to provide and secure the service. For further information, see the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub privacy statement</a>.</p><p>For questions about personal information you provide to our office, contact <a href="mailto:info@tectonics.co.ke">info@tectonics.co.ke</a>.</p></div></section>'''))
seo(d,p,"Privacy information","Information about website hosting and how project enquiries are prepared and sent.",index=False)
save(p,d)
# System-wide common navigation and footer component, keeping approved identity and all routes.
removed_social=0;footer_pages=0
pages=sorted(ROOT.rglob("*.html"))
for p in pages:
    doc=read(p)
    footer=doc.select_one(".v17-footer-glass")
    if footer:
        for e in list(footer.select(".v17-social")):e.decompose();removed_social+=1
        for e in list(footer.select("small")):
            if "Official social links pending" in txt(e) or "v17-footer-credit" in e.get("class",[]):e.decompose()
        cols=footer.select(".v17-footer-columns>div");assert len(cols)==4
        def link(name,target,anchor=""):
            href=(PREFIX+target if p.name=="404.html" else rel(p,target))+anchor
            return f'<a href="{esc(href)}">{esc(name)}</a>'
        for e,heading,items in [
            (cols[1],"Practice",[("About us","practice/index.html",""),("Leadership","practice/index.html","#v16-executive-name"),("Professional registration","practice/index.html","#professional-registration"),("Expertise","services/index.html",""),("Careers","contact/index.html","#careers")]),
            (cols[2],"Works",[("Selected works","projects/index.html",""),("Regional atlas","atlas/index.html",""),("Experience archive","projects/index.html","#experience"),("Gallery","gallery/index.html",""),("Design intelligence","design-intelligence/index.html","")]),
            (cols[3],"Company",[("Clients","clients/index.html",""),("Contact / project enquiries","contact/index.html",""),("Privacy information","privacy/index.html","")])]:
            e.clear();e.append(frag("<h3>"+heading+"</h3>"+"".join(link(*i) for i in items)))
        footer_pages+=1
    nav=doc.select_one("#navigation")
    if nav:
        # Retain the established six destinations, with Works before Expertise.
        children=nav.select(":scope > a")
        svc=next((x for x in children if "services/index.html" in x.get("href","")),None)
        work=next((x for x in children if "projects/index.html" in x.get("href","")),None)
        if svc and work:
            svc.clear();svc.append(frag('Expertise <span aria-hidden="true">↗</span>'))
            work.insert_after(svc.extract())
    # All navigation links referencing the old homepage atlas/study now lead to the
    # complete dedicated experience, not the short homepage introduction.
    for a in doc.select("a[href]"):
        v=a["href"]
        if v.endswith("index.html#regional-presence") and a.find_parent(class_="v23-region-preview") is None:
            a["href"]=(PREFIX+"atlas/index.html" if p.name=="404.html" else rel(p,"atlas/index.html"))
        if v.endswith("index.html#chapter-06") and p!=ROOT/"index.html":
            a["href"]=(PREFIX+"design-intelligence/index.html" if p.name=="404.html" else rel(p,"design-intelligence/index.html"))
    save(p,doc)
# Source-level motion changes: new nine-chapter index, robust specialist paths,
# accessible filter with progressive disclosure, a sane minimum zoom for locality labels.
js=ROOT/"motion.js";code=js.read_text()
code=code.replace("'People','The next chapter'","'People','Regional presence','The next chapter'").replace("active/8*100","active/9*100")
code=code.replace("if(chapters.length){document.querySelector('#chapter-number')","if(chapters.length&&document.querySelector('#chapter-number')){document.querySelector('#chapter-number')")
code=code.replace("new URL('assets/design-study/',document.baseURI)","new URL('./',new URL(lab.querySelector('[data-study-poster]').getAttribute('src'),document.baseURI))")
code=code.replace("poster.src=new URL('stage-0'+(index+1)+'.webp',base).href;","const nextPoster=new URL('stage-0'+(index+1)+'.webp',base).href;if(poster.src!==nextPoster)poster.src=nextPoster;")
# Lower maximum automatic focus; retain manual zoom and camera controls.
code=code.replace("const bw=Math.max(100,w*1.5,h*1.5*1040/590)","const bw=Math.max(220,w*1.7,h*1.7*1040/590)")
code=code.replace("const w=155,h=w*590/1040","const w=235,h=w*590/1040")
start=code.index("const search=document.querySelector('[data-search-input]')")
end=code.index("const zoom=document.querySelector('[data-zoom]')",start)
code=code[:start]+Path("consolidation-v23/portfolio.js").read_text()+"\n"+code[end:]
# Do not force preload of the two non-primary featured images on the landing page.
code=code.replace("preload(1);preload(-1);async function show","async function show")
js.write_text(code,encoding="utf-8")
# Single new coherent set of editorial rules. Keep legacy motion/geometry source intact.
with (ROOT/"styles.css").open("a",encoding="utf-8") as f:f.write("\n"+Path("consolidation-v23/editorial.css").read_text())
# Sitemap expands only for the substantial, indexable case studies and specialist pages.
ns="http://www.sitemaps.org/schemas/sitemap/0.9";ET.register_namespace("",ns)
tree=ET.parse(ROOT/"sitemap.xml");sr=tree.getroot()
existing={x.text for x in sr.iter("{"+ns+"}loc")}
for p in [atlas_path,study_path]+[ROOT/n["url"] for n in new if n["images"]]:
    uri=BASE+p.relative_to(ROOT).as_posix().replace("index.html","")
    if uri not in existing:
        e=ET.SubElement(sr,"{"+ns+"}url");ET.SubElement(e,"{"+ns+"}loc").text=uri
tree.write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
# Entire site audit after consolidation. No old page or original asset may disappear.
assert original_pages<={p.relative_to(ROOT).as_posix() for p in pages}
assert len(pages)==127 and footer_pages==127
missing=[];refs=0
for p in pages:
    doc=read(p)
    for e in doc.find_all(True):
        for k in ("href","src","data-full"):
            v=e.get(k)
            if not v:continue
            u=urlsplit(v)
            if u.scheme or u.netloc or not u.path:continue
            name=unquote(u.path)
            target=(ROOT/name[len(PREFIX):]).resolve() if name.startswith(PREFIX) else (p.parent/name).resolve()
            refs+=1
            if not target.is_relative_to(ROOT) or not target.exists():missing.append([str(p.relative_to(ROOT)),v])
assert not missing,missing[:20]
home=read(ROOT/"index.html")
assert len(home.select(".opening-stack>.panel"))==4 and not home.select_one(".rp-directory") and not home.select_one(".v20-study")
assert read(atlas_path).select_one(".rp-directory") and read(study_path).select_one(".tower-v22")
assert len(read(project_index).select(".directory .work-card"))==106
assert service_fixes==7
report={"version":"V2.3","pages":len(pages),"original_pages_preserved":len(original_pages),"portfolio_records":len(records),"new_project_profiles":[{"id":n["id"],"title":n["title"],"images":len(n["images"]),"location":n["location"]} for n in new],"mapped_records":geo["eligible_records"],"country_only_records":geo["country_only_records"],"locality_linked_records":geo["locality_linked_records"],"unlocated_records":len(geo["unlocated_records"]),"related_project_sets":len(related_report),"distinct_related_project_sets":len(set(tuple(v) for v in related_report.values())),"corrected_service_captions":service_fixes,"footers_refined":footer_pages,"inactive_social_blocks_removed":removed_social,"home_html_before":original_home_size,"home_html_after":(ROOT/"index.html").stat().st_size,"home_elements_before":original_home_elements,"home_elements_after":len(home.find_all(True)),"internal_links_checked":refs,"missing_links":missing,"font":"Inter Variable OFL-1.1 (Suisse Intl not supplied)","marigat_media":marigat_note,"enquiry_backend":"Not configured; genuine mailto/draft only","privacy":"Current factual site behaviour; formal legal approval outstanding","study":"Existing 3D tower and validated project imagery; separate dedicated route; professionally authored GLB not supplied"}
Path("v23-verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
