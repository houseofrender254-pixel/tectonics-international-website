"""V2.1: targeted atlas, design intelligence, services and client-directory refinement."""
from pathlib import Path
from bs4 import BeautifulSoup
import hashlib,json,shutil,os,re
from urllib.parse import urlsplit,unquote
from html import escape as E
ROOT=Path("_site").resolve()
src=Path("assets/service-projects")
dest=ROOT/"assets/service-projects";dest.mkdir(exist_ok=True,parents=True)
manifest=json.loads((src/"source.json").read_text())
assert set(manifest)=={"university","emurua"}
images={}
for group,entry in manifest.items():
    for im in entry["images"]:
        p=src/im["file"]
        assert hashlib.sha256(p.read_bytes()).hexdigest()==im["sha256"]
        shutil.copy2(p,dest/p.name)
        images[im["file"]]={**im,"project":entry["title"].rstrip(".")}
shutil.copy2(src/"source.json",dest/"source.json")
assert len(images)==13
def read(path):return BeautifulSoup(path.read_text(encoding="utf-8"),"html.parser")
def save(path,s):path.write_text(str(s),encoding="utf-8")
def frag(v):return BeautifulSoup(v,"html.parser")
def esc(v):return E(str(v),quote=True)
def rel(path,target):return os.path.relpath(ROOT/target,path.parent).replace(os.sep,"/")
def setimg(im,file,path):
    m=images[file]
    im["src"]=rel(path,"assets/service-projects/"+file)
    im["alt"]=m["alt"];im["width"]=str(m["width"]);im["height"]=str(m["height"])
    for key in ("srcset","sizes","data-src","data-full"):im.attrs.pop(key,None)
    im["decoding"]="async"
    return m
def img(file,path):
    m=images[file]
    return f'<img src="{esc(rel(path,"assets/service-projects/"+file))}" alt="{esc(m["alt"])}" width="{m["width"]}" height="{m["height"]}" loading="lazy" decoding="async">'

# Seven original service panels and detail pages, same exact original portfolio imagery.
services=[
 ("architecture","university-03.webp"),("planning","university-08.webp"),
 ("tender-assistance","emurua-04.webp"),("project-management","emurua-01.webp"),
 ("interior-design","university-01.webp"),("operation-maintenance","emurua-02.webp"),
 ("construction-supervision","university-04.webp")]
p=ROOT/"services/index.html";s=read(p);panels=s.select(".service-stack .service-panel");assert len(panels)==len(services)
service_report=[]
for (slug,file),panel in zip(services,panels):
    assert slug+"/index.html" in panel.select_one("a.round-link")["href"]
    m=setimg(panel.select_one(".service-visual img"),file,p)
    panel["class"].append("v21-service")
    panel.select_one(".service-visual").append(frag(f'<div class="v21-service-credit"><span>SELECTED WORKS / VISUALIZATION</span><strong>{esc(m["project"])}</strong><small>{esc(m["label"])}</small></div>'))
    page=ROOT/"services"/slug/"index.html";d=read(page)
    hero=d.select_one(".route-image img");assert hero
    setimg(hero,file,page)
    hero.parent.append(frag(f'<div class="v21-service-credit"><span>ARCHITECTURAL VISUALIZATION</span><strong>{esc(m["project"])}</strong><small>{esc(m["label"])}</small></div>'))
    for meta in d.head.select('meta[property="og:image"],meta[name="twitter:image"]'):
        meta["content"]="https://houseofrender254-pixel.github.io/tectonics-international-website/assets/service-projects/"+file
    save(page,d)
    service_report.append({"service":slug,"asset":file,"source_url":m["source_url"],"sha256":m["sha256"]})
save(p,s)

