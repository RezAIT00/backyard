"""unnarrow.py: puts the texels back that narrow.py replaced (backups in %TEMP%/narrow_old_*), latest run first, and clears the flag"""
import os,glob,json,numpy as np; from PIL import Image
Image.MAX_IMAGE_PIXELS=None; E="C:/Backyard/unreal/export/"; T=os.environ["TEMP"]
for f in sorted(glob.glob(T+"/narrow_old_*1.npz"))+sorted(x for x in glob.glob(T+"/narrow_old_*.npz") if not x.endswith("1.npz")):
    s=os.path.basename(f)[11:-4]; s=s[:-1] if s[-1] in "01" else s; t,k=s.rsplit("_",1); p=f"{E}tex/{t}_{k}.png"; I=np.asarray(Image.open(p).convert("RGB")).copy(); z=np.load(f); I.reshape(-1,3)[z["i"]]=z["v"]; Image.fromarray(I).save(p+".tmp.png",compress_level=3); os.replace(p+".tmp.png",p); print(s,len(z["i"]),flush=True)
for A in ("YARD","YARDGATE"):
    J=json.load(open(E+A+".json")); J.pop("narrow",None); json.dump(J,open(E+A+".json","w"))
