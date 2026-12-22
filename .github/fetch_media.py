import hashlib,json,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler,Request,build_opener
class NoRedirects(HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs): raise RuntimeError("Unexpected upstream redirect")
origin="https://bojin-portfolio.vercel.app"
spec=json.loads(Path(".github/media.json").read_text(encoding="utf-8-sig"))
assert spec["source_revision"]=="617f68e74388ceccbd4117a76bc5e88f66deb541"
assets=spec["assets"]
assert len(assets)==63 and len({a["path"] for a in assets})==63
def fetch(a):
 path=Path(a["path"])
 assert len(path.parts)==2 and path.parts[0] in ("work","audio") and ".." not in path.parts
 target=Path("site/bojin-portfolio")/path
 target.parent.mkdir(parents=True, exist_ok=True)
 temp=target.with_suffix(target.suffix+".part")
 for attempt in range(3):
  try:
   url=origin+"/"+quote(path.as_posix())
   req=Request(url,headers={"Accept-Encoding":"identity"})
   with build_opener(NoRedirects).open(req,timeout=80) as response,temp.open("wb") as file:
    assert response.status==200 and response.geturl()==url
    h=hashlib.sha256()
    n=0
    while chunk:=response.read(1024*1024):
     n+=len(chunk)
     assert n<=a["size"]
     h.update(chunk)
     file.write(chunk)
   assert n==a["size"] and h.hexdigest()==a["sha256"],path
   temp.replace(target)
   print(f"Verified {path} {n}",flush=True)
   return n
  except Exception:
   temp.unlink(missing_ok=True)
   if attempt==2: raise
   time.sleep(2)
with ThreadPoolExecutor(max_workers=5) as pool:
 assert sum(pool.map(fetch,assets))==337651694
assert Path("site/bojin-portfolio/work/wangliang-feature-web.mp4").stat().st_size==53471081

