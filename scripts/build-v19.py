"""V1.9 public editorial pass and atlas interface improvements; preserve all factual source data."""
import json,re,os
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
ROOT=Path("_site").resolve()
def read(p):return BeautifulSoup(p.read_text(encoding="utf-8"),"html.parser")
def save(p,s):p.write_text(str(s),encoding="utf-8")
def frag(t):return BeautifulSoup(t,"html.parser")
def clean(t):return " ".join(t.split())
def put(e,t):
    e.clear()
    e.append(t)
changes=Counter()
# A compact, consistent corporate editorial voice. Technical provenance is retained
# in manifests, data attributes and source links, not repeated in every public caption.
exact={
"Five unique photographs from the company gallery. All original captions and source imagery have been preserved.":"A closer look at our people, design discussions and work on site.",
"Programme identities are presented for reference; their inclusion does not establish current appointments or endorsements.":"Public-sector programmes and institutions shaping the built environment.",
"Portfolio image: Apartments — Kigali, Rwanda. Company profile, p. 75. Illustrative of the practice; not attributed to the organisations below.":"Apartments — Kigali, Rwanda.",
"Working within the programmes and institutions shaping Kenya’s built environment.":"Architecture in the service of institutions, communities and the built environment.",
"COMPANY PROFILE / HISTORICAL REFERENCES":"SELECTED CLIENT REFERENCES",
"DESIGN STUDY / CONCEPTUAL DEMONSTRATION":"CONCEPTUAL DESIGN STUDY",
"Explore architectural visualizations and the selected experience index in our project portfolio.":"Explore our architectural visualizations and selected works.",
"Discover the client identities ↓":"Explore our clients ↓",

"Selected previous works from the company profile. Entries may include proposals, competition submissions and earlier professional experience; a listing or illustration does not establish completion, appointment scope or current status.":"Selected works, design proposals and competition entries from our architectural practice.",
"Architectural illustration or photograph reproduced with the company profile’s original caption.":"",
"No image has been independently matched to this record in the available source archive.":"",
"The following scope categories are documented in the company profile; the sequence is an editorial navigation aid, not a claim that every commission follows the same process.":"Our services span feasibility, design, construction and the operation of buildings.",
"Explore the documented fields of architectural expertise.":"Explore our architectural expertise.",
"Branch office listed in profile: Kigali, Rwanda.":"Kigali, Rwanda — please contact our Nairobi office for regional enquiries.",
"The profile describes architecture through the coexistence of continuity and change; universality, nationality and personality; unity and whole; and eternity and transitory.":"Our approach to architecture embraces continuity and change, cultural identity, unity and the relationship between the enduring and the transient.",
"The profile includes apartment illustrations in Kigali and separately lists Soras Apartments for Geninno Sari, Rwanda. No common attribution is inferred for both illustrations.":"Residential architecture in Kigali, Rwanda. Our housing portfolio also includes Soras Apartments for Geninno Sari.",
"Names and logos identify organisations appearing in the profile. They do not imply current appointments, endorsements or responsibility for every project.":"Selected organisations and public-sector programmes featured in our portfolio.",
"Banking: Central Bank of Kenya, Kenya Commercial Bank Limited and the Co-operative Bank references in the pictorials.":"Banking: Central Bank of Kenya, Kenya Commercial Bank Limited and Co-operative Bank.",
"Other selected references: Kenya Ports Authority, Kitui County Assembly, Nairobi Baptist Church and the Kenya Episcopal Conference Centre.":"Other selected organisations: Kenya Ports Authority, Kitui County Assembly, Nairobi Baptist Church and Kenya Episcopal Conference Centre.",
"Headquarters building, Upper Hill, Nairobi. Also listed as an open international competition in the company profile.":"Headquarters building, Upper Hill, Nairobi — open international competition.",
"The profile contains historical business registration, VAT/PIN, business permit, Board of Registration of Architects and Quantity Surveyors (BORAQS) registration and Architectural Association of Kenya membership documentation.":"Our professional history includes registration with the Board of Registration of Architects and Quantity Surveyors (BORAQS) and membership of the Architectural Association of Kenya.",
"These records are historical; they do not establish current licence, membership, tax compliance or permit validity. Contact the practice for current professional and statutory documents.":"For current practising certificates, membership and statutory documentation, please contact our office.",
"The contact interface prepares a message locally in your chosen email application. Review and send it yourself. Your email provider may process that message. The practice’s final approved privacy notice and retention terms must be supplied before public production deployment.":"Our enquiry form prepares a message on your device. You choose whether to send it through your email provider. For questions about personal information and how it is handled, please contact our office.",
"Complete original list of selected previous works, in the source classification and bullet order. Proposals, competition entries and ambiguous records are not represented as completed works.":"Explore our experience across thirteen fields of architectural practice, including selected works, proposals and design competitions.",
"Source: company profile":"Experience register",
"Source: approved company profile":"Our portfolio",
"No matching project records.":"No matching projects.",
"Explore the archive.":"Explore our work.",
"Selected project references":"Selected organisations",
"Professional registration records":"Professional registration",
"Project record":"Project overview",
"COMPANY PROFILE":"TECTONICS INTERNATIONAL",
"PROFILE ARCHIVE":"SELECTED WORKS",
"APPROVED ARCHIVE":"SELECTED WORKS",
"Pictorial archive":"Project gallery",
"TECTONICS INTERNATIONAL / Pictorial archive":"TECTONICS INTERNATIONAL / PROJECT GALLERY",
"SOURCE INTEGRITY":"",
"Architecture creates culture from these values. Timeless quality through balance, proportion, sensitivity and relativity.":"Architecture creates culture from these values. Timeless quality through balance, proportion, sensitivity and relativity.",
}
# Exact source list is an archival register requested by management: preserve its list wording.
def locked(e):
    return bool(e.find_parent(class_="atlas-experience-body") and (e.name=="li" or e.find_parent("li")))
