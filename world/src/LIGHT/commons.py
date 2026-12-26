"""commons.py OUT 'search' ['search' ...]    small reference photos from Wikimedia Commons (free licences), with list.json of page links. Reference only, never used in the game"""
import sys,json,urllib.request,urllib.parse,os,re
from concurrent.futures import ThreadPoolExecutor
O=sys.argv[1]; UA={"User-Agent":"reference-photo-script/1.0"}; get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read()
def find(q):
    j=json.loads(get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",generator="search",gsrsearch=q+" filetype:bitmap",gsrnamespace=6,gsrlimit=14,prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=960)))); return [(q,p) for p in j.get("query",{}).get("pages",{}).values()]
L=[x for r in map(find,sys.argv[2:]) for x in r]; seen={}
for q,p in L:
    i=p["imageinfo"][0]; lic=i.get("extmetadata",{}).get("LicenseShortName",{}).get("value","?")
    if i["width"]>=900 and i["width"]>=i["height"]*.9: seen.setdefault(p["title"],(q,i.get("thumburl"),i["descriptionurl"],lic))
def dl(a):
    k,(t,v)=a; f=f"{O}/{k:02d}_"+re.sub(r"\W+","_",t[5:45])+".jpg"
    try: open(f,"wb").write(get(v[1])); return dict(file=os.path.basename(f),page=v[2],licence=v[3],search=v[0])
    except Exception as e: return None
with ThreadPoolExecutor(3) as p: r=[x for x in p.map(dl,enumerate(seen.items())) if x]
json.dump(r,open(f"{O}/list.json","w"),indent=1); print(len(r))
