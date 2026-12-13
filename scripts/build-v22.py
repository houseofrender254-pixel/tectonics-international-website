"""V2.2: replace the previous concept with a detailed original tower and cinematic camera sequence.
Retain the V2.1 solid atlas, client layout, service imagery and all existing pages.
"""
from pathlib import Path
from bs4 import BeautifulSoup
import hashlib,json,shutil
root=Path("_site")
target=root/"assets/design-study"
shutil.copy2("tower-study/model.js",target/"model.js")
manifest=target/"source.json";data=json.loads(manifest.read_text())
data.update({"model":"Original 16-level planted mixed-use high-rise concept","model_sha256":hashlib.sha256((target/"model.js").read_bytes()).hexdigest(),"revision":"V2.2 tower architectural material study","animation":"Interactive 20-second reversible camera orbit; user-controlled; no reference footage reproduced","materials":"Procedural stone, concrete, timber, metal and reflective transparent glazing","source_project":"Original illustrative building, not a Tectonics commission","reference_direction":"User supplied tower concept illustrations and architectural camera-glide video"})
manifest.write_text(json.dumps(data,indent=2))
p=root/"index.html";s=BeautifulSoup(p.read_text(),"html.parser")
lab=s.select_one("#chapter-06 .v21-study");assert lab
lab["class"].append("tower-v22")
lab.select_one(".v21-explorer-intro h3").string="Architecture in motion."
lab.select_one(".v21-explorer-intro p").string="Explore an urban tower through form, material, landscape and coordinated construction layers. Move around the building or experience a cinematic architectural study."
lab.select_one(".v20-viewer-header>div").clear()
lab.select_one(".v20-viewer-header>div").append(BeautifulSoup('<span class="v20-dot"></span> VERTICAL ARCHITECTURE / STUDY 01',"html.parser"))
lab.select_one("[data-study-poster]")["alt"]="Original planted high-rise with glazed facades, stone panels, rooftop gardens and urban podium"
lab.select_one("[data-study-launch]").clear()
lab.select_one("[data-study-launch]").append(BeautifulSoup('Explore interactive tower <span aria-hidden="true">↗</span>',"html.parser"))
lab.select_one(".v20-caption").string="An original conceptual study of vertical architecture."
lab.select_one(".v20-view-label small").string="Urban tower / material study"
lab.select_one(".v20-tools").append(BeautifulSoup('<button type="button" class="v22-cinema" data-tower-cinema aria-pressed="false">▶ Play cinematic orbit</button>',"html.parser"))
lab.select_one(".v20-viewport").append(BeautifulSoup('<div class="v22-drawing-overlay" aria-hidden="true"><span>AXONOMETRIC / A–01</span><span>FORM · ENVELOPE · STRUCTURE</span><i></i></div>',"html.parser"))
lab.select_one(".v20-view-help").string="Choose a stage, explore the live model or play a cinematic camera sequence."
lab.select_one(".v20-portfolio img")["loading"]="lazy"
p.write_text(str(s),encoding="utf-8")
motion=root/"motion.js";js=motion.read_text()
changes={
"Consider how building volumes, landscape and arrival establish the character of a shared courtyard.":"Consider how a vertical building meets its urban context, balancing podium, tower proportions and landscaped public space.",
"Explore floor plates, structural bays, circulation and the relationships between interior and exterior space.":"Explore the structural core, perimeter columns, solid floor plates and vertical organization of the tower.",
"Study how glazing, stone, metal frames and timber shading define the architectural envelope.":"Explore the relationship between reflective curtain walls, articulated stone surfaces, bronze fins and planted terraces.",
"Separate the building layers to explore the relationship between floor systems, facade components and building services.":"Separate floor plates, facade systems and building services to understand their spatial relationships.",
"Bring the building envelope, roof systems and landscape together in a resolved architectural concept.":"Experience a resolved tower with detailed glazing, furnished interiors, green terraces, a roof garden and an urban arrival.",
"Stone','Glazing','Timber','Landscape":"Stone','Glazing','Bronze','Landscape",
"Drag to orbit. Pinch or scroll to zoom. Use the controls to explore materials and lighting.":"Drag to orbit, pinch or scroll to zoom, or play the cinematic camera sequence."
}
for a,b in changes.items():js=js.replace(a,b)
# Expose the already initialized viewer to the explicitly activated cinematic control.
needle="study=createStudy(host);"
assert needle in js
js=js.replace(needle,"study=createStudy(host);lab.towerStudy=study;")
js=js.replace("study=null;host.hidden=true;poster.hidden=false;","study=null;lab.towerStudy=null;host.hidden=true;poster.hidden=false;")
js=js.replace("study=null;host.replaceChildren();","study=null;lab.towerStudy=null;host.replaceChildren();")
motion.write_text(js+"\n"+Path("tower-study/interaction.js").read_text())
with (root/"styles.css").open("a") as f:f.write("\n"+Path("tower-study/tower.css").read_text())
assert len(list(root.rglob("*.html")))==122
print("V2.2 source ready: original tower, cinematic orbit and preserved V2.1 refinements")
