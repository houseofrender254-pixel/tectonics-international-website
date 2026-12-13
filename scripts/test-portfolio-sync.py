"""Isolated synchronization fixture; never publish the synthetic changes."""
import json,shutil,subprocess,sys
from pathlib import Path
from bs4 import BeautifulSoup
root=Path("_site").resolve()
fixture=Path("_site_sync_fixture").resolve()
assert not fixture.exists()
shutil.copytree(root,fixture)
p=fixture/"projects/index.html";s=BeautifulSoup(p.read_text(),"html.parser")
card=next(a for a in s.select("main .directory .work-card") if "bugala-study-centre-uganda-" in a["href"])
card["data-publication-status"]="draft"
p.write_text(str(s),encoding="utf-8")
# Rename one record and reclassify it in the actual portfolio, not the map.
card=next(a for a in s.select("main .directory .work-card") if "/kigali-apartments/" in a["href"])
card["data-category"]="QA SYNTHETIC CATEGORY — NOT FOR PUBLICATION"
p.write_text(str(s),encoding="utf-8")
q=(p.parent/card["href"]).resolve();assert q.is_relative_to(fixture)
doc=BeautifulSoup(q.read_text(),"html.parser")
doc.main.h1.string="QA SYNTHETIC RENAME — Kigali, Rwanda"
q.write_text(str(doc),encoding="utf-8")
try:
    subprocess.run([sys.executable,"scripts/build-v17.py",str(fixture),"v17-sync-build.json"],check=True)
    data=json.loads((fixture/"regional-portfolio.json").read_text())
    assert "UGA" not in [c["code"] for c in data["countries"]]
    found=[r for c in data["countries"] for g in c["groups"] for r in g["records"] if r["id"]=="kigali-apartments"]
    assert len(found)==1 and found[0]["title"].startswith("QA SYNTHETIC RENAME") and found[0]["category"].startswith("QA SYNTHETIC CATEGORY")
    report={"pass":True,"excluded_country":"UGA","rename_propagated":True,"category_propagated":True,"test_scope":"Isolated copy of assembled portfolio; never published"}
    Path("v17-sync-verification.json").write_text(json.dumps(report,indent=2))
finally:
    shutil.rmtree(fixture)
