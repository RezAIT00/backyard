"""front.py    grocer front from outside: Cycles light through the film's eye at ev -2.6 (lamps x12 at 3500 K), next to the hero pictures of Unreal"""
import sys, os; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0])
D=R+"checks/LIGHT/ref_grocer_out"; C=[]
for n,h in (("outf","front"),("outn","front_near")):
    x=rd(f"{D}/{n}_day.exr")+rd(f"{D}/{n}_lamp.exr")*12; y=see(x,-2.6)[0]; y=y[0] if isinstance(y,tuple) else y
    im=np.clip(np.rint(y[:,:,::-1]*255),0,255).astype(np.uint8).copy(); H,W=im.shape[:2]; cv2.putText(im,n+" Cycles",(8,20),0,.6,(60,60,255),1,cv2.LINE_AA); r=[im]
    for q in (R+f"checks/hero/STORE/{h}.png",R+f"checks/hero/STORE/{h}.jpg"):
        if os.path.exists(q): u=cv2.resize(cv2.imread(q),(W,H),interpolation=3); cv2.putText(u,h+" Unreal",(8,20),0,.6,(60,60,255),1,cv2.LINE_AA); r.append(u); break
    C.append(np.hstack(r)); print(n,x.shape,x.mean().round(2),[i.mean().round(1) for i in r])
cv2.imwrite(D+"/front.jpg",np.vstack(C),[1,92])