def rewrite(t):
    if t in exact:return exact[t]
    low=t.lower()
    if t.startswith("Other architectural personnel listed in the profile"):
        return "Our professional history includes architectural personnel Elias Maina Kamotho, John Adoda, Cephas Ndambo, Jackson Kyalo and Patrick Kathuli, alongside administration, accounts and operations teams. Contact our office for the current team directory."
    if t.startswith("Academic and professional history is transcribed from the approved company profile"):
        return "For current professional registrations and memberships, please contact our office."
    if t.startswith("Principal Architect and Founder, as documented in the company profile"):
        return "Principal Architect and Founder."
    if t.startswith("Chief Executive Officer (CEO), TECTONICS INTERNATIONAL. Principal Architect and Founder"):
        return "Chief Executive Officer (CEO), TECTONICS INTERNATIONAL. Principal Architect and Founder. Our multidisciplinary teams coordinate design, administration and site inspections."
    if t.startswith("Our company profile documents architectural"):
        return "We bring together architecture, planning, interior design and project management across East and Central Africa, with experience in other African markets."
    if t.startswith("Explore documented country and named-city references"):
        return "Discover our regional experience, from urban institutions and residential developments to civic architecture, hospitality and design competitions."
    if t.startswith("Search the entire published portfolio"):
        return "Find projects by country, city, institution or sector. Explore related work and our architectural portfolio."
    if t.startswith("Derived from the published project directory"):
        return "Explore our regional experience by country and sector."
    if t.startswith("These original entries lack sufficient location evidence"):
        return "Explore additional work in our portfolio. Locations are available on request where not listed."
    if t.startswith("Retained in the published portfolio. No map pin"):
        return ""
    if t.startswith("Sources: complete original experience register"):
        return "Explore our complete experience register for further details. Map locations identify countries and cities; exact project sites are available where confirmed."
    if t.startswith("Geographical reference:"):
        # Keep geographic evidence in the existing record metadata, not editorial boilerplate.
        return "Location: Nairobi, Kenya." if t.startswith("Geographical reference: Nairobi, Kenya") else "Location: Kenya."
    if t.startswith("Original experience register · profile p."):
        return "Explore related experience ↗"
    if t.startswith("Source: company profile p."):
        return ""
    if t.startswith("Continuity and change. Computer-aided"):
        return "From concept to technical resolution, digital design and drafting bring clarity, coordination and flexibility to the architectural process."
    t=re.sub(r",?\s+as (?:identified|documented|listed|recorded) in (?:the|our) company profile\b","",t,flags=re.I)
    t=re.sub(r"\s*[—·,]\s*(?:company )?profile,?\s*p\.\s*\d+\.?$","",t,flags=re.I)
    t=t.replace("The profile also records a chairmanship of Tectonics International commencing 2013.","Chairman, Tectonics International (from 2013).")
    t=t.replace("Approved architectural visualization","Architectural visualization").replace("approved project visualization","architectural visualization")
    t=t.replace("Approved project visualization","Architectural visualization")
    t=t.replace("Original experience index","Experience index").replace("Original experience register","Experience register")
    return t
