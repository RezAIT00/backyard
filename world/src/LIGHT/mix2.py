"""mix2.py    grocer: awning down / up, lamps weak, seen with the eye of the game (never opens further than ev .75, like the film's room)"""
import sys; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import math
D=R+"checks/LIGHT/ref_grocer/"; N=R+"checks/LIGHT/ref_grocer_noawn/"; warm=np.float32([1.0,.86,.80]); rows=[]
for n in ("win","door","back","veg","low"):
    a,b,l=rd(D+n+"_day.exr"),rd(N+n+"_day.exr"),rd(D+n+"_lamp.exr"); r=[]
    for t,x in (("awning down, lamps x24",a+24*l),("awning down, lamps x6",a+6*l),("awning UP, lamps x6",b+6*l)):
        ev=min(.75,see(x)[1]["ev"] if isinstance(see(x)[1],dict) else see(x)[1].ev); y,_=see(x,ev); y=y[0] if isinstance(y,tuple) else y; im=np.clip(np.rint(y[:,:,::-1]*255),0,255).astype(np.uint8).copy(); cv2.putText(im,f"{n}: {t}  ev {ev:.2f}",(8,20),0,.55,(60,60,255),1,cv2.LINE_AA); r.append(im)
    print(n,"daylight mean: awning",a.mean().round(3),"up",b.mean().round(3),"gain x%.1f"%(np.exp(np.log(b.mean(2)+1e-4).mean()-np.log(a.mean(2)+1e-4).mean())),"lamps x6",(6*l.mean()).round(3)); rows.append(np.hstack(r))
cv2.imwrite(D+"mix2.jpg",np.vstack(rows),[1,90])
