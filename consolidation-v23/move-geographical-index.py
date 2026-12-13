"""V2.3.1: move the geographical portfolio directory out of the atlas, retaining the exact records."""
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlsplit,unquote
import copy,json,hashlib,os,xml.etree.ElementTree as ET
ROOT=Path("_site").resolve()
BASE="https://houseofrender254-pixel.github.io/tectonics-international-website/"
PREFIX="/tectonics-international-website/"
def read(p):return BeautifulSoup(p.read_text(encoding="utf-8"),"html.parser")
def save(p,s):p.parent.mkdir(exist_ok=True,parents=True);p.write_text(str(s),encoding="utf-8")
def frag(v):return BeautifulSoup(v,"html.parser")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
atlas=ROOT/"atlas/index.html";target=ROOT/"geographical-index/index.html"
s=read(atlas);root=s.select_one("[data-regional]");directory=root.select_one(".rp-directory")
assert directory and directory.select_one(".rp-directory-head .rp-eyebrow").get_text(strip=True)=="PORTFOLIO / GEOGRAPHICAL INDEX"
assert not target.exists()
old_pages={p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.html")}
assert len(old_pages)==127
data_hashes={name:sha(ROOT/name) for name in ("portfolio.json","regional-portfolio.json")}
geo=json.loads((ROOT/"regional-portfolio.json").read_text())
def fingerprint(d):
    return [(x.get("data-atlas-group"),x.get("data-atlas-record-count"),x.get("data-atlas-localities"),[(a.get("href"),a.get_text(" ",strip=True)) for a in x.select("a[href]")]) for x in d.select("[data-atlas-group],[data-atlas-unlocated]")]
original=fingerprint(directory)
assert len(original)==geo["mapped_reference_groups"]+len(geo["unlocated_records"])
assert sum(int(x["data-atlas-record-count"]) for x in directory.select("[data-atlas-group]"))==96
assert len(directory.select("[data-atlas-unlocated]"))==10
new=copy.deepcopy(s);nr=new.select_one("[data-regional]");nd=nr.select_one(".rp-directory")
nd.extract();nr.clear();nr.attrs.pop("data-regional",None);nr["data-geographical-index"]="";nr["class"].append("v231-index");nr["aria-labelledby"]="geographical-index-title"
nr.append(frag('''<div class="v231-index-intro"><div class="eyebrow">PORTFOLIO / GEOGRAPHICAL INDEX</div><h1 id="geographical-index-title">Explore our work<br>across borders.</h1><p>Find architectural projects and experience by country, city, institution or sector.</p><a class="round-link" href="../atlas/index.html">Return to the interactive atlas ↗</a></div>'''))
controls=copy.deepcopy(root.select_one(".rp-country-controls"))
controls.insert(0,frag('<button type="button" data-country-select="" aria-pressed="true">All countries</button>'))
nd.select_one(".atlas-search").insert_after(controls)
nd.select_one(".rp-directory-head .rp-eyebrow").string="PROJECT DIRECTORY"
nd.select_one(".rp-directory-head h3").string="Find our work."
nr.append(nd)
assert fingerprint(nd)==original
new.title.string="Geographical Index | TECTONICS INTERNATIONAL"
for tag in new.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]'):tag["content"]="Explore our architectural portfolio by country, city and sector in the Tectonics International Geographical Index."
for tag in new.select('meta[property="og:title"],meta[name="twitter:title"]'):tag["content"]=new.title.string
new.select_one('link[rel="canonical"]')["href"]=BASE+"geographical-index/"
new.select_one('meta[property="og:url"]')["content"]=BASE+"geographical-index/"
save(target,new)

# Atlas retains only its geographic visualization and navigation controls.
city=copy.deepcopy(directory.select_one(".atlas-locality-controls"))
city.select_one("p").string="Explore named city references on the map."
root.select_one(".v21-atlas-side").insert_after(city)
directory.decompose()
for a in root.select('a[href="#regional-directory"],a[href^="#rp-country-"]'):
    if a.get("data-locality-select"):
        a["href"]="../geographical-index/index.html?city="+a["data-locality-select"]
    elif a["href"].startswith("#rp-country-"):
        a["href"]="../geographical-index/index.html?country="+a["href"].split("-")[-1]
    else:a["href"]="../geographical-index/index.html"
    if a.get("class") and "round-link" in a["class"] and not a.find("svg"):
        a.string="Explore geographical index ↗"
root.select_one("[data-atlas-preview-link]").string="View matching projects ↗"
root.append(frag('<div class="v231-atlas-next" id="regional-directory"><div><div class="eyebrow">PORTFOLIO / GEOGRAPHICAL INDEX</div><h2>Discover the projects.</h2><p>Explore the complete geographical portfolio in its dedicated directory.</p></div><a class="round-link" href="../geographical-index/index.html">Open geographical index ↗</a></div>'))
# Remove duplicate ID ambiguity; city/region data remains in map metadata.
save(atlas,s)
# Direct access from all existing footers and the main portfolio.
for p in ROOT.rglob("*.html"):
    doc=read(p);foot=doc.select_one(".v17-footer-glass")
    if not foot:continue
    a=next(x for x in foot.select("a[href]") if x.get_text(" ",strip=True)=="Regional atlas")
    href=PREFIX+"geographical-index/index.html" if p.name=="404.html" else os.path.relpath(target,p.parent).replace(os.sep,"/")
    link=doc.new_tag("a",href=href);link.string="Geographical index";a.insert_after(link)
    if p==ROOT/"projects/index.html":
        doc.select_one(".route-copy").append(frag('<a class="round-link" href="../geographical-index/index.html">Explore geographical index ↗</a>'))
    save(p,doc)
