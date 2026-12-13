"""Build the regional experience and footer from the existing published project index.
No separate project database. Geography is a versioned public-domain cartographic asset.
"""
import json,re,hashlib,os,math,sys,datetime
from pathlib import Path
from collections import defaultdict
from html import escape as E
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
from shapely.geometry import shape
ROOT=Path(sys.argv[1] if len(sys.argv)>1 else "_site").resolve()
SOURCE="TECTONICS INTERNATIONAL PROFILE - REVISED.pdf, sections 5.10–5.20"
GEO=Path("geography/natural-earth-110m-v5.1.1.geojson")
GM=json.loads(Path("geography/source.json").read_text())
assert hashlib.sha256(GEO.read_bytes()).hexdigest()==GM["vendored_sha256"]
features=json.loads(GEO.read_text())["features"]
features_by_code={f["properties"]["ADM0_A3"]:f for f in features}
def read(p):return BeautifulSoup(p.read_text(encoding="utf-8"),"html.parser")
def save(p,s):p.write_text(str(s),encoding="utf-8")
def frag(s):return BeautifulSoup(s,"html.parser")
def esc(s):return E(str(s),quote=True)
# Geographic normalization rules only. A country must be supported by an actual
# published portfolio record, not by a separate list of countries of engagement.
# More specific location evidence takes priority over a client nationality.
rules=[
 ("RWA",r"\b(?:Rwanda|Kigali)\b"),
 ("TZA",r"\b(?:Tanzania|Tanzanian Parliament|Dar.es.salaam|Dodoma)\b"),
 ("UGA",r"\b(?:Uganda|Bugala Study Centre)\b"),
 ("BWA",r"\b(?:Botswana|Lobatse|Gaborone)\b"),
 ("EGY",r"\b(?:Egypt|Cairo)\b"),
 ("KEN",r"\b(?:Nairobi|Eldoret|Nakuru|Kitui|Embu|Kisumu|Machakos|Kiambu|Naivasha|Bomet|Mwingi|Juja|Kitale|Litein|Vipingo|Kasarani|Njoro|Kikuyu|Karen|Yatta|Tseikuru|Matanyani|Kautha|Kirinyaga|Nyali|Kenyatta University|University of Nairobi|Egerton University|Maseno University|Kenyatta National Hospital|Central Bank of Kenya|Jomo Kenyatta International Airport|Kenya Tourists Development Authority)\b")
]
# Alias grouping is a portfolio record identity correction, not a map content database.
# Conservatively group only explicitly matching institution/project records, retain links.
alias_prefixes=[
 ("shelter-afrique",["shelter-afrique"]),
 ("university-of-nairobi",["university-of-nairobi"]),
 ("kigali-geninno-office",["office-development-for-geninno-sari-kigali-rwanda","office-block-for-genimmo-kigali-rwanda"]),
 ("alexis-hotel",["alexis-hotel-"]),
 ("world-bank-kigali",["world-bank-imf-adb-headquarters-"]),
 ("afreximbank-cairo",["african-export-import-bank-headquarters-"]),
 ("kitui-assembly",["kitui-county-assembly"]),
 ("muli-mall",["muli-house-shopping-mall-","muli-shopping-mall-","muli-mall-kitui-"]),
 ("nhif-car-park",["nhif-multi-storey-car-park-"]),
 ("nairobi-baptist-ministry",["new-ministry-centre-for-nairobi-baptist-church-","nairobi-baptist-church-new-ministry-centre-"]),
 ("knh-private-wing",["kenyatta-national-hospital-nairobi-private-wing-","kenyatta-national-hospital-renovation-alteration-and-extension-of-private-w-"]),
 ("nigerian-residence-nairobi",["nigerian-high-commissioner-s-residence-"]),
]
def normalized_country(text):
    matches=[(c,re.search(p,text,re.I)) for c,p in rules]
    matches=[(c,m) for c,m in matches if m]
    # Country/client ambiguity is resolved only when explicit non-Kenyan location exists.
    foreign=[(c,m) for c,m in matches if c!="KEN"]
    if len(foreign)>1:return None,None
    if foreign:return foreign[0][0],foreign[0][1].group()
    if matches:return matches[0][0],matches[0][1].group()
    return None,None
def group_id(slug):
    for key,prefixes in alias_prefixes:
        if any(slug.startswith(prefix) for prefix in prefixes):return key
    return slug
