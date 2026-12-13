"""V1.8: original experience index and interactive atlas derived from the existing portfolio.
No project-site coordinates, new project claims or independent map content database.
"""
import json,hashlib,re,unicodedata,os
from pathlib import Path
from collections import defaultdict
from html import escape as E
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
from shapely.geometry import shape
ROOT=Path("_site").resolve()
SOURCE="https://tecktonicswebsite.netlify.app/projects/#experience"
evidence_dir=Path("portfolio-evidence")
source_meta=json.loads((evidence_dir/"source.json").read_text())
raw=(evidence_dir/"experience-source.html").read_bytes()
assert source_meta["url"]==SOURCE
assert hashlib.sha256(raw).hexdigest()==source_meta["section_sha256"]
source=BeautifulSoup(raw,"html.parser")
articles=source.select("article.record")
assert len(articles)==13
def read(path):return BeautifulSoup(path.read_text(encoding="utf-8"),"html.parser")
def save(path,soup):path.write_text(str(soup),encoding="utf-8")
def frag(html):return BeautifulSoup(html,"html.parser")
def esc(v):return E(str(v),quote=True)
def text(v):return " ".join(v.split())
def norm(v):return " ".join(re.sub(r"[^a-z0-9]+"," ",unicodedata.normalize("NFKD",v).encode("ascii","ignore").decode().lower()).split())
index=ROOT/"projects/index.html"
portfolio=read(index)
cards=portfolio.select("main .directory .work-card")
assert len(cards)>0
category_names={"universities":"Educational universities","tertiary":"Educational — tertiary institutions","housing":"Housing","offices":"Offices","mixed":"Mixed urban developments","health":"Health facilities","industrial":"Industrial and food processing","hotels":"Hotels","banks":"Banks","ecumenical":"Ecumenical","markets":"Markets and shopping centres","carparks":"Multi-storey car parks","competitions":"Competitions"}
source_counts={}
source_parts=[]
source_by_category={}
for art in articles:
    key=art["data-category"];category=category_names[key];pages=art["data-source-pages"]
    anchor="experience-"+key
    heading=art.h3.get_text(" ",strip=True)
    items=art.select(".source-project-items li")
    source_counts[key]=len(items)
    # Copy the exact source text and nested institutional grouping in original order.
    # Reconstruct the markup from text, rather than injecting untrusted source HTML.
    content=[]
    for node in art.select_one(".dossier-project-list").find_all(recursive=False):
        if node.name=="h4":content.append("<h4>"+esc(node.get_text(" ",strip=True))+"</h4>")
        elif node.name=="ul":content.append("<ul>"+"".join("<li>"+esc(i.get_text(" ",strip=True))+"</li>" for i in node.find_all("li",recursive=False))+"</ul>")
    related=[a for a in cards if a["data-category"]==category and a.get("data-publication-status","published") not in ("draft","unpublished","archived")]
    assert related,category
    links="".join(f'<li><a href="{esc(a["href"])}">{esc(a.select_one("h3").get_text(" ",strip=True))} ↗</a></li>' for a in related)
    source_parts.append(f'<article class="atlas-experience-record" id="{anchor}"><details><summary><span><small>COMPANY PROFILE / P. {esc(pages)}</small><strong>{esc(heading)}</strong></span><span>{len(items)} source entries +</span></summary><div class="atlas-experience-body">{"".join(content)}<p class="notice">Source: company profile p. {esc(pages)}. The original classification and wording are retained.</p><details class="atlas-experience-links"><summary>Open related portfolio records ({len(related)})</summary><ul>{links}</ul></details></div></details></article>')
    source_by_category[category]={"anchor":anchor,"pages":pages,"section":heading}
