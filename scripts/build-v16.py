"""Targeted V1.6 upgrade of the verified V1.5 assembled website."""
import json,hashlib,shutil,sys,re
from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
root=Path("_site").resolve()
src=Path("assets/architecture-motion")
m=json.loads((src/"source-manifest.json").read_text())
assert m["position"]==3 and m["total"]==9 and m["sequence"][2]=="/assets/university-4.webp"
raw=(src/"university-4.webp").read_bytes();assert hashlib.sha256(raw).hexdigest()==m["sha256"]
out=root/"assets/architecture-motion";out.mkdir(parents=True,exist_ok=True)
shutil.copy2(src/"university-4.webp",out/"university-4.webp")
shutil.copy2(src/"source-manifest.json",out/"source-manifest.json")
def parse(p):return BeautifulSoup(p.read_text(encoding="utf-8"),"html.parser")
def fragment(s):return BeautifulSoup(s,"html.parser")
def save(p,s):p.write_text(str(s),encoding="utf-8")
full="Arch. Gideon Mutemi Mulyungi, CBS"
role="Chief Executive Officer (CEO), TECTONICS INTERNATIONAL"
credentials="B.Arch. (Hons), MBA; Honorary Doctorate in Organisational Leadership; Fellow, Architectural Association of Kenya (elected 2009)."
p=root/"index.html";s=parse(p)
ph=s.select_one("#chapter-03")
durable=next(x for x in ph.select(".kinetic-line") if x.get_text(strip=True)=="Durable.")
durable["class"].append("v16-durable")
statement=ph.select_one(".panel-end p")
assert statement.get_text(strip=True)=="Architecture creates culture from these values. Timeless quality through balance, proportion, sensitivity and relativity."
statement["class"]=["v16-philosophy-statement"]
motion=s.select_one("#chapter-04");im=motion.select_one(".hero-media img")
im["src"]="assets/architecture-motion/university-4.webp";im["alt"]=m["alt"];im["width"]=str(m["width"]);im["height"]=str(m["height"])
motion.select_one(".image-credit").string="Johana Ngeno University — Campus architecture. Image 03 / 09, architectural visualization."
innovation=s.select_one("#chapter-06")
assert innovation.select_one(".lab")
innovation.select_one(".editorial-split").replace_with(fragment(Path("glass-upgrade/intelligence.html").read_text(encoding="utf-8")))
people=s.select_one("#chapter-07")
people.select_one(".lead").string=full
ps=people.select_one(".lead").find_next_sibling("p")
ps.string=role+". Principal Architect and Founder, as identified in the company profile. The practice assembles multidisciplinary design teams to coordinate design, administration and site inspections."
ps.insert_after(fragment('<p class="v16-credentials">'+credentials+'</p>'))
people.select_one(".lead").parent["class"]=["v16-executive"]
save(p,s)
# Preserve source-derived leadership history and clearly identify current appointment as instructed.
p=root/"practice/index.html";s=parse(p)
person=next(x for x in s.select("main p") if x.get_text(strip=True).startswith("The company profile identifies Gideon"))
person.replace_with(fragment('''<section class="v16-leadership" aria-labelledby="v16-executive-name"><div class="eyebrow">EXECUTIVE LEADERSHIP / COMPANY PROFILE</div><h3 id="v16-executive-name">Arch. Gideon Mutemi Mulyungi, CBS</h3><p class="v16-role">Chief Executive Officer (CEO), TECTONICS INTERNATIONAL</p><p>Principal Architect and Founder, as documented in the company profile.</p><dl class="v16-credential-grid"><div><dt>Academic qualifications</dt><dd>Bachelor of Architecture (Hons), 1988–1993; Master of Business Administration, 1993; Honorary Doctorate in Organisational Leadership, 2010.</dd></div><div><dt>Professional qualifications and memberships</dt><dd>Kenya BORAQS architectural registration A804 (1997); Tanzania architectural registration AJ47, 373, 10/03 (2004); Corporate Member, Architectural Association of Kenya (1994, membership 1759); Corporate Member, Architects Association of the United Republic of Tanzania (2008); Fellow, Architectural Association of Kenya (elected 2009); NEMA Environmental Impact Assessment Expert registration (2012).</dd></div><div><dt>Professional and public leadership</dt><dd>Founder / Managing Director, Tectonics International (2007–2008); Works Secretary, Ministry of Public Works (2008–2012); Permanent Secretary, Ministry of Public Works (2012–2013); Chairman, Architectural Association of Kenya (2007–2009); Chairman, BORAQS (2009–2012); President, East African Institute of Architects (2008–2009); Vice President, African Union of Architects (elected 2011); alternate International Union of Architects Council member (elected 2008); Chairman, Architects Chapter, AAK (2005–2007); Director, KIRDI (2010–2012). The profile also records a chairmanship of Tectonics International commencing 2013.</dd></div><div><dt>National honours</dt><dd>Chief of the Order of the Burning Spear (CBS), awarded 12 December 2012; Elder of the Order of the Burning Spear (EBS), awarded 12 December 2010.</dd></div></dl><p class="notice">Academic and professional history is transcribed from the approved company profile, section 4.10. The CEO designation reflects the latest supplied management instruction. Historical registrations and memberships do not establish current licence validity.</p></section>'''))
save(p,s)
# Use the existing primary navigation destinations. Resolve page grouping for active state.
for p in root.rglob("*.html"):
    s=parse(p);header=s.select_one(".topbar");assert header
    header["class"].append("v16-glass-nav")
    rel=p.relative_to(root).as_posix()
    section=rel.split("/")[0]
    for a in header.select("#navigation .navlink"):
        a.attrs.pop("aria-current",None)
        path=urlsplit(a["href"]).path
        target=(p.parent/path).resolve()
        if rel!="index.html" and target.is_relative_to(root) and target.relative_to(root).parts[0]==section:
            a["aria-current"]="page" if target==p else "location"
    toggle=header.select_one(".motion-toggle")
    toggle["aria-label"]="Reduce optional cinematic motion"
    menu=header.select_one(".menu");menu["aria-label"]="Toggle navigation menu"
    save(p,s)
for file,extra in [("styles.css","v16.css"),("motion.js","v16.js")]:
    with (root/file).open("a",encoding="utf-8") as f:f.write("\n"+Path("glass-upgrade",extra).read_text(encoding="utf-8"))
# Existing lab script was written to support its prior component; keep its null guards.
assert len(list(root.rglob("*.html")))==122
missing=[];count=0
for p in root.rglob("*.html"):
    s=parse(p)
    for e in s.find_all(True):
        for key in ("src","href","data-full"):
            value=e.get(key)
            if not value:continue
            u=urlsplit(value)
            if u.scheme or u.netloc or not u.path:continue
            path=unquote(u.path);prefix="/tectonics-international-website/"
            target=(root/path[len(prefix):]).resolve() if path.startswith(prefix) else (p.parent/path).resolve()
            count+=1
            if not target.is_relative_to(root) or not target.exists():missing.append((str(p.relative_to(root)),value))
assert not missing,missing[:20]
report={"version":"V1.6","pages":122,"references_checked":count,"missing":len(missing),"university_image":m,"leadership":{"name":full,"role":role,"source":"Approved TECTONICS INTERNATIONAL PROFILE - REVISED.pdf, section 4.10; CEO designation supplied by management","historical_credentials":True,"portrait":"Not added: no verified individual portrait identified"}}
Path("v16-verification.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
print(json.dumps(report,indent=2))
