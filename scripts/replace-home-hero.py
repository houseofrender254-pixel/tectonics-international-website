"""Replace only Chapter 01's image and corresponding image metadata."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image
from bs4 import BeautifulSoup
root=Path("_site").resolve()
src=Path("assets/home-hero")
manifest=json.loads((src/"source.json").read_text())
assert manifest["original_sha256"]=="714ca5bf3fa1af451923adc4dc26a8e4322a081d109bb125ce94866589372c06"
assert hashlib.sha256((src/"approved-aerial-original.png").read_bytes()).hexdigest()==manifest["original_sha256"]
name=manifest["web_asset"]
assert name=="approved-aerial-2048.webp"
assert hashlib.sha256((src/name).read_bytes()).hexdigest()==manifest["web_sha256"]
with Image.open(src/name) as im:
    assert im.size==(2048,1144) and im.format=="WEBP"
dest=root/"assets/home-hero";dest.mkdir(parents=True,exist_ok=True)
shutil.copy2(src/name,dest/name);shutil.copy2(src/"source.json",dest/"source.json")
p=root/"index.html"
s=BeautifulSoup(p.read_text(encoding="utf-8"),"html.parser")
hero=s.select_one("#chapter-01");assert hero
matches=hero.select(".hero-media img");assert len(matches)==1
im=matches[0];old_src=im["src"]
assert old_src!="assets/home-hero/"+name
alt="Aerial architectural visualization of residential apartment buildings, landscaped grounds and swimming pools"
# Keep the original DOM, styling, class, image wrapper, animation attributes and all other content.
original={str(q.relative_to(root)):hashlib.sha256(q.read_bytes()).hexdigest() for q in root.rglob("*.html") if q!=p}
css_hash=hashlib.sha256((root/"styles.css").read_bytes()).hexdigest()
js_hash=hashlib.sha256((root/"motion.js").read_bytes()).hexdigest()
im["src"]="assets/home-hero/"+name
im["alt"]=alt
im["width"]="2048";im["height"]="1144"
im["loading"]="eager";im["fetchpriority"]="high"
for key in ("srcset","sizes","data-src"):im.attrs.pop(key,None)
# The previous image caption must not misidentify the newly supplied development.
credit=hero.select_one(".image-credit")
if credit:credit.string="Residential development — aerial architectural visualization."
base="https://houseofrender254-pixel.github.io/tectonics-international-website/"
for tag in s.select('meta[property="og:image"],meta[name="twitter:image"]'):
    tag["content"]=base+im["src"]
for tag in s.select('meta[property="og:image:alt"],meta[name="twitter:image:alt"]'):
    tag["content"]=alt
for link in s.select('link[rel="preload"][as="image"]'):
    if link.get("href","").endswith(old_src):
        link["href"]=im["src"]
        link.attrs.pop("imagesrcset",None);link.attrs.pop("imagesizes",None)
p.write_text(str(s),encoding="utf-8")
assert original=={str(q.relative_to(root)):hashlib.sha256(q.read_bytes()).hexdigest() for q in root.rglob("*.html") if q!=p}
assert css_hash==hashlib.sha256((root/"styles.css").read_bytes()).hexdigest()
assert js_hash==hashlib.sha256((root/"motion.js").read_bytes()).hexdigest()
report={"old_hero":old_src,"new_hero":im["src"],"width":2048,"height":1144,"source_hash_verified":True,"web_sha256":manifest["web_sha256"],"web_bytes":manifest["web_bytes"],"other_html_pages_unchanged":len(original),"stylesheet_unchanged":True,"motion_script_unchanged":True}
Path("home-hero-verification.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
