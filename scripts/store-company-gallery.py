"""Acquire only the approved, checksum-pinned original company media."""
import hashlib, io, json, runpy
from pathlib import Path
from PIL import Image
from collections import Counter
m=runpy.run_path("scripts/fetch-client-logos.py")
ROOT=Path("assets/company-gallery")
SOURCE="https://tectonics-international.netlify.app/gallery/"
BASE="https://tectonics-international.netlify.app/assets/"
# Captions and ordering transcribed verbatim from the authoritative public gallery.
RECORDS=[
 ("company-presidential-presentation.jpeg",1600,1068,"44222f7b3f959f77e6aaa7274ac5c5fc39a1712c635d2bc98f9b94f392961dec","Presidential presentation — Presentation to His Excellency President William Ruto","Presentation to His Excellency President William Ruto","Presenting the Johana Ngeno University proposal through architectural drawings and project visualizations."),
 ("company-coordination.webp",1600,2125,"5092f65b0d001ad8fd26e4e4e77f9e40a05e13c30a55d558e759b515722cb6af","Inside the practice — On-site coordination","On-site coordination","A shared table for project discussion, document review and team coordination."),
 ("company-drawing-review.webp",1600,2125,"bc186a6fc8e0efc1d66a9db8f6c3a36b78b50898aae1a65e63f387f721842edb","Inside the practice — The detail, discussed together","The detail, discussed together","A collaborative review of drawings and project documents, bringing different perspectives to the same brief."),
 ("company-site-dialogue.webp",1600,1205,"69ebaa7706976397607829e1bad804e0a46e86984f2cf2985d219dac5db58725","Inside the practice — Where drawings meet the site","Where drawings meet the site","An on-site discussion connecting project documentation with the physical context of the work."),
 ("company-voi-site-meeting.jpeg",1280,960,"6f3bffaee4bc7b980a4cc60429fca545fe416ada66416d25c81201a583437526","Voi ESP Market — Voi ESP Market — site meeting","Voi ESP Market — site meeting","A site meeting at Voi ESP Market, bringing the project team together to review drawings and coordinate site matters.")
]
def checked(url,digest,width,height):
    data,actual=m["fetch"](url,40*1024*1024)
    assert actual==url, (url,actual)
    assert hashlib.sha256(data).hexdigest()==digest, url
    with Image.open(io.BytesIO(data)) as im:
        assert im.size==(width,height), url
        im.verify()
    return data
def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    entries=[]
    for name,w,h,digest,alt,title,caption in RECORDS:
        raw=checked(BASE+name,digest,w,h)
        (ROOT/name).write_bytes(raw)
        entries.append(dict(file=name,source_url=BASE+name,width=w,height=h,sha256=digest,bytes=len(raw),alt=alt,title=title,caption=caption,classification="INSIDE THE PRACTICE"))
    assert len({x["sha256"] for x in entries})==5
    logo_hash="faf2e8b1980692856767704efdb0116e77a5a717002d9c5e7050483a26286db2"
    raw=checked(BASE+"logo.png",logo_hash,1976,796)
    (ROOT/"official-logo-source.png").write_bytes(raw)
    with Image.open(io.BytesIO(raw)) as im:
        colors=Counter((r,g,b) for r,g,b,a in im.convert("RGBA").getdata() if a>=245 and r>180 and 35<g<185 and b<75 and r-g>75)
    rgb,n=colors.most_common(1)[0]
    color="#%02X%02X%02X"%rgb
    assert color=="#FC6F00"
    report={"reference_page":SOURCE,"source_gallery_unique_images":5,"duplicate_hero_reference":RECORDS[3][0],"images":entries,"brand":{"source_url":BASE+"logo.png","sha256":logo_hash,"width":1976,"height":796,"sampled_orange_hex":color,"rgb":list(rgb),"method":"Most frequent opaque orange pixel in original published raster; alpha >=245 and R>180, 35<G<185, B<75, R-G>75. Raster is not a formal brand guide.","matching_pixels":n}}
    (ROOT/"source-manifest.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"unique_photos":len(entries),"color":color,"bytes":sum(x["bytes"] for x in entries)},indent=2))
if __name__=="__main__":main()