def extract_portfolio():
    index=ROOT/"projects/index.html";s=read(index)
    records=[];omitted=[]
    cards=s.select("main .directory .work-card")
    if not cards:cards=s.select("main .work-card")
    for a in cards:
        # Only the actual public portfolio directory is eligible.
        if a.get("data-publication-status") in ("unpublished","draft","archived"):continue
        p=(index.parent/urlsplit(a["href"]).path).resolve()
        assert p.is_relative_to(ROOT) and p.is_file()
        page=read(p);main=page.main
        title=main.select_one("h1").get_text(" ",strip=True)
        description=main.select_one(".route-copy p").get_text(" ",strip=True)
        slug=p.parent.name
        text=title+" "+description
        code,evidence=normalized_country(text)
        explicit=a.get("data-country-verified")
        if explicit:
            assert explicit in features_by_code and a.get("data-geo-source")
            code=explicit;evidence=a["data-geo-source"]
        # Country of a diplomatic client alone is not location evidence.
        if not code:
            omitted.append({"slug":slug,"reason":"No unambiguous location in approved record"})
            continue
        assert code in features_by_code
        group=a.get("data-engagement-id") or group_id(slug)
        a["data-country-verified"]=code
        a["data-geo-source"]=evidence
        a["data-engagement-id"]=group
        a["data-publication-status"]="published"
        for name,val in [("tectonics:country",code),("tectonics:engagement-id",group),("tectonics:geo-evidence",evidence)]:
            old=page.head.find("meta",attrs={"name":name})
            if old:old["content"]=val
            else:page.head.append(page.new_tag("meta",attrs={"name":name,"content":val}))
        save(p,page)
        image=a.select_one("img")
        image_rel=None
        if image:
            ip=(index.parent/image["src"]).resolve()
            assert ip.is_relative_to(ROOT) and ip.exists()
            image_rel=ip.relative_to(ROOT).as_posix()
        records.append({"id":slug,"group":group,"country":code,"title":title,"description":description,"category":a["data-category"],"url":p.relative_to(ROOT).as_posix(),"image":image_rel,"location_evidence":evidence,"precision":"country","source":SOURCE,"status":"Not established by profile record"})
    # Fill previously unmatched illustrative alias with known location only when
    # its identity is already explicitly grouped with a verified source.
    grouped=defaultdict(list)
    for r in records:grouped[(r["country"],r["group"])].append(r)
    for key,items in grouped.items():
        assert all(i["country"]==key[0] for i in items)
    identities=defaultdict(set)
    for row in records:identities[row["group"]].add(row["country"])
    assert all(len(v)==1 for v in identities.values()), "Conflicting geographic aliases"
    # Never infer completion or total historic work from this conservative subset.
    save(index,s)
    return records,grouped,omitted
records,groups,omitted=extract_portfolio()
country_codes=sorted(set(x["country"] for x in records))
assert len(country_codes)>0
country_names={c:features_by_code[c]["properties"]["NAME_EN"] for c in country_codes}
# Derived, regenerated output (not a manually maintained source).
countries=[]
for code in sorted(country_codes,key=lambda c:country_names[c]):
    f=features_by_code[code];members=[]
    for (c,g),items in sorted(groups.items()):
        if c!=code:continue
        preferred=sorted(items,key=lambda x:(x["image"] is None,x["category"]=="Pictorial archive",x["id"]))[0]
        members.append({"id":g,"display":preferred,"records":items})
    countries.append({"code":code,"name":country_names[code],"region":f["properties"]["SUBREGION"],"count":len(members),"groups":members})