# Existing directory stays the source of project identities; exact source transcription is a reference view.
portfolio.main.append(frag(f'''<section id="experience" class="atlas-experience" aria-labelledby="experience-title"><div class="atlas-experience-head"><div class="eyebrow">SOURCE REGISTER / 5.10</div><div><h2 id="experience-title">Experience index.</h2><p>Complete original list of selected previous works, in the source classification and bullet order. Proposals, competition entries and ambiguous records are not represented as completed works.</p><p><a class="round-link" href="{SOURCE}">Open original experience source ↗</a> <a class="round-link" href="../index.html#regional-presence">Explore regional atlas ↗</a></p><div class="atlas-experience-totals">{len(articles)} classifications · {sum(source_counts.values())} original source entries</div></div></div>{"".join(source_parts)}</section>'''))
# Add a direct experience link near the existing portfolio introduction.
portfolio.select_one(".route-copy").append(frag('<a class="round-link atlas-experience-jump" href="#experience">Complete experience index ↓</a>'))
all_records={}
for a in cards:
    path=(index.parent/urlsplit(a["href"]).path).resolve()
    assert path.is_relative_to(ROOT) and path.is_file()
    slug=path.parent.name
    if a.get("data-publication-status") in ("draft","unpublished","archived"):continue
    doc=read(path);title=doc.main.h1.get_text(" ",strip=True);desc=doc.main.select_one(".route-copy p").get_text(" ",strip=True)
    cat=a["data-category"]
    sr=source_by_category.get(cat)
    if sr:
        a["data-experience-source"]=sr["anchor"]
        note=frag(f'<p class="atlas-source-reference"><a href="../../projects/index.html#{sr["anchor"]}">Original experience register · profile p. {esc(sr["pages"])} ↗</a></p>')
        doc.main.select_one(".route-copy").append(note)
    image=a.select_one("img")
    image_path=None
    if image:
        ip=(index.parent/image["src"]).resolve()
        assert ip.is_relative_to(ROOT) and ip.is_file()
        image_path=ip.relative_to(ROOT).as_posix()
    all_records[slug]={"id":slug,"title":title,"description":desc,"category":cat,"url":path.relative_to(ROOT).as_posix(),"image":image_path,"country":a.get("data-country-verified"),"explicit_locality":a.get("data-geo-locality"),"source_evidence":a.get("data-geo-source"),"experience_source":sr}
    save(path,doc)
save(index,portfolio)

geo=ROOT/"regional-portfolio.json";data=json.loads(geo.read_text())
mapped={r["id"]:r for c in data["countries"] for g in c["groups"] for r in g["records"]}
assert set(mapped)<=set(all_records)
unlocated=[r for slug,r in all_records.items() if slug not in mapped]
assert len(mapped)+len(unlocated)==len(all_records)
assert {x["slug"] for x in data["omitted_records"]}=={r["id"] for r in unlocated}
places_path=Path("geography/populated-places-v5.1.1.json")
places_meta=json.loads(Path("geography/populated-places-source.json").read_text())
assert hashlib.sha256(places_path.read_bytes()).hexdigest()==places_meta["vendored_sha256"]
places=json.loads(places_path.read_text())
# Explicit place names in the approved record, not guessed geocoding of client names.
# Only a city present in the pinned Natural Earth data may become a locality marker.
# Ambiguous compound locations are preserved as text; do not assign them a city.
locations={
 "KEN":["Nairobi","Eldoret","Nakuru","Embu","Kisumu","Machakos","Naivasha","Mwingi","Kitale"],
 "RWA":["Kigali"],"TZA":["Dar es Salaam","Dodoma"],"EGY":["Cairo"],
 "BWA":[],"UGA":[]
}
places_lookup=defaultdict(list)
for p in places:
    places_lookup[(p["country"],norm(p["name"]))].append(p)
def resolve_place(country,name):
    vals=places_lookup[(country,norm(name))]
    if len(vals)!=1:return None
    p=vals[0];lon,lat=p["coordinates"]
    if not (-180<=lon<=180 and -90<=lat<=90):return None
    return p
