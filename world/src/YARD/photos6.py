"""candidates from Wikimedia Commons full text search, one request after the other: photos6.py KIND -> checks/YARD/photos/cand/KIND.jpg + .json (only to compare with)"""
import sys,json,time,io,urllib.request,urllib.parse; from PIL import Image,ImageDraw
UA={"User-Agent":"reference-photo-lookup/1.0"}; D="C:/Backyard/checks/YARD/photos/cand/"
Q=dict(lawn=["lawn dandelion leaves grass backyard","garden lawn grass closeup weeds","fallen leaves on lawn grass"],bed=["hosta mulch","garden bed bark mulch plants","flower bed wood chips fallen leaves"],fence=["weathered wooden fence boards garden","board fence backyard grey wood","wooden privacy fence yard"],wash=["clothesline towels backyard","laundry drying clothesline garden","clothespins washing line clothes"])
k=sys.argv[1]; I=[]; seen=set()
def get(u,n=3):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read()
        except Exception as e: err=e; time.sleep(4*(i+1))
    print(k,"failed",str(err)[:80],flush=True); return None
for q in Q[k]:
    b=get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",generator="search",gsrsearch=q+" filetype:bitmap",gsrnamespace=6,gsrlimit=14,prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=330,iiextmetadatafilter="LicenseShortName|Artist")))
    if not b: continue
    J=json.loads(b)
    if "query" not in J: print(k,q,str(J)[:150],flush=True); time.sleep(5); continue
    for r in sorted(J["query"]["pages"].values(),key=lambda r:r.get("index",0)):
        i=(r.get("imageinfo") or [None])[0]
        if not i or r["title"] in seen or i["width"]<1100: continue
        seen.add(r["title"]); t=get(i["thumburl"],2); time.sleep(.4)
        if not t: continue
        try: im=Image.open(io.BytesIO(t)).convert("RGB")
        except Exception: continue
        e=i.get("extmetadata",{}); im.thumbnail((318,218)); I.append((im,dict(t=r["title"],u=i["url"],d=i["descriptionurl"],l=e.get("LicenseShortName",{}).get("value"),w=i["width"])))
    print(k,q,len(I),flush=True); time.sleep(2)
s=Image.new("RGB",(6*320,max(-(-len(I)//6),1)*220))
for n,(im,_) in enumerate(I): s.paste(im,(320*(n%6),220*(n//6))); ImageDraw.Draw(s).text((320*(n%6)+4,220*(n//6)+4),str(n),fill=(255,255,0))
s.save(D+k+".jpg",quality=85); json.dump([x for _,x in I],open(D+k+".json","w"))