def coords(feature):
    g=feature["geometry"]
    if not g:return []
    return [g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"] if g["type"]=="MultiPolygon" else []
def render_map(mode):
    world=mode=="world"
    W,H=(1200,500) if world else (1040,590)
    lon0,lon1,lat0,lat1=(-180,180,-60,84) if world else (-29,66,-38,40)
    X=lambda lon:(lon-lon0)/(lon1-lon0)*W
    Y=lambda lat:(lat1-lat)/(lat1-lat0)*H
    def path(f):
        parts=[]
        for poly in coords(f):
            for ring in poly:
                if not ring:continue
                parts.append("M"+"L".join(f"{X(lon):.1f},{Y(lat):.1f}" for lon,lat,*_ in ring)+"Z")
        return "".join(parts)
    id="rp-"+mode
    defs=f'<defs><pattern id="{id}-dots" width="10" height="8" patternUnits="userSpaceOnUse"><ellipse cx="5" cy="4" rx="3.8" ry="2.5" fill="#91a69e" fill-opacity=".25"/></pattern><pattern id="{id}-active" width="10" height="8" patternUnits="userSpaceOnUse"><ellipse cx="5" cy="4" rx="4" ry="2.7" fill="#f6d8b4"/></pattern><radialGradient id="{id}-halo"><stop offset="0" stop-color="#fc6f00" stop-opacity=".5"/><stop offset="1" stop-color="#fc6f00" stop-opacity="0"/></radialGradient></defs>'
    land=''.join(f'<path d="{path(f)}" fill="url(#{id}-dots)" fill-rule="evenodd"/>' for f in features if f["properties"].get("NAME_EN")!="Antarctica")
    active=''.join(f'<path class="rp-territory" data-map-country="{c}" d="{path(features_by_code[c])}" fill="url(#{id}-active)" fill-rule="evenodd"/>' for c in country_codes)
    pts=[]
    for c in countries:
        pt=shape(features_by_code[c["code"]]["geometry"]).representative_point()
        pts.append((c,X(pt.x),Y(pt.y)))
    pts.sort(key=lambda item:item[2])
    # Separate labels around the concentration, without moving the geographic anchor.
    labels=[]
    sides=[[],[]]
    for n,item in enumerate(pts):sides[n%2].append(item)
    for side,items in enumerate(sides):
        for n,(c,x,y) in enumerate(items):
            labelx=(W*.39 if side==0 else W*.79) if world else (W*.12 if side==0 else W*.88)
            labely=(80+(H-170)*(n+.5)/max(1,len(items))) if world else (75+(H-150)*(n+.5)/max(1,len(items)))
            name=esc(c["name"]);code=c["code"];width=max(92,len(c["name"])*8+27)
            labels.append(f'<a class="rp-marker" data-country-select="{code}" href="#rp-country-{code}" aria-label="Explore {name} — {c["count"]} documented reference groups"><circle cx="{x:.1f}" cy="{y:.1f}" r="20" fill="url(#{id}-halo)"/><path d="M{x:.1f},{y:.1f} L{x:.1f},{labely:.1f} L{labelx:.1f},{labely:.1f}" fill="none" stroke="#d8d6c4" stroke-opacity=".64" stroke-width="1"/><circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#fc6f00" stroke="#fff1df" stroke-width="1"/><rect class="rp-label" x="{labelx-width/2:.1f}" y="{labely-18:.1f}" width="{width}" height="36" rx="18"/><text x="{labelx:.1f}" y="{labely+4:.1f}" text-anchor="middle" fill="#f7f5ef" font-size="12" letter-spacing=".4">{name.upper()}</text></a>')
    return f'<svg class="rp-map rp-map-{mode}" data-map-mode="{mode}" viewBox="0 0 {W} {H}" role="group" aria-label="{mode.title()} country-level engagement map">{defs}<g>{land}{active}</g>{"".join(labels)}</svg>'
regions=sorted(set(c["region"] for c in countries))
directory=[]
for c in countries:
    cards=[]
    for g in c["groups"]:
        d=g["display"]
        img=f'<img src="{esc(d["image"])}" alt="{esc(d["title"])}" loading="lazy" decoding="async">' if d["image"] else ""
        links="".join(f'<li><a href="{esc(r["url"])}">{esc(r["title"])} ↗</a></li>' for r in g["records"])
        cards.append(f'<article class="rp-record">{img}<div><small>{esc(d["category"])} / COUNTRY-LEVEL</small><h4><a href="{esc(d["url"])}">{esc(d["title"])} ↗</a></h4><p>{esc(d["description"])}</p><details><summary>{len(g["records"])} source record{"s" if len(g["records"])!=1 else ""}</summary><ul>{links}</ul></details></div></article>')
    directory.append(f'<section class="rp-country" id="rp-country-{c["code"]}" data-country-panel="{c["code"]}" data-region="{esc(c["region"])}"><header><div><small>{esc(c["region"])} / COUNTRY-LEVEL ENGAGEMENT</small><h3>{esc(c["name"])}</h3></div><span>{c["count"]} documented reference groups</span></header><div class="rp-record-grid">{"".join(cards)}</div></section>')
buttons="".join(f'<button type="button" data-country-select="{c["code"]}" aria-pressed="false">{esc(c["name"])} <span>{c["count"]}</span></button>' for c in countries)
region_buttons="".join(f'<button type="button" data-region-filter="{esc(r)}" aria-pressed="false">{esc(r)}</button>' for r in regions)
regional=f'''<section class="regional-presence-v17" id="regional-presence" aria-labelledby="regional-title" data-regional>
<div class="rp-intro"><div class="rp-eyebrow">REGIONAL PRESENCE / GEOGRAPHICAL REACH</div><div class="rp-intro-grid"><h2 id="regional-title">Architecture<br><span>Beyond Borders.</span></h2><div><p>Our company profile documents architectural, planning, interior design and project management experience across East and Central Africa, with selected records in other African countries.</p><p>Explore the verified geographical references in our published portfolio. Entries include historical experience, proposals, competitions and illustrations; they do not establish completed works or permanent offices.</p><div class="rp-cta"><a class="round-link" href="#regional-directory">Explore regional projects ↓</a><a class="round-link" href="projects/index.html">Discover our portfolio ↗</a></div></div></div></div>
<div class="rp-map-wrap"><div class="rp-map-top"><span>{len(countries)} DOCUMENTED COUNTRIES</span><div class="rp-map-modes" aria-label="Geographical view"><button type="button" data-map-view="world" aria-pressed="true">World</button><button type="button" data-map-view="africa" aria-pressed="false">Africa detail</button></div></div>{render_map("world")}{render_map("africa")}<div class="rp-map-foot"><span>Made with Natural Earth · 1:110m · country-level reference points, not project coordinates</span><button type="button" data-map-reset>Reset overview ↺</button></div></div>
<div id="regional-directory" class="rp-directory"><div class="rp-directory-head"><div><span class="rp-eyebrow">PORTFOLIO / GEOGRAPHICAL INDEX</span><h3>Explore by country.</h3></div><p>Derived from the published project directory; linked records are grouped where the source identifies the same engagement. Counts are documented reference groups, not a verified count of completed projects.</p></div><div class="rp-region-controls" aria-label="Filter regions"><button type="button" data-region-filter="" aria-pressed="true">All regions</button>{region_buttons}</div><div class="rp-country-controls" aria-label="Choose country">{buttons}</div><p class="rp-status" aria-live="polite" data-regional-status>{len(countries)} countries · {len(groups)} mapped reference groups</p><div class="rp-country-panels">{"".join(directory)}</div><p class="rp-source-note">Source: approved company profile, sections 5.10–5.20, and <a href="projects/index.html">existing public portfolio</a>. Geographic precision is country-level; current status is not established. Unresolved records are omitted from the geographical index.</p></div></section>'''
home=ROOT/"index.html";s=read(home);s.main.append(frag(regional));save(home,s)
# Rebuild all footers with correct relative navigation, preserving existing original architectural image.
social=json.loads(Path("regional-upgrade/social-links.json").read_text())
icons={
"Facebook":'<path d="M14 21v-8h3l.5-4H14V7c0-1 .4-2 2-2h2V2h-3c-4 0-6 2-6 6v1H6v4h3v8z"/>',
"LinkedIn":'<path d="M3 9h4v12H3zM5 2a2.4 2.4 0 1 0 0 4.8A2.4 2.4 0 0 0 5 2zm5 7h4v1.6c.8-1.2 2-2 3.7-2 3.1 0 4.3 2 4.3 5V21h-4v-6c0-1.7-.5-2.8-2-2.8-1.4 0-2 1-2 2.8v6h-4z"/>',
"X":'<path d="M3 3h4.5l5.2 7L19 3h2.2l-7.5 8.5L22 21h-4.5l-5.8-7.6L5 21H2.8l8-9.1L3 3zm3.7 1.7 11.7 14.6h1L7.8 4.7z"/>',
"Instagram":'<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.6" cy="6.7" r="1.2"/>'
}
for p in ROOT.rglob("*.html"):
    s=read(p);foot=s.footer;assert foot
    rel=lambda path:("/tectonics-international-website/"+path) if p.name=="404.html" else os.path.relpath(ROOT/path,p.parent).replace(os.sep,"/")
    existing=foot.select_one(".closing-image img")
    assert existing and existing.get("src")
    existing["loading"]="lazy";existing["decoding"]="async"
    credit=foot.select_one(".image-credit").get_text(" ",strip=True)
    # Preserve chapter id and data-chapter for homepage navigation.
    foot["class"]=["closing","chapter","v17-footer"]
    content=foot.select_one(".closing-content")
    assert content
    def links(items):return "".join(f'<a href="{esc(rel(path.split("#")[0])+("#"+path.split("#",1)[1] if "#" in path else ""))}">{esc(label)}</a>' for label,path in items)
    def social_item(name):
        icon=f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">{icons[name]}</svg>'
        url=social[name]
        if url:
            assert urlsplit(url).scheme=="https" and urlsplit(url).netloc
            return f'<a href="{esc(url)}" aria-label="{name}" rel="noopener noreferrer">{icon}</a>'
        return f'<span role="img" aria-label="{name} — official link not yet configured" title="{name}: official link pending">{icon}</span>'
    social_html="".join(social_item(n) for n in icons)
    markup=f'''<div class="v17-footer-glass"><div class="v17-footer-lead"><div><div class="eyebrow light">THE NEXT CHAPTER / TECTONICS INTERNATIONAL</div><p class="closing-intro">Designing Today.<br>Shaping Tomorrow.</p><p>Architecture, planning, interior design and project management.</p></div><a class="round-link" href="{rel("contact/index.html")}">Start a conversation ↗</a></div><div class="v17-footer-columns"><div class="v17-footer-identity"><img src="{rel("assets/brand/tectonics-international-display.png")}" alt="Official Tectonics International logo" loading="lazy"><p>Practical. Durable. Beautiful.</p><p>Karen Road, Karen<br>Nairobi, Kenya</p><a href="mailto:info@tectonics.co.ke">info@tectonics.co.ke</a><a href="tel:+254708085733">+254 708 085 733</a></div><div><h3>Explore</h3>{links([("Home","index.html"),("About us","practice/index.html"),("Design philosophy","index.html#chapter-03"),("Our approach","practice/index.html"),("Innovation & technology","index.html#chapter-06")])}</div><div><h3>Portfolio</h3>{links([("Selected works","index.html#chapter-05"),("Projects","projects/index.html"),("Architectural sectors","sectors/index.html"),("Regional presence","index.html#regional-presence"),("Company gallery","gallery/index.html")])}</div><div><h3>Company</h3>{links([("Leadership","practice/index.html#v16-executive-name"),("Professional memberships","practice/index.html#v16-executive-name"),("Services","services/index.html"),("Clients","clients/index.html"),("Contact / project enquiries","contact/index.html")])}<div class="v17-social" aria-label="Social platforms — official links pending">{social_html}</div><small>Official social links pending.</small></div></div><div class="v17-footer-legal"><span>© <span data-copyright-year>{datetime.date.today().year}</span> Tectonics International.</span><a href="{rel("privacy/index.html")}">Privacy information</a><a class="toplink" href="#top">Back to top ↑</a></div><div class="closing-brand" aria-label="TECTONICS INTERNATIONAL"><span>TECTONICS</span><span>INTERNATIONAL</span></div><small class="v17-footer-credit">{esc(credit)}</small></div>'''
    content.clear();content.append(frag(markup))
    save(p,s)
# Preserve V1.6 image-stage visibility and trigger decoding reliably across browsers.
for p in (home,):
    s=read(p);im=s.select_one("[data-stage-real] img");im["loading"]="eager";save(p,s)
for target,overlay in [("styles.css","v17.css"),("motion.js","v17.js")]:
    with (ROOT/target).open("a",encoding="utf-8") as f:f.write("\n"+Path("regional-upgrade",overlay).read_text(encoding="utf-8"))
# Final link/asset audit including footer fragment targets.
missing=[];count=0
for p in ROOT.rglob("*.html"):
    s=read(p)
    for e in s.find_all(True):
        for key in ("src","href","data-full"):
            v=e.get(key)
            if not v:continue
            u=urlsplit(v)
            if u.scheme or u.netloc:continue
            path=unquote(u.path);prefix="/tectonics-international-website/"
            target=p if not path else (ROOT/path[len(prefix):]).resolve() if path.startswith(prefix) else (p.parent/path).resolve()
            count+=1
            if not target.is_relative_to(ROOT) or not target.exists():missing.append([p.relative_to(ROOT).as_posix(),v])
            elif u.fragment and e.find_parent(class_="v17-footer") and target.suffix==".html":
                t=read(target)
                if not t.find(id=unquote(u.fragment)):missing.append([p.relative_to(ROOT).as_posix(),v,"missing fragment"])
assert not missing,missing[:20]
# A generated data artifact supports verifiable synchronization and audit.
data={"source":"Published projects/index.html and linked project pages","verification_source":SOURCE,"geographic_precision":"country; representative point is not a project coordinate","countries":countries,"eligible_records":len(records),"mapped_reference_groups":len(groups),"omitted_records":omitted,"boundary_source":GM}
(ROOT/"regional-portfolio.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
report={"version":"V1.7","pages":len(list(ROOT.rglob("*.html"))),"references_checked":count,"missing":len(missing),"country_counts":{c["name"]:c["count"] for c in countries},"mapped_records":len(records),"mapped_reference_groups":len(groups),"unresolved_records":len(omitted),"social_links_active":sum(bool(x) for x in social.values()),"boundary_source":GM}
Path(sys.argv[2] if len(sys.argv)>2 else "v17-verification.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
