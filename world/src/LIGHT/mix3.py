"""mix3.py    grocer: awning down / half / up with lamps x12 at 4000 K, the eye of the game (never above ev .75)"""
import sys; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0])
from concurrent.futures import ThreadPoolExecutor
D=R+"checks/LIGHT/ref_grocer"; warm=np.float32([.92,1.02,1.38])      # 3500 K -> 4000 K
def row(n):
    l=rd(D+f"/{n}_lamp.exr")*warm*12; r=[]
    for t,f in (("down","/"),("half","_half/"),("up","_noawn/")):
        x=rd(D+f+n+"_day.exr")+l; s=see(x)[1]; ev=min(.75,s["ev"] if isinstance(s,dict) else s.ev); y=see(x,ev)[0]; y=y[0] if isinstance(y,tuple) else y; im=np.clip(np.rint(y[:,:,::-1]*255),0,255).astype(np.uint8).copy(); cv2.putText(im,f"{n}: awning {t}, lamps x12 4000 K  ev {ev:.2f}",(8,20),0,.55,(60,60,255),1,cv2.LINE_AA); r.append(im)
        print(n,t,"day",(x-l).mean().round(3),"lamps",l.mean().round(3),"ev",round(float(ev),2),flush=True)
    return np.hstack(r)
with ThreadPoolExecutor(4) as p: cv2.imwrite(D+"/mix3.jpg",np.vstack(list(p.map(row,("win","door","veg","low")))),[1,90])