clusters={}
group_localities={}
locality_record_ids=set()
for country in data["countries"]:
    code=country["code"]
    for g in country["groups"]:
        keys=set()
        for record in g["records"]:
            source_record=all_records[record["id"]]
            source_text=norm(record["title"]+" "+record["description"])
            wanted=source_record["explicit_locality"]
            candidates=[wanted] if wanted else [name for name in locations.get(code,[]) if re.search(r"(?<![a-z0-9])"+re.escape(norm(name))+r"(?![a-z0-9])",source_text)]
            refs=[]
            for name in candidates:
                p=resolve_place(code,name)
                if not p:continue
                key=code+"-"+norm(p["name"]).replace(" ","-")
                detail=clusters.setdefault(key,{"id":key,"country":code,"name":p["name"],"longitude":p["coordinates"][0],"latitude":p["coordinates"][1],"precision":"named-city reference point; not project coordinates","groups":set(),"records":set()})
                detail["groups"].add(g["id"]);detail["records"].add(record["id"]);keys.add(key)
                refs.append({"id":key,"name":p["name"],"precision":"city reference only","evidence":source_record["source_evidence"] if wanted else "Named locality in the original portfolio record"})
                locality_record_ids.add(record["id"])
            record["locality_references"]=refs
            if source_record["experience_source"]:record["experience_source"]=source_record["experience_source"]
        g["display"]=next(r for r in g["records"] if r["id"]==g["display"]["id"])
        group_localities[(code,g["id"])]=sorted(keys)
for key,value in clusters.items():
    value["groups"]=sorted(value["groups"]);value["records"]=sorted(value["records"])
    value["count"]=len(value["groups"])
assert clusters and "KEN-nairobi" in clusters and "RWA-kigali" in clusters
data["locality_references"]=sorted(clusters.values(),key=lambda x:(x["country"],x["name"]))
data["unlocated_records"]=unlocated
data["portfolio_total_records"]=len(all_records)
data["locality_linked_records"]=len(locality_record_ids)
data["country_only_records"]=len(mapped)-len(locality_record_ids)
data["experience_source"]={**source_meta,"classifications":len(articles),"source_entries":sum(source_counts.values()),"classification_entry_counts":source_counts}
data["locality_geography_source"]=places_meta
geo.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")

home=ROOT/"index.html";s=read(home);area=s.select_one("[data-regional]");assert area
area["class"].append("regional-atlas-v18")
intro=area.select_one(".rp-intro-grid")
intro.find_all("p")[1].string="Explore documented country and named-city references. The atlas distinguishes country-level records, city reference points and locations that remain unresolved. Proposals and competitions are not presented as completed works."
intro.select_one(".rp-cta").append(frag('<a class="round-link" href="projects/index.html#experience">Original experience index ↗</a>'))
stats=f'''<div class="atlas-stats" aria-label="Portfolio mapping coverage"><div><small>01 / DOCUMENTED COUNTRIES</small><strong>{len(data["countries"]):02d}</strong></div><div><small>02 / MAPPED SOURCE RECORDS</small><strong>{len(mapped)}<span> / {len(all_records)}</span></strong></div><div><small>03 / CITY REFERENCE POINTS</small><strong>{len(clusters):02d}</strong></div><div><small>04 / LOCATION UNRESOLVED</small><strong>{len(unlocated):02d}</strong></div></div>'''
area.select_one(".rp-intro").append(frag(stats))
wrap=area.select_one(".rp-map-wrap")
wrap.select_one(".rp-map-top>span").string="TECTONICS / GEOGRAPHICAL ATLAS"
wrap.select_one(".rp-map-modes").append(frag('<button type="button" data-map-view="locality" aria-pressed="false">City references</button>'))
for mode in ("world","africa"):
    svg=wrap.select_one(".rp-map-"+mode)
    svg["width"]="1200" if mode=="world" else "1040";svg["height"]="500" if mode=="world" else "590"
    svg["data-original-viewbox"]=svg["viewbox"] if "viewbox" in svg.attrs else svg["viewBox"]