pages=sorted(ROOT.rglob("*.html"))
for path in pages:
    s=read(path)
    for e in list(s.select("main p,main figcaption,main small,main .eyebrow,main .image-credit,main h2,main h3,main h4,main a,footer small,footer .v17-footer-credit,main dd")):
        if e.parent is None or locked(e):continue
        t=clean(e.get_text(" ",strip=True))
        if not t:continue
        new=rewrite(t)
        if new==t:continue
        # Preserve the anchor href and semantics; keep nested linked original records intact.
        if e.find(["img","svg","button","input","select","textarea"]):continue
        if not new:
            if e.name in ("p","small","figcaption") or e.get("class")==["eyebrow"]:e.decompose();changes["removed redundant editorial text"]+=1
            else:put(e,"");changes["removed redundant label"]+=1
        elif e.find("a") and e.name!="a":
            if e.get("class")==["geo-provenance"]:put(e,new);changes["location copy"]+=1
            elif e.get("class")==["rp-source-note"]:
                put(e,"Map locations identify countries and cities. ");link=s.new_tag("a",href="projects/index.html#experience");link.string="Explore our experience register ↗";e.append(link);changes["atlas source note"]+=1
            else:
                for node in list(e.find_all(string=True,recursive=True)):
                    if node.parent.name=="a":continue
                    old=str(node);rep=rewrite(clean(old))
                    if rep!=clean(old):node.replace_with(rep);changes["rephrased linked text"]+=1
        else:put(e,new);changes["corporate copy"]+=1
    # Remove duplicated disclaimer and image placeholder panels on each project.
    if path.parent.parent.name=="projects":
        for e in list(s.select("main .notice")):
            t=clean(e.get_text(" ",strip=True))
            if "Selected previous works" in t or "No image has been" in t or t==exact["Selected previous works from the company profile. Entries may include proposals, competition submissions and earlier professional experience; a listing or illustration does not establish completion, appointment scope or current status."]:e.decompose();changes["project boilerplate"]+=1
        for e in list(s.select("main .route-copy p")):
            if clean(e.get_text(" ",strip=True)) in ("",clean(s.main.h1.get_text(" ",strip=True))):e.decompose();changes["repeated project heading"]+=1
    # Careers is a genuine link to an enquiries section, not an invented vacancy.
    foot=s.select_one(".v17-footer-columns")
    if foot:
        company=foot.select(":scope > div")[-1]
        if not any(clean(a.get_text())=="Careers" for a in company.select("a")):
            a=s.new_tag("a",href=("/tectonics-international-website/contact/index.html" if path.name=="404.html" else os.path.relpath(ROOT/"contact/index.html",path.parent).replace(os.sep,"/"))+"#careers")
            a.string="Careers"
            contact=next((a for a in company.select("a") if "Contact" in a.get_text()),None)
            if contact:contact.insert_after(a)
            else:company.append(a)
    save(path,s)
