"""photos.py TERM=NAME ...   looks for photos on Wikimedia Commons (only to compare with), three small ones per term -> checks/YARD/photos/mill/NAME_0..2.jpg, sources in links.md"""
import sys,json,os,urllib.request,urllib.parse; from concurrent.futures import ThreadPoolExecutor as X
D="C:/Backyard/checks/YARD/photos/"; os.makedirs(D+"mill",exist_ok=True); UA={"User-Agent":"Mozilla/5.0 (reference photo lookup)"}; import time
def get(u): time.sleep(4); return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read()      # slowly: the site asks for it
def one(a):
    t,n=a.rsplit("=",1); out=[]
    try:
        q=json.loads(get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",generator="search",gsrsearch=t+" filetype:bitmap",gsrnamespace=6,gsrlimit=8,prop="imageinfo",iiprop="url|extmetadata|size",iiurlwidth=960)))); P=sorted(q.get("query",{}).get("pages",{}).values(),key=lambda p:p["index"])
        for p in P:
            i=p["imageinfo"][0]
            if i["width"]<i["height"] or i["width"]<900: continue
            f=f"{D}mill/{n}_{len(out)}.jpg"; open(f,"wb").write(get(i["thumburl"])); out.append(f"- mill/{n}_{len(out)}.jpg: {i['descriptionurl']} ({i['extmetadata'].get('LicenseShortName',{}).get('value','?')})")
            if len(out)>=4: break
    except Exception as e: out.append(f"- {n}: {e}")
    return out
with X(1) as x: L=sum(x.map(one,sys.argv[1:]),[])
open(D+"links.md","a",encoding="utf8").write("\n## Mill Road (only for comparing)\n"+"\n".join(l for l in L if "http" in l)+"\n"); print("\n".join(L))
