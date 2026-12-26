"""candidates for the comparison sheets: many small pictures per subject, one contact sheet each (Wikimedia Commons, only to compare with)"""
import sys,os,json,time,re; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/../STREET"); import commons
from PIL import Image,ImageDraw; import io
D=H+"/../../../checks/YARD/photos/cand/"; Q=dict(lawn=["Lawns","Lawns in the United States","Lawn weeds","Fallen leaves on grass","Bellis perennis in lawns","Trifolium repens in lawns","Grass lawns"],bed=["Mulch","Mulching","Bark mulch","Hosta in gardens","Hosta","Flower beds in the United States","Garden borders"],fence=["Wooden fences","Wooden fences in the United States","Weathered wooden fences","Board fences","Old wooden fences"],wash=["Clothes lines","Clotheslines","Clothes lines in the United States","Laundry on clothes lines","Clothes drying","Hanging laundry"])
J={}
for k in sys.argv[1:] or Q:
    I=[]
    for q in Q[k]:
        if len(I)>=36: break
        r=commons.api(generator="categorymembers",gcmtitle="Category:"+q,gcmtype="file",gcmlimit=40,prop="imageinfo",iiprop="url|size|extmetadata|mime",iiurlwidth=330); print(k,q,len(r.get("query",{}).get("pages",{})),r.get("error",{}).get("code",""),flush=True)
        for p in sorted(r.get("query",{}).get("pages",{}).values(),key=lambda p:p["title"]):
            i=p["imageinfo"][0]
            if i["mime"]!="image/jpeg" or i["width"]<1400 or i["width"]<i["height"] or any(x["t"]==p["title"] for x in I): continue
            try: b=commons.get(i["thumburl"])
            except Exception as e: print(e); time.sleep(4); continue
            I.append(dict(t=p["title"],u=i["thumburl"],d=i["descriptionurl"],a=re.sub("<[^>]*>","",i["extmetadata"].get("Artist",{}).get("value",""))[:50].strip(),l=i["extmetadata"].get("LicenseShortName",{}).get("value",""),b=b)); time.sleep(.25)
            if len(I)>=36: break
    s=Image.new("RGB",(6*320,-(-len(I)//6)*220 or 10))
    for n,x in enumerate(I): im=Image.open(io.BytesIO(x.pop("b"))).convert("RGB"); im.thumbnail((318,218)); s.paste(im,(320*(n%6),220*(n//6))); ImageDraw.Draw(s).text((320*(n%6)+4,220*(n//6)+4),str(n),fill=(255,255,0))
    s.save(D+k+".jpg",quality=85); json.dump(I,open(D+k+".json","w")); print(k,len(I),flush=True)
