"""eyetest.py NAME EV    film's linear render through the film's eye, whole and without parts, next to the film frame and ours"""
import sys; A=sys.argv[1:]; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0])
n,ev=A[0],float(A[1]); x=rd(R+f"assets/light/filmref/{n}.exr"); H,W=x.shape[:2]; C=[]
def out(y,t):
    y=y[0] if isinstance(y,tuple) else y; im=np.clip(np.rint(y[:,:,::-1]*255),0,255).astype(np.uint8).copy() if y.dtype!=np.uint8 else y.copy(); Y=(im[:,:,::-1].astype(float)@[.2126,.7152,.0722]); m=im.reshape(-1,3).mean(0); print(f"{t:22s} mean {Y.mean():4.0f}",*[f"{v:4.0f}" for v in np.percentile(Y,(5,25,50,75,95))],f"R/G {m[2]/m[1]:.3f} B/G {m[0]/m[1]:.3f}"); cv2.putText(im,t,(8,20),0,.6,(60,60,255),1,cv2.LINE_AA); C.append(im)
f=lambda p: cv2.resize(cv2.imread(p),(W,H),interpolation=3)
out(f(R+f"assets/light/film_true/{n}.png"),"film"); out(f(R+f"checks/LIGHT/a/{n}.png"),"ours"); y,st=see(x,ev); out(y,"film light, film eye")
print({k:(v if not hasattr(v,'shape') or v.size<9 else v.shape) for k,v in (st.items() if isinstance(st,dict) else vars(st).items())}); P=dict(eye.P); print({k:v for k,v in P.items()})
for t,d in (("no glare",dict(glare=0)),("no local adaptation",{k:0 for k in P if k.startswith("local")}),("no colour adaptation",dict(colour_adapt=0))):
    eye.P.update({k:v for k,v in d.items() if k in P}); print(t,d)
    try: out(eye.finish(x,st),t)
    except Exception as e: print("ERR",e)
    eye.P.update(P)
if len(C)%2: C.append(C[0]*0)
cv2.imwrite(R+f"checks/LIGHT/_eye_{n}.jpg",np.vstack([np.hstack(C[i:i+2]) for i in range(0,len(C),2)]),[1,90])
