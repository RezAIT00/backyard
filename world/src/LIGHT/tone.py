"""tone.py film.mp4 [film.mp4 ...]   sunlit lawn, sunlit leaves in finished pictures: the true film's garden frames against moments of a walk film. Lawn = green pixels in the lower 45 % of the picture, leaves = green pixels in the upper half; the brightest third of them = in the sun, the darkest third = shade. Prints display brightness, R/G, B/G. LIGHT"""
import cv2,sys,numpy as np
R="C:/Backyard/"
def cls(im):
    a=cv2.GaussianBlur(cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA),(0,0),2).astype(np.float32); r,g,b=a[...,2],a[...,1],a[...,0]; m=(g>r*1.0)&(g>b*1.18)&(g>18); y=.2126*r+.7152*g+.0722*b; o=[]
    for z in (slice(300,540),slice(0,260)):
        k=np.zeros_like(m); k[z]=m[z]; n=k.sum()
        if n<6000: o+= [None,None]; continue
        q=np.percentile(y[k],[33,67]); 
        for s in (k&(y>=q[1]),k&(y<=q[0])): c=[float(np.median(v[s])) for v in (r,g,b)]; o.append((float(np.median(y[s])),c[0]/c[1],c[2]/c[1]))
    return o
f=lambda t,o:print(f"{t:22s}"+"  ".join("      -        " if v is None else f"{v[0]:4.0f} {v[1]:.2f} {v[2]:.2f}" for v in o))
print(" "*22+"lawn sun        lawn shade      leaves sun      leaves shade   (brightness R/G B/G)")
S=[]
for n in ("f0471","f0540","f0605","f0820","f1000","f1240","f1260"): o=cls(cv2.imread(R+f"assets/light/film_true/{n}.png")); f("film "+n,o); S.append(o)
av=lambda S:[None if not (v:=[s[i] for s in S if s[i]]) else tuple(np.mean(v,0)) for i in range(4)]
f("= film mean",av(S))
for p in sys.argv[1:]:
    c=cv2.VideoCapture(p); N=int(c.get(7)); S=[]
    for t in range(7,27,2):
        if t*60>=N: break
        c.set(1,t*60); o=cls(c.read()[1]); S.append(o); f(f"{p[-14:-4]} {t} s",o)
    f("= mean",av(S))
