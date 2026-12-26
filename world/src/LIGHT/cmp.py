"""cmp.py DIR [names...]: film frames next to ours, a sheet and numbers (mean and percentiles of brightness, mean colour, display 0..255). Needs assets/light/film_true/*.png"""
import sys, os, numpy as np; from PIL import Image, ImageDraw
R="C:/Backyard/checks/"; D=sys.argv[1]; N=sys.argv[2:] or sorted(f[:-4] for f in os.listdir(R+"../assets/light/film_true") if f.endswith(".png")); N=[n for n in N if os.path.exists(f"{D}/{n}.png")]
W,Q=960,540; o=Image.new("RGB",(2*W,Q*len(N)))
print("frame   who   mean  p5  p25  p50  p75  p95   R/G   B/G")
for i,n in enumerate(N):
    for k,p in enumerate((R+f"../assets/light/film_true/{n}.png",f"{D}/{n}.png")):
        im=Image.open(p).convert("RGB").resize((W,Q),Image.LANCZOS); o.paste(im,(k*W,i*Q)); a=np.asarray(im,float); Y=a@[.2126,.7152,.0722]; m=a.mean((0,1)); print(f"{n if k==0 else '':6s} {'film' if k==0 else 'ours'}  {Y.mean():5.0f}",*[f"{v:4.0f}" for v in np.percentile(Y,(5,25,50,75,95))],f"  {m[0]/m[1]:.3f} {m[2]/m[1]:.3f}")
    ImageDraw.Draw(o).text((8,i*Q+8),n,fill="red")
o.save(f"{D}/sheet.jpg",quality=88)
