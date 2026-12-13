"""Enrich existing portfolio records only when the named location can be corroborated.
Corporate engagements remain grounded in the approved company profile, sections 5.10–5.20.
Public institutional websites corroborate geographical identity, not Tectonics' role or the status of a project.
"""
from pathlib import Path
from bs4 import BeautifulSoup
import json
root=Path("_site").resolve()
index=root/"projects/index.html"
s=BeautifulSoup(index.read_text(encoding="utf-8"),"html.parser")
# Source corrections are attached directly to the existing portfolio record, never to a separate map directory.
evidence={
"extensions-to-hospital-hill-high-school-3d70d":("Nairobi","Profile 5.10.2 names Hospital Hill High School; official school identifies Nyari Estate, Nairobi.","https://www.hospitalhill.sc.ke/new/about"),
"proposed-centre-for-african-family-studies-upper-hill-c5f5a":("Nairobi","Profile 5.10.4 names CAFS, Upper Hill; its institutional partner gives CAFS Centre, Mara Road, Upper Hill, Nairobi, Kenya.","https://www.partners-popdev.org/about-ppd/partner-institutions/centre-for-african-family-studies-cafs/"),
"k-i-c-c-bf708":("Nairobi","Profile 5.10.4 lists K.I.C.C.; the institution's official site identifies KICC at Harambee Avenue, Nairobi.","https://kicc.ecitizen.go.ke/"),
"nhif-multi-storey-car-park-capital-hill-88065":("Nairobi","Profile 5.10.12 lists NHIF multi-storey car park, Capital Hill; profile 5.20 names NHIF multi-story car park, Upper Hill, Nairobi.",""),
"laico-regency-interior-design-f1b33":("Nairobi","Profile 5.20 lists LAICO Regency interior design; Kenyan court identifies the same named hotel as LAICO Regency Hotel Nairobi, formerly Grand Regency.","https://new.kenyalaw.org/akn/ke/judgment/keelrc/2025/871/eng@2025-03-13"),
"national-centre-for-early-childhood-education-85048":("","Profile 5.20 names National Centre for Early Childhood Education; Kenya Institute of Curriculum Development identifies the national NACECE programme. Country-level only; exact building location unconfirmed.","https://kicd.ac.ke/about-us/background-history/"),
"kibondeni-college-of-professional-formation-phase-1-db212":("Nairobi","Profile 5.20 names Kibondeni College; the college's official site locates it in Nairobi, Kenya. No assumption about exact phase-one building.","https://www.kibondeni.ac.ke/"),
"nigerian-high-commissioner-s-residence-fd0b2":("Nairobi","The same named residence is explicitly located in Loresho, Nairobi in profile 5.10.3; the pictorial reference appears in section 5.20.","")
}
seen=set()
for card in s.select("main .directory .work-card"):
    p=(index.parent/card["href"]).resolve();slug=p.parent.name
    if slug not in evidence:continue
    assert p.is_relative_to(root) and p.is_file()
    city,detail,url=evidence[slug]
    card["data-country-verified"]="KEN"
    card["data-geo-source"]=detail+(" | "+url if url else "")
    if city:card["data-geo-locality"]=city
    doc=BeautifulSoup(p.read_text(encoding="utf-8"),"html.parser")
    info=doc.new_tag("p",attrs={"class":"geo-provenance"})
    info.string="Geographical reference: "+("Nairobi, Kenya" if city else "Kenya")+" (institution or locality-level evidence only; no precise project coordinates). "+detail
    if url:
        a=doc.new_tag("a",href=url);a.string=" Geography corroboration ↗";info.append(a)
    doc.main.select_one(".route-copy").append(info)
    p.write_text(str(doc),encoding="utf-8")
    seen.add(slug)
assert seen==set(evidence)
index.write_text(str(s),encoding="utf-8")
Path("v18-location-enrichment.json").write_text(json.dumps({"enriched_records":len(seen),"method":"Approved project names with geographical corroboration only; remaining ambiguous records retained without pins","records":{k:{"country":"KEN","locality":v[0] or None,"evidence":v[1],"geography_source":v[2] or None} for k,v in evidence.items()}},indent=2,ensure_ascii=False))