# Preserve projection geometry of V1.7 exactly.
africa=wrap.select_one(".rp-map-africa")
X=lambda lon:(lon+29)/95*1040
Y=lambda lat:(40-lat)/78*590
layer=[]
for c in data["locality_references"]:
    x,y=X(c["longitude"]),Y(c["latitude"])
    name=esc(c["name"]);key=esc(c["id"])
    layer.append(f'<a class="atlas-locality-marker" data-locality-select="{key}" data-locality-country="{c["country"]}" href="#regional-directory" aria-label="{name}, {c["count"]} documented reference groups, city reference point"><title>{name} · {c["count"]} reference groups · city reference, not site coordinates</title><circle class="atlas-city-halo" cx="{x:.2f}" cy="{y:.2f}" r="12"/><circle class="atlas-city-core" cx="{x:.2f}" cy="{y:.2f}" r="4"/><circle class="atlas-city-target" cx="{x:.2f}" cy="{y:.2f}" r="12"/><text class="atlas-city-label" x="{x+8:.2f}" y="{y-7:.2f}" font-size="9">{name}</text></a>')
africa.append(frag('<g class="atlas-locality-layer">'+"".join(layer)+'</g>'))
# Zoom focus boxes derived from authoritative boundary polygons, not invented coordinates.
geom=json.loads(Path("geography/natural-earth-110m-v5.1.1.geojson").read_text())
geometries={f["properties"]["ADM0_A3"]:f for f in geom["features"]}
focus={}
for c in data["countries"]:
    minx,miny,maxx,maxy=shape(geometries[c["code"]]["geometry"]).bounds
    focus[c["code"]]=[X(minx),Y(maxy),X(maxx)-X(minx),Y(miny)-Y(maxy)]