# Solid Natural Earth geography and clustered country/city controls; all locations stay unchanged.
p=ROOT/"index.html";s=read(p);area=s.select_one("[data-regional]");assert area
area["class"].append("atlas-v21")
wrap=area.select_one(".rp-map-wrap")
portfolio=json.loads((ROOT/"regional-portfolio.json").read_text())
country_meta={c["code"]:c for c in portfolio["countries"]}
for mode in ("world","africa"):
    svg=wrap.select_one(".rp-map-"+mode)
    assert svg
    defs=svg.find("defs");prefix="rp-"+mode
    for pattern in list(defs.find_all("pattern")):pattern.decompose()
    defs.append(frag(f'''<linearGradient id="{prefix}-land" x1="0" y1="0" x2=".35" y2="1"><stop stop-color="#6f8b7b"/><stop offset="1" stop-color="#344c42"/></linearGradient><linearGradient id="{prefix}-selected-land" x1="0" y1="0" x2=".8" y2="1"><stop stop-color="#e3b98d"/><stop offset="1" stop-color="#aa724c"/></linearGradient>'''))
    for path in svg.select("path[fill]"):
        val=path["fill"]
        if val==f"url(#{prefix}-dots)":
            path["fill"]=f"url(#{prefix}-land)";path["class"]=["v21-land"];path["stroke"]="#a0b3a0";path["stroke-opacity"]=".35";path["stroke-width"]=".6"
        elif val==f"url(#{prefix}-active)":
            path["fill"]=f"url(#{prefix}-selected-land)";path["stroke"]="#edd1a4";path["stroke-width"]="1.05";path["stroke-opacity"]=".85"
    # Anchor each country at its existing geographically derived representative point.
    # Compact, collision-separated cluster labels; no long cross-continent leader lines.
    markers=list(svg.select(".rp-marker"));assert len(markers)==len(country_meta)
    positions=[]
    for a in markers:
        code=a["data-country-select"];circles=a.find_all("circle",recursive=False)
        assert len(circles)>=2
        point=circles[-1];x=float(point["cx"]);y=float(point["cy"])
        positions.append((code,a,x,y))
    # Use different placement for world and Africa, keeping the true location anchor.
    offsets={"EGY":(15,-33),"KEN":(54,12),"UGA":(-60,-31),"RWA":(-65,23),"TZA":(64,39),"BWA":(-15,36)}
    for code,a,x,y in positions:
        dx,dy=offsets.get(code,(35,15))
        if mode=="world":dx*=.79;dy*=.84
        tx=x+dx;ty=y+dy
        c=country_meta[code];count=c["count"];width=56 if mode=="world" else 75
        label=code if mode=="world" else c["name"]
        width=max(width,len(label)*6.7+24)
        a.clear()
        a.append(frag(f'<title>{esc(c["name"])} — {count} portfolio references</title><circle class="v21-cluster-halo" cx="{x}" cy="{y}" r="13"/><circle class="v21-cluster-anchor" cx="{x}" cy="{y}" r="4.5"/><path class="v21-cluster-link" d="M{x} {y} L{tx} {ty}" fill="none"/><rect class="rp-label" x="{tx-width/2:.2f}" y="{ty-12:.2f}" width="{width:.2f}" height="24" rx="6"/><text class="v21-cluster-text" x="{tx:.2f}" y="{ty+3.6:.2f}" text-anchor="middle">{esc(label)} · {count}</text>'))
    assert not svg.find("pattern")
    # Geographic paths and camera coordinates remain the same.
surface=frag('<div class="v21-atlas-layout"><div class="v21-map-surface"><div class="v21-map-axis"><span>GEOGRAPHIC COVERAGE</span><span>Natural Earth / WGS84</span></div></div><aside class="v21-atlas-side" aria-label="Regional portfolio navigation"></aside></div>').div
wrap.select_one(".atlas-pan-controls").insert_after(surface)
for svg in list(wrap.select(".rp-map")):surface.select_one(".v21-map-surface").append(svg.extract())
side=surface.select_one(".v21-atlas-side")
side.append(frag('<div class="v21-side-label">EXPLORE OUR REGIONS</div><h3 class="v21-side-heading">Across borders.</h3>'))
choices=area.select_one(".rp-country-controls");assert choices
side.append(choices.extract())
side.append(wrap.select_one(".atlas-inspector").extract())
side.append(frag('<div class="v21-atlas-actions"><a class="round-link" href="#regional-directory">Browse all projects ↓</a><button type="button" data-v21-africa>Fit Africa</button></div>'))
wrap.select_one(".rp-map-top>span").string="TECTONICS / REGIONAL ATLAS"
area.select_one(".rp-intro-grid h2").clear();area.select_one(".rp-intro-grid h2").append(frag('Architecture<br><span>without borders.</span>'))
area.select_one(".rp-map-foot>span").string="Natural Earth · Country and city references. Confirm precise project locations with our office."
# Maintain full project access and the same counts; rework directory as a clear portfolio explorer.
area.select_one(".rp-directory-head h3").string="Find our work."
area.select_one(".rp-directory-head p").string="Explore our experience by sector, country and city. Select a location on the map or search the full portfolio."
for item in area.select(".rp-record,.atlas-unpinned-record"):item["class"].append("v21-record")

