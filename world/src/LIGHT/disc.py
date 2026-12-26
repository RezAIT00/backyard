import sys; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json, exrall
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+"checks/LIGHT/dump/"; n="f0820"; ev=J[n]["ev"]; L=np.float32([.2126,.7152,.0722])
U=np.ascontiguousarray(exrall.read(D+n+"_SceneColor.exr")["RGB"]/2**ev); F=exrall.read(R+f"assets/light/filmref/{n}.exr")["ViewLayer.Combined"]; q=lambda y:(y[0] if isinstance(y,tuple) else y)
for t,x in (("film",F),("ours",U)): Y=x@L; print(t,"max",Y.max(),"pixels >1000:",(Y>1000).sum(),">100:",(Y>100).sum(),"sum of >100:",Y[Y>100].sum(),"sum>1000",Y[Y>1000].sum())
V=[]
def show(t,x):
    st=dict(adapt.state(820),ev=ev); y=q(eye.finish(np.float32(x),st)); Y=y@L*255; print(f"{t:18s} mean {Y.mean():4.0f} ",*[f"{v:4.0f}" for v in np.percentile(Y,(5,25,50,75,95))]); V.append(np.uint8(np.clip(y[:,:,::-1],0,1)*255))
show("film",F); show("ours",U); Y=U@L
for k in (5,13.7): X=U.copy(); X[Y>1700]*=k; show(f"disc x{k}",X)
cv2.imwrite(R+"checks/LIGHT/_disc.jpg",np.vstack([np.hstack(V[:2]),np.hstack(V[2:4])]),[1,90])
