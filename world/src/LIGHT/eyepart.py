"""eyepart.py    which part of the eye is missing in Unreal: our linear light through the python eye with parts off, rms against Unreal's picture"""
import sys; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json, exrall
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+"checks/LIGHT/dump/"; q=lambda y:(y[0] if isinstance(y,tuple) else y); P=dict(eye.P)
for n in ("f0005","f1757","f1240"):
    ev=J[n]["ev"]; un=np.float32(cv2.imread(D+n+".png")[:,:,::-1]); U=np.ascontiguousarray(exrall.read(D+n+"_SceneColor.exr")["RGB"]/2**ev); T=np.ascontiguousarray(exrall.read(D+n+"_PreTonemapHDRColor.exr")["RGB"]/2**ev); print(n,"scene/pretonemap",np.round(U.mean((0,1))/T.mean((0,1)),3))
    for t,d in (("whole",{}),("no glare",dict(glare=0)),("no local adaptation",dict(la_hi=1,la_lo=1)),("no la high",dict(la_hi=1)),("no la low",dict(la_lo=1)),("neither",dict(glare=0,la_hi=1,la_lo=1)),("no colour",dict(colour_adapt=0)),("nothing",dict(glare=0,la_hi=1,la_lo=1,colour_adapt=0))):
        eye.P.update(P); eye.P.update(d); st=see(U,ev)[1]; b=np.float32(q(eye.finish(U,st)))*255; e=un-b; Y=b@[.2126,.7152,.0722]; print(f"  {t:20s} rms {np.sqrt((e**2).mean()):5.1f} mean diff {e.mean((0,1)).round(1)}  perc",np.percentile(Y,(5,25,50,75,95)).round())
    print("  Unreal",np.percentile(un@[.2126,.7152,.0722],(5,25,50,75,95)).round())