# A new, image-led Innovation & Technology section. The genuine project renders
# are separate from the original interactive architectural model, never relabelled as its geometry.
lab=s.select_one("#chapter-06 .v20-study");assert lab
lab["class"].append("v21-study")
intro=lab.select_one(".v20-intro")
intro.replace_with(frag(f'''<div class="v21-innovation-intro"><div class="v21-innovation-top"><span class="eyebrow">DESIGN INTELLIGENCE / MATERIAL &amp; METHOD</span><span class="eyebrow">01 — 05</span></div><div class="v21-innovation-heading"><h2 class="display">From imagination<br>to <em>built form.</em></h2><div><p>Architecture takes shape through the interplay of space, material, technical resolution and the human experience. Digital design enables us to explore these relationships with clarity and precision.</p><a class="round-link" href="expertise/index.html">Explore our expertise ↗</a></div></div><div class="v21-project-feature" data-innovation-feature>{img("university-03.webp",p)}<div class="v21-project-shade"></div><div class="v21-project-meta"><span>ARCHITECTURAL VISUALIZATION</span><h3 data-innovation-project>Johana Ngeno University.</h3><p data-innovation-detail>Campus architecture</p><div class="v21-feature-switch" role="group" aria-label="Choose project visualization"><button data-innovation-image="university-03.webp" type="button" aria-pressed="true">01 / University</button><button data-innovation-image="emurua-04.webp" type="button" aria-pressed="false">02 / Emurrua Dikir</button></div></div></div><div class="v21-explorer-intro"><div><span class="eyebrow">INTERACTIVE MATERIAL EXPLORER</span><h3>Explore the architecture.</h3></div><p>Orbit a fully surfaced conceptual building, examine material choices, compare lighting and separate the physical construction layers.</p></div></div>'''))
# Start with the resolved building: no blank schematic on first view.
poster=lab.select_one("[data-study-poster]")
poster["src"]="assets/design-study/stage-05.webp";poster["alt"]="Resolved courtyard architecture with stone, glazing, timber and landscaped arrival"
lab.select_one("[data-design-counter]").string="05 / 05"
lab.select_one("[data-study-view-label]").string="05 / ARCHITECTURAL EXPERIENCE"
lab.select_one("[data-study-stage-picker]")["aria-label"]="Choose material study"
for opt in lab.select("[data-study-stage-picker] option"):
    if opt["value"]=="4":opt["selected"]=""
    else:opt.attrs.pop("selected",None)
for b in lab.select("[data-design-step]"):b["aria-pressed"]="true" if b["data-design-step"]=="4" else "false"
lab.select_one("[data-design-range]")["value"]="4"
lab.select_one("[data-design-title]").string="Architectural experience"
lab.select_one("[data-design-text]").string="Experience a resolved architectural envelope, material palette and landscaped setting."
lab.select_one(".v20-panel-top span").string="EXPLORE DESIGN LAYERS"
lab.select_one(".v20-caption").string="Interactive architectural concept."
lab.select_one(".v20-portfolio")["class"].append("v21-case-study")
lab.select_one(".v20-portfolio figcaption").clear()
lab.select_one(".v20-portfolio figcaption").append(frag('<div class="eyebrow">ARCHITECTURE IN PRACTICE</div><h3>Johana Ngeno University.</h3><p>Explore material rhythm, campus identity and architectural expression through our project imagery.</p><a class="round-link" href="projects/index.html">Explore selected works ↗</a>'))
# Authentic project switching data, never source-injected markup.
tag=s.new_tag("script",type="application/json",id="v21-innovation-images")
tag.string=json.dumps({f:{"src":"assets/service-projects/"+f,"title":images[f]["project"]+".","label":images[f]["label"],"alt":images[f]["alt"],"width":images[f]["width"],"height":images[f]["height"]} for f in ("university-03.webp","emurua-04.webp")},ensure_ascii=False).replace("<","\\u003c")
lab.append(tag)
save(p,s)

