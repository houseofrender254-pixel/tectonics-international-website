"""Replace Chapter 06 only. Preserve the complete V1.9 website."""
import json, re, shutil, subprocess, hashlib
from pathlib import Path
from bs4 import BeautifulSoup
root=Path("_site").resolve()
source=Path("material-study")
dest=root/"assets/design-study";dest.mkdir(exist_ok=True,parents=True)
vendor=dest/"vendor";vendor.mkdir(exist_ok=True)
# Pinned, MIT-licensed renderer. No remote runtime scripts or service account.
subprocess.run(["npm","install","--prefix",".v20-deps","--no-package-lock","--ignore-scripts","--no-audit","--no-fund","three@0.170.0"],check=True)
pkg=Path(".v20-deps/node_modules/three")
assert json.loads((pkg/"package.json").read_text())["version"]=="0.170.0"
for p in (pkg/"build").glob("*.js"):shutil.copy2(p,vendor/p.name)
for relative in ("examples/jsm/controls/OrbitControls.js","examples/jsm/environments/RoomEnvironment.js"):
    p=pkg/relative
    code=p.read_text()
    code=re.sub(r"from\s+(['\"])three\1","from './three.module.js'",code)
    (vendor/p.name).write_text(code,encoding="utf-8")
shutil.copy2(pkg/"LICENSE",vendor/"LICENSE")
shutil.copy2(source/"model.js",dest/"model.js")
p=root/"index.html";s=BeautifulSoup(p.read_text(encoding="utf-8"),"html.parser")
old=s.select_one("#chapter-06 .v16-lab");assert old
old.replace_with(BeautifulSoup((source/"section.html").read_text(encoding="utf-8"),"html.parser"))
assert s.select_one("#chapter-06 [data-design-lab]") and not s.select_one("#chapter-06 .v16-diagram")
p.write_text(str(s),encoding="utf-8")
motion=root/"motion.js";code=motion.read_text()
start=code.index("const lab=document.querySelector('[data-design-lab]');if(!lab)return;")
end=code.index("show(0)})();",start)+len("show(0)})();")
# Remove only the old schematic controller; retain the global nav and all other interactions.
code=code[:start]+"})();"+code[end:]
motion.write_text(code+"\n"+(source/"viewer.js").read_text(),encoding="utf-8")
with (root/"styles.css").open("a",encoding="utf-8") as f:f.write("\n"+(source/"study.css").read_text())
assert len(list(root.rglob("*.html")))==122
(dest/"source.json").write_text(json.dumps({"model":"Original illustrative architectural courtyard study","renderer":"Three.js 0.170.0, MIT","model_sha256":hashlib.sha256((dest/"model.js").read_bytes()).hexdigest(),"vendor_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in vendor.iterdir()},"materials":"Original procedural surface maps and physically based shading","stages":5,"source_project":"None; a conceptual demonstration, not an actual commission","portfolio_photo":"Existing original university visualization, shown separately"},indent=2))