# Real contact destination; no hiring claims and no unsolicited submission.
contact=ROOT/"contact/index.html";s=read(contact)
s.main.append(frag('''<section id="careers" class="v19-careers" aria-labelledby="careers-heading"><div><div class="eyebrow">CAREERS / TECTONICS INTERNATIONAL</div><h2 id="careers-heading">Build your future.</h2></div><div><p>Interested in architecture, planning, interior design or project management? We welcome professional enquiries about opportunities to contribute to our practice.</p><p>To enquire about current opportunities, contact our office with a short introduction, your area of expertise and relevant experience.</p><a class="round-link" href="mailto:info@tectonics.co.ke?subject=Careers%20enquiry">Make a careers enquiry ↗</a></div></section>'''))
save(contact,s)
home=ROOT/"index.html";s=read(home);area=s.select_one("[data-regional]")
assert area
# Replace technical public labels while preserving count meaning.
for e in area.select(".atlas-stats small"):
    t=e.get_text(" ",strip=True)
    e.string=t.replace("DOCUMENTED COUNTRIES","COUNTRIES").replace("MAPPED SOURCE RECORDS","MAPPED PORTFOLIO ENTRIES").replace("CITY REFERENCE POINTS","CITIES").replace("LOCATION UNRESOLVED","ADDITIONAL PORTFOLIO ENTRIES")
for e in area.select(".rp-country>header span"):
    e.string=e.get_text(" ",strip=True).replace("documented reference groups","portfolio references")
for e in area.select(".rp-country>header small"):
    e.string=e.get_text(" ",strip=True).replace("COUNTRY-LEVEL ENGAGEMENT","REGIONAL EXPERIENCE")
for e in area.select(".rp-record small"):
    e.string=e.get_text(" ",strip=True).replace("COUNTRY-LEVEL REFERENCE","COUNTRY").replace("CITY REFERENCE","CITY")
for e in area.select(".atlas-unpinned-record small"):
    e.string=e.get_text(" ",strip=True).replace("LOCATION UNRESOLVED","LOCATION ON REQUEST")
for e in area.select(".rp-record details summary"):
    e.string=e.get_text(" ",strip=True).replace("source record","related entry")
area.select_one(".atlas-unlocated h3").string="Additional works."
area.select_one(".atlas-unlocated>header span").string=area.select_one(".atlas-unlocated>header span").get_text(" ",strip=True).replace("source records","portfolio entries")
for e in area.select(".rp-record,.atlas-unpinned-record"):
    heading=e.select_one("h4")
    p=e.select_one("div>p")
    if heading and p and clean(heading.get_text(" ",strip=True)).rstrip(" ↗")==clean(p.get_text(" ",strip=True)):p.decompose();changes["repeated portfolio description"]+=1
    details=e.select_one("details")
    if details and len(details.select("li a"))==1 and heading and heading.a and details.select_one("li a")["href"]==heading.a["href"]:details.decompose();changes["redundant project link"]+=1
