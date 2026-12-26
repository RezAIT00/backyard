"""candidates from Wikimedia Commons categories, slowly (one question per 4 s, more gives "too many requests"): photos7.py -> checks/YARD/photos/cand/KIND.jpg + .json (only to compare with)"""
import sys,json,time,io,re,urllib.request,urllib.parse; from PIL import Image,ImageDraw
UA={"User-Agent":"reference-photo-lookup/1.0"}; D="C:/Backyard/checks/YARD/photos/cand/"
Q=dict(wash=[("Clothes lines","",26),("Clothes pegs","cloth|line|towel",10)],lawn=[("Fallen leaves in the United States","lawn",16),("Lawns in Mercer County, New Jersey","",24)],bed=[("Mulch","",24),("Hosta","bed|garden|front|rue|Berrington|Biddulph",14),("Hosta (cultivars)","",10)],fence=[("Timber fences in Virginia","",10),("Wooden fences in the United States","",20),("Wood fence close-ups","",10),("Privacy fences","",20)])
def get(u,n=4):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read()
        except Exception as e: err=e; time.sleep(8*(i+1))
    print("failed",str(err)[:60],u[40:120],flush=True); return None
for k in sys.argv[1:] or Q:
    I=[]
    for c,want,n in Q[k]:
        b=get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",format="json",generator="categorymembers",gcmtitle="Category:"+c,gcmtype="file",gcmlimit=120,prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=330,iiextmetadatafilter="LicenseShortName"))); time.sleep(4)
        P=list((json.loads(b).get("query",{}) if b else {}).get("pages",{}).values()); P=[p for p in P if re.search(want,p["title"],re.I) and p.get("imageinfo") and p["imageinfo"][0]["width"]>=1100 and p["title"].lower().endswith((".jpg",".jpeg"))]; P=P[::max(len(P)//n,1)][:n]; print(k,c,len(P),flush=True)
        for p in P:
            i=p["imageinfo"][0]; t=get(i["thumburl"],2); time.sleep(.5)
            if not t: continue
            im=Image.open(io.BytesIO(t)).convert("RGB"); im.thumbnail((318,218)); I.append((im,dict(t=p["title"],u=i["url"],d=i["descriptionurl"],l=i.get("extmetadata",{}).get("LicenseShortName",{}).get("value"),w=i["width"])))
    s=Image.new("RGB",(6*320,max(-(-len(I)//6),1)*220))
    for n,(im,_) in enumerate(I): s.paste(im,(320*(n%6),220*(n//6))); ImageDraw.Draw(s).text((320*(n%6)+4,220*(n//6)+4),str(n),fill=(255,255,0))
    s.save(D+k+".jpg",quality=85); json.dump([x for _,x in I],open(D+k+".json","w")); print(k,"sheet",len(I),flush=True)