toolbar='''<div class="atlas-camera" aria-label="Map camera controls"><button type="button" data-atlas-zoom="in" aria-label="Zoom in">+</button><button type="button" data-atlas-zoom="out" aria-label="Zoom out">−</button><button type="button" data-atlas-pan aria-pressed="false">Drag map</button><button type="button" data-atlas-camera-reset>Fit view</button><span data-atlas-scale aria-live="polite">1.0×</span></div><div class="atlas-pan-controls" aria-label="Pan map"><button type="button" data-atlas-direction="left" aria-label="Pan left">←</button><button type="button" data-atlas-direction="up" aria-label="Pan up">↑</button><button type="button" data-atlas-direction="down" aria-label="Pan down">↓</button><button type="button" data-atlas-direction="right" aria-label="Pan right">→</button></div>'''
wrap.select_one(".rp-map-top").insert_after(frag(toolbar))
wrap.select_one(".rp-map-foot>span").string="Natural Earth v5.1.1 · country boundaries and named-city reference points. Not surveyed project locations."
inspector='''<aside class="atlas-inspector" aria-label="Geographic selection summary"><div><span class="rp-eyebrow">PORTFOLIO / GEO INTELLIGENCE</span><h3 data-atlas-preview-name>Regional overview.</h3><p data-atlas-preview-text>Select a country or city reference point to explore its documented portfolio.</p></div><div class="atlas-inspector-visual"><img data-atlas-preview-img hidden alt="" loading="lazy"><a class="round-link" data-atlas-preview-link href="#regional-directory">Explore records ↓</a></div></aside>'''
wrap.append(frag(inspector))
directory=area.select_one(".rp-directory")
directory.select_one(".rp-directory-head h3").string="Explore every record."
directory.select_one(".rp-directory-head p").string="Search the entire published portfolio, including historical entries whose location remains unresolved. Linked aliases stay grouped; original records remain individually accessible."
search='''<div class="atlas-search"><label>Search portfolio<input type="search" data-atlas-search placeholder="Project, place, institution or category"></label><label>Geographical precision<select data-atlas-precision><option value="">All references</option><option value="locality">Named city reference</option><option value="country">Country-only reference</option><option value="unlocated">Location unresolved</option></select></label><button type="button" data-atlas-clear>Clear filters</button></div><div class="atlas-locality-controls"><label>Named city reference<select data-atlas-locality><option value="">All city references</option>'''+"".join(f'<option value="{esc(c["id"])}" data-country="{c["country"]}">{esc(c["name"])} ({c["country"]}) · {c["count"]} reference groups</option>' for c in data["locality_references"])+'''</select></label><p>City markers identify a named locality, not individual building locations.</p></div>'''
directory.select_one(".rp-directory-head").insert_after(frag(search))
country_map={c["code"]:c for c in data["countries"]}
for panel in directory.select(".rp-country"):
    c=country_map[panel["data-country-panel"]]
    nodes=panel.select(".rp-record")
    assert len(nodes)==len(c["groups"])
    for node,g in zip(nodes,c["groups"]):
        keys=group_localities[(c["code"],g["id"])]
        node["data-atlas-group"]=g["id"]
        node["data-atlas-localities"]=" ".join(keys)
        node["data-atlas-record-count"]=str(len(g["records"]))
        node["data-atlas-search"]=text(" ".join([c["name"],c["region"]]+[r["title"]+" "+r["description"]+" "+r["category"] for r in g["records"]]))
        if keys:
            cities=", ".join(clusters[k]["name"] for k in keys)
            node.select_one("small").string=g["display"]["category"]+" / "+cities+" · CITY REFERENCE"
        else:node.select_one("small").string=g["display"]["category"]+" / COUNTRY-LEVEL REFERENCE"
        for li,r in zip(node.select("details li"),g["records"]):
            # Expose the individual record's source precision within the existing alias list.
            loc=r.get("locality_references",[])
            suffix=" · "+", ".join(x["name"] for x in loc)+" (city reference)" if loc else " · country-level"
            li.append(suffix)
unlocated_html=[]
for r in unlocated:
    image=f'<img src="{esc(r["image"])}" alt="{esc(r["title"])}" loading="lazy" decoding="async">' if r["image"] else ""
    unlocated_html.append(f'<article class="atlas-unpinned-record" data-atlas-unlocated data-atlas-search="{esc(r["title"]+" "+r["description"]+" "+r["category"])}">{image}<div><small>{esc(r["category"])} / LOCATION UNRESOLVED</small><h4><a href="{esc(r["url"])}">{esc(r["title"])} ↗</a></h4><p>{esc(r["description"])}</p><p class="atlas-unpinned-note">Retained in the published portfolio. No map pin has been assigned without location evidence.</p></div></article>')
directory.select_one(".rp-country-panels").insert_after(frag(f'<section class="atlas-unlocated" data-atlas-unlocated-panel id="regional-unlocated"><header><div><small>PORTFOLIO / GEOGRAPHICAL REVIEW</small><h3>Location unresolved.</h3></div><span>{len(unlocated)} source records</span></header><p>These original entries lack sufficient location evidence. They remain fully searchable and linked; no speculative geographic markers are used.</p><div class="rp-record-grid">{"".join(unlocated_html)}</div></section>'))
directory.select_one(".rp-source-note").replace_with(frag(f'<p class="rp-source-note">Sources: <a href="projects/index.html#experience">complete original experience register</a>, approved company profile and original published portfolio; Natural Earth country and named-city geography. {len(all_records)} published source records, {len(mapped)} mapped records grouped into {data["mapped_reference_groups"]} documented reference groups. {len(unlocated)} unresolved records are included without pins. No site coordinates or completed-project totals are inferred.</p>'))
meta={"countries":[{"code":c["code"],"name":c["name"],"region":c["region"],"count":c["count"],"record_count":sum(len(g["records"]) for g in c["groups"]),"image":next((g["display"]["image"] for g in c["groups"] if g["display"]["image"]),None),"focus":focus[c["code"]]} for c in data["countries"]],"localities":[{k:v for k,v in c.items() if k not in ("groups","records")} for c in data["locality_references"]]}
tag=s.new_tag("script",type="application/json",id="atlas-meta");tag.string=json.dumps(meta,ensure_ascii=False).replace("<","\\u003c");area.append(tag)
save(home,s)
# Add direct source register navigation across all existing footer layouts.
for path in ROOT.rglob("*.html"):
    doc=read(path)
    footer=doc.select_one(".v17-footer-glass")
    links=footer.select(".v17-footer-columns>div")
    target=links[2]
    a=doc.new_tag("a",href=("/tectonics-international-website/projects/index.html#experience" if path.name=="404.html" else os.path.relpath(index,path.parent).replace(os.sep,"/")+"#experience"))
    a.string="Experience index";target.append(a);save(path,doc)
