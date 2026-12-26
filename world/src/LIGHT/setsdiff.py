"""setsdiff.py    how far each render setting in checks/LIGHT/sets is from the finest one (b_sp100): mean difference, blotches (difference left after a 40 pixel blur), brightness, colour"""
from PIL import Image, ImageFilter; import numpy as np
D="C:/Backyard/checks/LIGHT/sets/"; g=lambda n,b=0:np.asarray((lambda i:i.filter(ImageFilter.GaussianBlur(b)) if b else i)(Image.open(D+n+".png").convert("RGB").resize((1280,720),Image.BOX)),float)
for p in ("room","lawn","street","main","creek"):
    r,rb=g(p+"_b_sp100"),g(p+"_b_sp100",20)
    for s in ("a_now","c_ds16","d_cache","e_refl","f_shadow"):
        x,xb=g(p+"_"+s),g(p+"_"+s,20); print(f"{p+'_'+s:18} diff {abs(x-r).mean():5.2f}  p99 {np.percentile(abs(x-r).max(2),99):5.0f}  blotch {abs(xb-rb).mean():5.2f}  max {abs(xb-rb).max():5.1f}  mean {x.mean():6.1f} ({r.mean():6.1f})  R/B {x[...,0].mean()/x[...,2].mean():.3f} ({r[...,0].mean()/r[...,2].mean():.3f})")