# Preserve the existing approved client logo assets and all original organization names.
p=ROOT/"clients/index.html";s=read(p);old=s.select_one(".cu-history");assert old
old["class"].append("v21-client-references")
client_grid=old.select_one(".client-grid");assert client_grid and len(client_grid.select("img"))==2
paragraphs=[]
for para in old.find_all("p"):
    t=" ".join(para.get_text(" ",strip=True).split())
    if ":" in t and t.split(":",1)[0] in ("Education","Housing and offices","Health and industry","Banking","Other selected organisations","Other selected references"):
        label,body=t.split(":",1);paragraphs.append((label,body.strip()))
assert len(paragraphs)==5,paragraphs
logos=client_grid.extract()
old.clear()
old.append(frag('<div class="v21-client-head"><div><div class="section-label eyebrow">SELECTED CLIENT REFERENCES</div><h2>Relationships.<br>Shared ambition.</h2></div><p>Working across institutions, public bodies, commercial organisations and communities.</p></div>'))
logo_wrap=frag('<div class="v21-client-logos"><div class="v21-client-label">SELECTED ORGANISATIONS</div></div>').div;logo_wrap.append(logos);old.append(logo_wrap)
groups=frag('<div class="v21-client-groups" aria-label="Client references by sector"></div>').div
for i,(label,body) in enumerate(paragraphs,1):
    group=frag(f'<article class="v21-client-sector"><span>{i:02d} / CLIENT REFERENCES</span><h3>{esc("Public & civic institutions" if label.startswith("Other selected") else label)}</h3><p>{esc(body)}</p></article>')
    groups.append(group)
old.append(groups)
s.select_one(".cu-ledger")["class"].append("v21-programme-ledger")
s.select_one(".cu-identity-head h2").clear();s.select_one(".cu-identity-head h2").append(frag("Shared purpose.<br>Public impact."))
assert len(s.select(".cu-ledger img"))==4 and len(s.select(".cu-history .client-logo img"))==2
save(p,s)

# Refine the actual real-time physical renderer, not a screenshot mock-up.
model=ROOT/"assets/design-study/model.js";code=model.read_text()
replacements={
"renderer.toneMappingExposure=1.17":"renderer.toneMappingExposure=.92",
"scene.environmentIntensity=.88":"scene.environmentIntensity=.64",
"0x343e38":"0x26312b",
"0x777264,1.85":"0x615a50,.95",
"0xffedda,3.1":"0xffe7ca,2.5",
"sun.position.set(-32,48,24)":"sun.position.set(-24,34,20)",
"sun.shadow.radius=3":"sun.shadow.radius=3.5",
"0xc3d8ef,.42":"0xc3d8ef,.35",
"concrete:[187,181,169]":"concrete:[154,149,139]",
"stone:[203,195,180]":"stone:[183,170,148]",
"wood:[139,99,61]":"wood:[122,76,43]",
"ground:[107,121,92]":"ground:[77,95,63]",
"plaster:[225,218,202]":"plaster:[190,184,167]",
"n=(rand()-.5)*16":"n=(rand()-.5)*26",
"n+=3*Math.sin(x*.052+y*.07)+4*Math.sin(x*.018-y*.026)+2*Math.cos(y*.17+x*.09)":"n+=5*Math.sin(x*.052+y*.07)+7*Math.sin(x*.018-y*.026)+4*Math.cos(y*.17+x*.09)",
"bumpScale:.035":"bumpScale:.065",
"color:0x67818a,metalness:.24,roughness:.16,clearcoat:.75":"color:0x53717a,metalness:.18,roughness:.12,clearcoat:.85",
"camera.position.set(39*factor*extra,28*factor*extra,44*factor*extra)":"camera.position.set(48*factor*extra,30*factor*extra,54*factor*extra)",
"0x67818a);wood":"0x53717a);wood",
"ambient.intensity=dusk?.87:1.85":"ambient.intensity=dusk?.6:.95",
"sun.intensity=dusk?1.8:3.1":"sun.intensity=dusk?1.55:2.5",
"renderer.toneMappingExposure=dusk?1.02:1.17":"renderer.toneMappingExposure=dusk?.92:.92"
}
for a,b in replacements.items():
    assert a in code,a
    code=code.replace(a,b)
