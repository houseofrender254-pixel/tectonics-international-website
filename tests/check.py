from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from bs4 import BeautifulSoup
import json
root=Path("site").resolve()
prefix="/tectonics-international-website/"
pages=list(root.rglob("*.html"))
assert len(pages)>=128
errors=[]
refs=0
for p in pages:
    soup=BeautifulSoup(p.read_text(encoding="utf8"),"html.parser")
    for tag in soup.select("[src],[href],[poster],[srcset]"):
        links=[tag.get(k) for k in ["src","href","poster"] if tag.has_attr(k)]
        links.extend(part.strip().split()[0] for part in tag.get("srcset","").split(",") if part.strip())
        for link in links:
            url=urlsplit(urljoin("https://example.org"+prefix+p.relative_to(root).as_posix(),link))
            if url.hostname!="example.org":continue
            target=(root/unquote(url.path.removeprefix(prefix))).resolve()
            if target.is_dir():target=target/"index.html"
            refs+=1
            if not target.is_relative_to(root) or not target.is_file():errors.append((str(p),link))
assert not errors,errors[:10]
for p in root.rglob("*.json"):json.loads(p.read_text(encoding="utf8"))
print(len(pages),"pages,",refs,"local links and resources validated")

places=json.loads((root/'assets/atlas/places.json').read_text())
data=json.loads((root/'portfolio.json').read_text())['records']
mapped={p["id"] for p in data if p.get('country')}
assert len(mapped)==96 and mapped=={i for p in places for i in p['ids']}
for p in data:
    doc=(root/p['url']).read_text(encoding='utf8')
    assert ('?project='+p['id']+'#project-globe' in doc)==(p['id'] in mapped)
    if p.get("image"):assert (root/p["image"]).is_file()
