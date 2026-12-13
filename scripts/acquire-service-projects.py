"""Acquire only the exact project galleries from the previously approved reference website."""
import runpy,hashlib,json,io,re
from urllib.parse import urljoin,urlsplit
from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image
fetch=runpy.run_path("scripts/fetch-client-logos.py")["fetch"]
base="https://tectonics-international.netlify.app/"
# Discover the exact original project hrefs instead of guessing asset filenames.
pages=[base,base+"projects/"]
found={}
for page in pages:
    try:
        raw,url=fetch(page,8*1024*1024)
    except Exception:continue
    doc=BeautifulSoup(raw,"html.parser")
    for a in doc.select("a[href]"):
        target=urljoin(url,a["href"])
        if "/project/" not in urlsplit(target).path:continue
        hint=(a.get_text(" ",strip=True)+" "+target).lower()
        if "university" in hint or "johana" in hint:found.setdefault("university",target)
        if re.search(r"emur+ua|dikir",hint):found.setdefault("emurua",target)
found["university"]=base+"project/university/"
assert "emurua" in found,found
out=Path("_site/assets/service-projects");out.mkdir(exist_ok=True,parents=True)
manifest={}
for key,page in found.items():
    raw,url=fetch(page,8*1024*1024)
    doc=BeautifulSoup(raw,"html.parser")
    title=doc.find("h1").get_text(" ",strip=True)
    assert ("university" in title.lower() if key=="university" else re.search(r"emur+ua|dikir",title.lower())),title
    items=doc.select(".project-collection .gallery-grid button.gallery-item")
    assert len(items)>=4,(key,len(items))
    records=[]
    for n,item in enumerate(items,1):
        im=item.select_one("img");assert im
        href=urljoin(url,im["src"])
        data,actual=fetch(href,40*1024*1024)
        with Image.open(io.BytesIO(data)) as pic:
            w,h=pic.size;fmt=pic.format
            assert w>=600 and h>=400
            pic.verify()
        extension={"WEBP":"webp","JPEG":"jpg","PNG":"png"}[fmt]
        name=f"{key}-{n:02d}.{extension}"
        (out/name).write_bytes(data)
        label=item.select_one("strong")
        records.append({"file":name,"position":n,"label":label.get_text(" ",strip=True) if label else im.get("alt",title),"alt":im.get("alt",title),"width":w,"height":h,"source_url":actual,"sha256":hashlib.sha256(data).hexdigest()})
    manifest[key]={"title":title,"source_page":url,"images":records}
(out/"source.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print(json.dumps(manifest,ensure_ascii=False,indent=2))