# Replace only the previous regional controller; all other website scripts remain untouched.
motion=ROOT/"motion.js";code=motion.read_text()
old=Path("regional-upgrade/v17.js").read_text()
assert code.endswith("\n"+old)
motion.write_text(code[:-(len(old)+1)]+"\n"+Path("atlas-upgrade/v18.js").read_text(),encoding="utf-8")
with (ROOT/"styles.css").open("a",encoding="utf-8") as f:f.write("\n"+Path("atlas-upgrade/v18.css").read_text())
# Final source integrity and all local reference checks, including SVG anchor targets.
missing=[];checks=0
for path in ROOT.rglob("*.html"):
    doc=read(path)
    for el in doc.find_all(True):
        for key in ("src","href","data-full"):
            value=el.get(key)
            if not value:continue
            u=urlsplit(value)
            if u.scheme or u.netloc:continue
            rel=unquote(u.path);prefix="/tectonics-international-website/"
            target=path if not rel else (ROOT/rel[len(prefix):]).resolve() if rel.startswith(prefix) else (path.parent/rel).resolve()
            checks+=1
            if not target.is_relative_to(ROOT) or not target.exists():missing.append([str(path.relative_to(ROOT)),value])
            elif u.fragment and (el.find_parent(class_="v17-footer") or el.find_parent(id="regional-presence") or el.find_parent(id="experience") or el.find_parent(class_="atlas-source-reference")) and target.suffix==".html":
                dest=doc if target==path else read(target)
                if not dest.find(id=unquote(u.fragment)):missing.append([str(path.relative_to(ROOT)),value,"missing fragment"])
assert not missing,missing[:20]
p=read(index);original=[text(x.get_text(" ",strip=True)) for a in articles for x in a.select(".source-project-items li")]
rendered=[text(x.get_text(" ",strip=True)) for a in p.select(".atlas-experience-body>ul") for x in a.select("li")]
assert original==rendered,"Original experience source list changed"
assert len(list(ROOT.rglob("*.html")))==122
report={"version":"V1.8","pages":122,"source_experience_url":SOURCE,"source_hash_verified":True,"original_classifications":len(articles),"original_source_entries":len(original),"source_entries_preserved_in_order":True,"portfolio_records":len(all_records),"mapped_records":len(mapped),"country_only_records":len(mapped)-len(locality_record_ids),"locality_linked_records":len(locality_record_ids),"city_reference_points":len(clusters),"unlocated_records":len(unlocated),"country_counts":{c["name"]:c["count"] for c in data["countries"]},"mapped_reference_groups":data["mapped_reference_groups"],"references_checked":checks,"missing_references":len(missing),"unresolved":[{"id":r["id"],"title":r["title"]} for r in unlocated],"city_names":[c["name"]+", "+c["country"] for c in data["locality_references"]]}
Path("v18-verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
