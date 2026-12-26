import sys; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json, exrall
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+"checks/LIGHT/dump/"; q=lambda y:(y[0] if isinstance(y,tuple) else y); L=np.float32([.2126,.7152,.0722])
for n in ("f1240","f1000","f0820","f0605"):
    ev=J[n]["ev"]; U=np.ascontiguousarray(exrall.read(D+n+"_SceneColor.exr")["RGB"]/2**ev); st=dict(adapt.state(int(n[1:])),ev=ev); st["tint"]=None
    a=np.float32(q(eye.finish(U,st)))*255; b=np.float32(cv2.imread(D+n+".png")[:,:,::-1]); a,b=[cv2.GaussianBlur(x,(0,0),3).reshape(-1,3) for x in (a,b)]; Y=a@L; e=np.percentile(Y,(0,10,25,50,75,90,100)); print(n)
    for i in range(6): m=(Y>=e[i])&(Y<=e[i+1]); x,y=a[m].mean(0),b[m].mean(0); print("   film eye",np.round(x,1),"unreal",np.round(y,1),"diff",np.round(y-x,1))
