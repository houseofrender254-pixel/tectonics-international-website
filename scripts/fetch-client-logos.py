"""Copy only the four exact logo files referenced by the existing clients page."""
import hashlib, json, struct, sys
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import urljoin, urlsplit, unquote
from urllib.request import Request, HTTPRedirectHandler, build_opener

SOURCE = "https://tectonics-international.netlify.app/clients/"
HOST = "tectonics-international.netlify.app"
NAMES = {
    "client-boma.png": "Boma Yangu",
    "client-ministry.png": "Housing & Urban Development",
    "client-ahb.png": "Affordable Housing Board",
    "client-government.png": "Government of Kenya",
}
def allowed(url):
    p = urlsplit(url)
    return p.scheme == "https" and p.netloc == HOST and not p.username and not p.password
class SameOrigin(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise ValueError("Off-origin redirect refused")
        return super().redirect_request(req, fp, code, msg, headers, newurl)
opener = build_opener(SameOrigin)
def fetch(url, limit):
    if not allowed(url): raise ValueError("Off-origin URL refused")
    with opener.open(Request(url, headers={"User-Agent": "TECTONICS client asset verification/1.0"}), timeout=25) as response:
        if not allowed(response.geturl()): raise ValueError("Unexpected final origin")
        data = response.read(limit+1)
        if len(data)>limit: raise ValueError("Asset exceeds safety limit")
        return data,response.geturl()
class Logos(HTMLParser):
    def __init__(self): super().__init__(); self.matches={k:set() for k in NAMES}
    def handle_starttag(self, tag, attrs):
        if tag not in ("img","source"): return
        a=dict(attrs)
        for key in ("src","data-src","data-lazy-src","srcset","data-srcset"):
            for candidate in (a.get(key) or "").split(","):
                parts=candidate.strip().split()
                if not parts: continue
                ref=parts[0]; name=PurePosixPath(unquote(urlsplit(ref).path)).name
                if name in self.matches: self.matches[name].add(ref)
def main():
    destination=Path(sys.argv[1] if len(sys.argv)>1 else "client-logos")
    html, final=fetch(SOURCE,4*1024*1024)
    parser=Logos();parser.feed(html.decode("utf-8","strict"))
    result={}
    for name, label in NAMES.items():
        urls={urljoin(final,ref) for ref in parser.matches[name]}
        if len(urls)!=1: raise ValueError(f"Expected one unambiguous source for {name}; got {sorted(urls)}")
        url=urls.pop()
        blob,actual=fetch(url,8*1024*1024)
        if len(blob)<33 or blob[:8]!=b"\x89PNG\r\n\x1a\n" or blob[12:16]!=b"IHDR":
            raise ValueError(f"{name}: source is not a PNG")
        w,h=struct.unpack(">II",blob[16:24])
        if not(0<w<=12000 and 0<h<=12000): raise ValueError(f"{name}: unexpected dimensions")
        result[name]=(blob,{"label":label,"source_url":actual,"sha256":hashlib.sha256(blob).hexdigest(),"width":w,"height":h,"bytes":len(blob)})
    destination.mkdir(parents=True,exist_ok=True)
    for name,(blob,meta) in result.items():
        (destination/name).write_bytes(blob)
    (destination/"source-manifest.json").write_text(json.dumps({"reference_page":SOURCE,"logos":{name:meta for name,(_,meta) in result.items()}},indent=2))
    print("Verified all four original PNG assets from the reference page.")
if __name__=="__main__": main()