# Modify only the existing atlas controller. Keep all zoom, drag, pan, fullscreen,
# country/city marker handling and camera constraints, but remove directory DOM dependency.
motion=ROOT/"motion.js";code=motion.read_text()
i=code.rfind("const root=document.querySelector('[data-regional]');if(!root)return;")
j=code.index("view('africa');render();\n})();",i)
old=code[i:j+len("view('africa');render();")]
v=old
def replace(a,b):
    global v
    assert a in v,a[:100]
    v=v.replace(a,b)
replace("panels=[...root.querySelectorAll('[data-country-panel]')],","")
replace(",filters=[...root.querySelectorAll('[data-region-filter]')]","")
replace(",status=root.querySelector('[data-regional-status]')","")
replace(",query=root.querySelector('[data-atlas-search]'),precision=root.querySelector('[data-atlas-precision]'),unlocated=root.querySelector('[data-atlas-unlocated-panel]'),unpinned=[...unlocated.querySelectorAll('[data-atlas-unlocated]')]","")
replace("const byCode=new Map(panels.map(p=>[p.dataset.countryPanel,p]));","")
replace("previewLink.href='#regional-directory'","previewLink.href='../geographical-index/index.html'")
replace("previewLink.href='#rp-country-'+code","previewLink.href='../geographical-index/index.html?'+(city?'city='+encodeURIComponent(city):'country='+encodeURIComponent(code))")
start=v.index("function render(){");end=v.index("for(const b of [...choices,...markers])",start)
v=v[:start]+"""function render(){choices.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.countrySelect===selected)));
markers.forEach(a=>{a.classList.toggle('is-selected',a.dataset.countrySelect===selected);a.setAttribute('aria-current',String(a.dataset.countrySelect===selected))});
root.querySelectorAll('[data-map-country]').forEach(p=>p.classList.toggle('is-selected',p.dataset.mapCountry===selected));
cityMarkers.forEach(a=>{a.toggleAttribute('hidden',!!selected&&a.dataset.localityCountry!==selected);a.classList.toggle('is-selected',a.dataset.localitySelect===locality)});
localityInput.value=locality;inspect(selected,locality)}
function select(code){if(!byCountry.has(code))return;selected=code;locality='';render();if(viewMode==='locality')focusCountry(code)}
function selectCity(key){const l=byLocality.get(key);if(!l)return;selected=l.country;locality=l.id;view('locality');render();focusCountry(selected)}
"""+v[end:]
replace("filters.forEach(b=>b.addEventListener('click',()=>{region=b.dataset.regionFilter;selected='';locality='';query.value='';precision.value='';render();fit()}));","")
replace("selected='';region='';locality='';query.value='';precision.value='';cameras.world","selected='';region='';locality='';cameras.world")
start=v.index("root.querySelector('[data-atlas-clear]')");end=v.index("localityInput.addEventListener",start)
v=v[:start]+v[end:]
replace("previewLink.addEventListener('click',e=>{if(selected){e.preventDefault();revealPanel(byCode.get(selected))}});","")
assert not any(x in v for x in ("query.value","precision.value","byCode","revealPanel","filters.forEach","unpinned","[data-atlas-clear]")), "Directory dependency left in map controller"
# Legacy bookmarked country anchors resolve to the same destination.
v+="\nconst legacy=location.hash.match(/^#rp-country-([A-Z]{3})$/);if(legacy&&byCountry.has(legacy[1]))location.replace('../geographical-index/index.html?country='+legacy[1]);else if(location.hash==='#regional-unlocated')location.replace('../geographical-index/index.html?precision=unlocated');"
motion.write_text(code[:i]+v+code[j+len("view('africa');render();"):]+"\n"+Path("consolidation-v23/geographical-index.js").read_text(),encoding="utf-8")
with (ROOT/"styles.css").open("a") as f:f.write("\n"+Path("consolidation-v23/geographical-index.css").read_text())
ns="http://www.sitemaps.org/schemas/sitemap/0.9";ET.register_namespace("",ns)
tree=ET.parse(ROOT/"sitemap.xml");url=ET.SubElement(tree.getroot(),"{"+ns+"}url");ET.SubElement(url,"{"+ns+"}loc").text=BASE+"geographical-index/";tree.write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
assert data_hashes=={name:sha(ROOT/name) for name in data_hashes}
assert fingerprint(read(target).select_one(".rp-directory"))==original
assert not read(atlas).select_one(".rp-directory") and not read(atlas).select_one("[data-atlas-group]")
assert len(list(ROOT.rglob("*.html")))==128
missing=[];count=0
for p in ROOT.rglob("*.html"):
    for e in read(p).find_all(True):
        for k in ("href","src","data-full"):
            u=urlsplit(e.get(k,""))
            if not u.path or u.scheme or u.netloc:continue
            path=unquote(u.path);dest=(ROOT/path[len(PREFIX):] if path.startswith(PREFIX) else p.parent/path).resolve()
            count+=1
            if not dest.is_relative_to(ROOT) or not dest.exists():missing.append((str(p.relative_to(ROOT)),e[k]))
assert not missing,missing[:10]
report={"pages":128,"moved_reference_groups":geo["mapped_reference_groups"],"mapped_records":96,"additional_records":10,"portfolio_records":106,"records_and_project_links_preserved":True,"data_hashes":data_hashes,"internal_references":count,"missing":missing}
Path("v231-verification.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