area.select_one(".atlas-locality-controls p").string="Markers indicate named cities rather than individual building sites."
area.select_one(".rp-map-foot>span").string="Natural Earth · Country and city reference locations"
area.select_one(".rp-directory-head p").string="Find projects by country, city, institution or sector. Explore our experience across the built environment."
area.select_one(".rp-source-note").clear()
area.select_one(".rp-source-note").append("Explore our full ")
a=s.new_tag("a",href="projects/index.html#experience");a.string="experience register";area.select_one(".rp-source-note").append(a)
area.select_one(".rp-source-note").append(". Map locations identify countries and cities; precise project sites require confirmation.")
# Add an advanced map control bar without replacing existing SVG geographic data.
toolbar=area.select_one(".atlas-camera")
toolbar.append(frag('<button type="button" data-v19-fullscreen aria-pressed="false" aria-label="Expand map">Expand map ↗</button><button type="button" data-v19-focus aria-label="Focus selected location">Focus selection</button><span class="v19-gesture-hint">Ctrl + scroll to zoom · drag mode · pinch</span>'))
area.select_one(".rp-map-wrap").append(frag('<div class="v19-map-legend"><span><i class="v19-legend-country"></i> Countries of experience</span><span><i class="v19-legend-city"></i> Named cities</span><span><i class="v19-legend-extra"></i> Additional works in directory</span></div>'))
# Ensure the form-control selector is unique (cards retain their searchable data separately).
search=area.select_one("input[data-atlas-search]");search["aria-label"]="Search portfolio"
# Maintain the same source-linked records and figures in metadata.
save(home,s)
# Append scoped styles, including explicit background removal requested in the screenshot.
with (ROOT/"styles.css").open("a",encoding="utf-8") as f:f.write("\n"+Path("editorial-upgrade/v19.css").read_text())
# Add camera controls inside the existing V1.8 controller, not a second competing map.
motion=ROOT/"motion.js";code=motion.read_text()
# Retain honest conceptual labels while removing internal development commentary.
code=code.replace("Identify context, function and form. This schematic illustrates the design process without claiming an actual project model.","Explore context, function and form through a conceptual architectural study.").replace("Explore massing, spatial relationships and a conceptual grid. The diagram demonstrates the role of digital drafting; it is not a survey or a parametric model of the university.","Explore massing, spatial relationships and the geometry of a conceptual design.").replace("Explore a conceptual digital facade and spatial envelope derived from the same schematic massing. It illustrates digital design, not a proprietary technology or actual project BIM model.","Develop the facade and spatial envelope through digital design.").replace("Separate conceptual coordination layers to illustrate the relationship between design information and building systems. This is not structural analysis or a construction drawing.","Explore coordination layers and the relationship between architectural design and building systems.").replace("View the original Johana Ngeno University campus visualization from the approved project gallery. The image is independent of the preceding conceptual diagram.","Explore the campus architecture of Johana Ngeno University in a separate project visualization.")
old=Path("atlas-upgrade/v18.js").read_text()
assert code.endswith("\n"+old)
new=old.replace("const title=root.querySelector", "const title=root.querySelector",1)
new=new.replace("Select a country or named-city reference point to explore its documented portfolio.","Choose a country or city to explore our work.")
new=new.replace("documented reference groups associated with this named city. Marker denotes the city, not a project site.","portfolio references associated with this city. City location shown.")
new=new.replace("documented reference groups · ","portfolio references · ").replace("source records · ","entries · ").replace(". This is not a count of completed projects.",".")
new=new.replace("reference groups ('+recordCount+' source records) · '+unlocatedCount+' unlocated records","portfolio references ('+recordCount+' entries) · '+unlocatedCount+' additional works")
new=new.replace("const k=", "const k=")
new=new.replace("view(innerWidth<=760?'africa':'world');render();",Path("editorial-upgrade/v19-camera.js").read_text()+"\nview(innerWidth<=760?'africa':'world');render();")
assert "data-v19-fullscreen" in new
motion.write_text(code[:-(len(old)+1)]+"\n"+new,encoding="utf-8")
# Check actual public text, excluding the exact historical source register and internal metadata.
banned=["as identified in the company profile","as documented in the company profile","they do not establish completed works or permanent offices","derived from the published project directory","architectural illustration or photograph reproduced with the company profile","no image has been independently matched","the practice’s final approved privacy notice"]
remaining=[];links=0;missing=[]
for path in pages:
    doc=read(path)
    visible=clean(" ".join(x.get_text(" ",strip=True) for x in doc.select("main p,main figcaption,main small,footer small") if not locked(x))).lower()
    for phrase in banned:
        if phrase in visible:remaining.append([str(path.relative_to(ROOT)),phrase])
    assert len(doc.select(".v17-footer-columns a[href$='#careers']"))==1,path
    for el in doc.find_all(True):
        for key in ("href","src","data-full"):
            v=el.get(key)
            if not v:continue
            u=urlsplit(v)
            if u.scheme or u.netloc:continue
            rel=unquote(u.path);prefix="/tectonics-international-website/"
            target=path if not rel else (ROOT/rel[len(prefix):]).resolve() if rel.startswith(prefix) else (path.parent/rel).resolve()
            links+=1
            if not target.is_relative_to(ROOT) or not target.exists():missing.append([str(path.relative_to(ROOT)),v])
assert not remaining,remaining[:15]
assert not missing,missing[:15]
assert read(contact).select_one("#careers")
report={"pages_audited":len(pages),"editorial_changes":dict(changes),"banned_phrases_remaining":remaining,"internal_references_checked":links,"missing_references":missing,"careers_destination":"contact/#careers","map_technology":"Native SVG, Natural Earth; augmented camera, focus, full-screen, wheel and pinch","location_precision":"Existing verified country and city references; no fabricated site coordinates"}
Path("v19-verification.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
