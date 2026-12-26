"""candidates from Openverse (free Flickr photographs, only to compare with): photos5.py KIND -> cand/KIND.jpg + .json"""
import sys,json,time,io,urllib.request,urllib.parse; from PIL import Image,ImageDraw
UA={"User-Agent":"reference-photo-lookup/1.0"}; D="C:/Backyard/checks/YARD/photos/cand/"
Q=dict(lawn=["lawn dandelions fallen leaves grass","weedy lawn grass ground","backyard lawn grass shade tree"],bed=["hosta mulch garden bed","garden bed mulch fallen leaves","shrub border wood chips garden"],fence=["weathered wood fence backyard","old wooden fence grey boards","cedar privacy fence garden"],wash=["clothesline backyard towels","laundry on clothesline garden","washing line towels clothespins"])
k=sys.argv[1]; I=[]; seen=set()
def get(u,n=3):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read()
        except Exception as e: err=e; time.sleep(3*(i+1))
    print(k,"failed",str(err)[:80]); return None
for q in Q[k]:
    b=get("https://api.openverse.org/v1/images/?"+urllib.parse.urlencode(dict(q=q,page_size=20,aspect_ratio="wide",extension="jpg")))
    if not b: continue
    for r in json.loads(b)["results"]:
        if r["id"] in seen or (r.get("width") or 0)<900: continue
        seen.add(r["id"]); t=get(r["thumbnail"],1)
        if not t: continue
        try: im=Image.open(io.BytesIO(t)).convert("RGB")
        except Exception: continue
        im.thumbnail((318,218)); I.append((im,dict(t=r["title"],u=r["url"],d=r["foreign_landing_url"],a=r.get("creator"),l=(r.get("license") or "")+" "+(r.get("license_version") or ""),w=r.get("width"))))
    print(k,q,len(I),flush=True)
s=Image.new("RGB",(6*320,max(-(-len(I)//6),1)*220))
for n,(im,_) in enumerate(I): s.paste(im,(320*(n%6),220*(n//6))); ImageDraw.Draw(s).text((320*(n%6)+4,220*(n//6)+4),str(n),fill=(255,255,0))
s.save(D+k+".jpg",quality=85); json.dump([x for _,x in I],open(D+k+".json","w"))
