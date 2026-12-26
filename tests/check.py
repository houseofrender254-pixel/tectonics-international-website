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
assert len(mapped)==97 and mapped=={i for p in places for i in p['ids']}
for p in data:
    doc=(root/p['url']).read_text(encoding='utf8')
    assert ('?project='+p['id']+'#project-globe' in doc)==(p['id'] in mapped)
    if p.get("image"):assert (root/p["image"]).is_file()

rhamu=next(p for p in data if p["id"]=="rhamu-affordable-housing")
pin=next(p for p in places if p["name"]=="Rhamu")
assert (pin["y"],pin["x"])==(3.9235377409747287,41.222650305557295)==(rhamu["latitude"],rhamu["longitude"])
assert pin["ids"]==[rhamu["id"]] and pin["precision"]=="Project site"
assert len(rhamu["images"])==5 and rhamu["client"]=="Government of Kenya"
assert all((root/'assets/service-projects'/im["file"]).is_file() for im in rhamu["images"])

from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin,urlsplit
import json,re
root=Path('site')
base='https://example.org/tectonics-international-website/'
docs={f.relative_to(root).as_posix():BeautifulSoup(f.read_text(encoding='utf8'),'html.parser') for f in root.rglob('*.html')}
for key,soup in docs.items():
    for link in soup.select('footer a[href*="#"],header a[href*="#"]'):
        parsed=urlsplit(urljoin(urljoin(base,key),link['href']))
        if parsed.hostname!='example.org' or not parsed.fragment:continue
        target=parsed.path.removeprefix('/tectonics-international-website/')
        if not target or target.endswith('/'):target+='index.html'
        assert docs[target].find(id=parsed.fragment), (key,link['href'])
    if soup.footer:
        assert soup.select_one('footer a[href="mailto:tectonics@gmail.com"]')
        assert 'info@tectonics.co.ke' not in str(soup)
home = docs["index.html"]
assert len(home.select('.chapter-dots a'))==8 and not home.select_one('.innovation')
assert [el['data-chapter'] for el in home.select('[data-chapter]')]==list('12345678')
for link in home.select('.chapter-dots a'): assert home.select_one(link['href'])
assert home.select_one('#chapter-02 p').get_text(strip=True)=='A tower can change a skyline. The shade it casts can change how people use a street. Across East and Central Africa, Tectonics International brings architects, planners, interior designers and project managers together to shape both scales, from the first site visit to handover.'
assert home.select_one('.hero-country').text.upper()=='KENYA'
assert home.select_one('#chapter-03 .innovative').get_text()=='Innovative.'
assert home.select_one('#chapter-03 p').get_text()=='Our architecture derives culture from these values.'
assert len(docs['management-structure/index.html'].select('details.discipline img'))==10
assert len(docs['clients/index.html'].select('.identity-mark img'))==14
assert docs['contacts/index.html'].select_one('#office-map')['data-pin']=='-1.3417109695038902,36.76238790573894'
assert [x.get('id') for x in docs['practice/index.html'].select('.editorial')]==['vision','mission','values']
print('Corporate content, navigation, footer anchors and contact checks passed.')
