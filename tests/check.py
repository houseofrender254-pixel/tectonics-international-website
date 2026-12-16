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
