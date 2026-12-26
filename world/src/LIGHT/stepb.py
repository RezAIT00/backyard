"""stepb.py    STORE inside at 87 % against 100 %: a = 100, sw = 4 pictures after going to 87, b = 87 settled, back = 4 pictures after going back, a2 = 100 again. Differences (mean, worst 8x8 block, brightness) and fine detail (energy of the finest grain) against a2; a sheet of cut-outs at full size. LIGHT"""
import os,re,numpy as np
from PIL import Image,ImageDraw
D="C:/Backyard/checks/LIGHT/stepb/"; K=[n for n in("ra","rb","aisle","shelf","counter","veg","door") if os.path.exists(D+n+"_a2.png")]
im=lambda n:np.asarray(Image.open(D+n+".png").convert("RGB")).astype(float); bl=lambda a:a[:a.shape[0]//8*8,:a.shape[1]//8*8].reshape(a.shape[0]//8,8,a.shape[1]//8,8,3).mean((1,3))
fine=lambda a:np.abs(a[1:-1,1:-1].mean(2)*4-a[:-2,1:-1].mean(2)-a[2:,1:-1].mean(2)-a[1:-1,:-2].mean(2)-a[1:-1,2:].mean(2)).mean()
for k in K:
    r=im(k+"_a2"); print(f"{k:8s}"+" | ".join(f"{t} {np.abs(bl(im(k+'_'+t))-bl(r)).mean():.2f}/{np.abs(bl(im(k+'_'+t))-bl(r)).max():.0f} x{im(k+'_'+t).mean()/r.mean():.3f} fine {fine(im(k+'_'+t))/fine(r):.2f}" for t in("a","sw","b","back")))
S=Image.new("RGB",(640*3,400*len(K)))
for i,k in enumerate(K):
    for j,t in enumerate(("a2","sw","b")):
        a=Image.open(D+f"{k}_{t}.png").convert("RGB"); w,h=a.size; c=a.crop((w//2-320,h//2-200,w//2+320,h//2+200)); ImageDraw.Draw(c).text((8,8),f"{k} {t}",fill=(255,255,0)); S.paste(c,(j*640,i*400))
S.save("C:/Backyard/checks/LIGHT/_stepb.jpg",quality=92)