# Add architectural edge detailing and physical surface texture scale.
code=code.replace("const geometrySet=new Set();",'''// A shadowed, rounded landscape plinth and a restrained presentation environment.
 const geometrySet=new Set();''')
code=code.replace("const ground=solid(base,56,.75,44,0,-.52,0,stone);","const ground=solid(base,56,.75,44,0,-.52,0,stone);solid(base,55.9,.14,43.9,0,-.98,0,dark);")
code=code.replace("solid(sg,paneWidth,h,paneDepth,gx(at),cy,gz(at),glass);","solid(sg,paneWidth,h,paneDepth,gx(at),cy,gz(at),glass);const spandrel=dir==='x'?[bay-.12,.33,.19]:[.19,.33,bay-.12];solid(sg,...spandrel,gx(at),y+slab+.36,gz(at),stone);")
code=code.replace("for(let i=0;i<9;i++){const a=i*2.399","for(let i=0;i<17;i++){const a=i*2.399").replace("o.scale.set(h*.30,h*.24,h*.28)","o.scale.set(h*(.15+rand()*.09),h*(.13+rand()*.10),h*(.17+rand()*.08))")
model.write_text(code,encoding="utf-8")
source=ROOT/"assets/design-study/source.json";mm=json.loads(source.read_text());mm["model_sha256"]=hashlib.sha256(model.read_bytes()).hexdigest();mm["revision"]="V2.1 material, lighting, architectural detailing and camera refinement";source.write_text(json.dumps(mm,indent=2))

# Maintain existing interactive state and previous regressions; improve the default and new controls.
motion=ROOT/"motion.js";js=motion.read_text()
old="view(innerWidth<=760?'africa':'world');render();"
# Existing camera/filters remain unchanged. Initial view and reset prioritize Africa.
assert old in js
js=js.replace(old,"view('africa');render();")
old="setStage(0);\n // Live WebGL"
assert old in js
js=js.replace(old,"setStage(4);\n // Live WebGL")
js=js.replace("Architectural expression","Architectural experience").replace("ARCHITECTURAL EXPRESSION","ARCHITECTURAL EXPERIENCE")
motion.write_text(js+"\n"+Path("refinement-v21/v21.js").read_text(),encoding="utf-8")
with (ROOT/"styles.css").open("a",encoding="utf-8") as f:f.write("\n"+Path("refinement-v21/v21.css").read_text())

# Verify the entire assembled website remains intact; rendered posters are generated by render-v20.py next.
missing=[];refs=0
for page in ROOT.rglob("*.html"):
    doc=read(page)
    for el in doc.find_all(True):
        for key in ("src","href","data-full"):
            v=el.get(key)
            if not v:continue
            u=urlsplit(v)
            if u.scheme or u.netloc or not u.path:continue
            path=unquote(u.path);prefix="/tectonics-international-website/"
            target=(ROOT/path[len(prefix):]).resolve() if path.startswith(prefix) else (page.parent/path).resolve()
            refs+=1
            if target.parent==ROOT/"assets/design-study" and re.fullmatch(r"stage-0[1-5]\.webp",target.name):continue
            if not target.is_relative_to(ROOT) or not target.exists():missing.append([str(page.relative_to(ROOT)),v])
assert not missing,missing[:20]
assert len(list(ROOT.rglob("*.html")))==122
report={"version":"V2.1","pages":122,"service_images":service_report,"verified_original_images":len(images),"service_detail_pages":7,"client_logo_count":6,"client_sector_groups":5,"mapped_records":portfolio["eligible_records"],"portfolio_total_records":portfolio["portfolio_total_records"],"countries":len(country_meta),"city_reference_points":len(portfolio["locality_references"]),"solid_map":True,"no_invented_project_coordinates":True,"references_checked":refs,"missing":len(missing)}
Path("v21-verification.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
