"""Generate actual rendered fallback images of the same 3D study, not unrelated stock imagery."""
import functools,hashlib,http.server,json,threading
from pathlib import Path
from PIL import Image,ImageStat
from playwright.sync_api import sync_playwright
root=Path("_site").resolve()
dest=root/"assets/design-study"
host=dest/"capture.html"
host.write_text('''<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;width:100%;height:100%;overflow:hidden}#host{width:100vw;height:100vh}canvas{display:block}</style></head><body><div id="host"></div><script type="module">import {createStudy} from './model.js';try{window.study=createStudy(document.querySelector('#host'),{capture:true});window.ready=true}catch(e){window.failure=String(e);throw e}</script></body></html>''',encoding="utf-8")
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
records=[]
try:
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True,args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--enable-webgl"])
        page=b.new_page(viewport={"width":1440,"height":900},device_scale_factor=1)
        errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(f"http://127.0.0.1:{server.server_port}/assets/design-study/capture.html",wait_until="load")
        page.wait_for_function("window.ready || window.failure",timeout=90000)
        assert not page.evaluate("window.failure || null"),errors
        for stage in range(5):
            page.evaluate("(n)=>{study.setStage(n);study.resetCamera();study.render()}",stage)
            png=dest/f"stage-{stage+1:02d}.png"
            page.locator("canvas").screenshot(path=str(png),timeout=90000)
            with Image.open(png) as im:
                rgb=im.convert("RGB")
                assert rgb.size==(1440,900),rgb.size
                assert max(ImageStat.Stat(rgb).stddev)>15,"Blank or flat renderer output"
                out=dest/f"stage-{stage+1:02d}.webp"
                rgb.save(out,"WEBP",quality=90,method=6)
                records.append({"stage":stage+1,"file":out.name,"size":[1440,900],"sha256":hashlib.sha256(out.read_bytes()).hexdigest(),"bytes":out.stat().st_size})
            png.unlink()
        assert not errors,errors
        b.close()
    assert len({x["sha256"] for x in records})==5
    report=json.loads((dest/"source.json").read_text())
    report["rendered_stills"]=records
    (dest/"source.json").write_text(json.dumps(report,indent=2))
    Path("v20-render-verification.json").write_text(json.dumps(records,indent=2))
    print(json.dumps(records,indent=2))
finally:
    host.unlink(missing_ok=True)
    server.shutdown()
