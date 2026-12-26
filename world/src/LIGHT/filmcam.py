"""filmcam.py NAME EV frame,frame,...   film cameras (core/camera.json) as a shots list world/src/LIGHT/NAME.json with linear dumps, pictures to checks/LIGHT/NAME"""
import json, sys, numpy as np
R="C:/Backyard/"; C=R+"source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/camera.json"; n,ev,F=sys.argv[1],float(sys.argv[2]),[int(x) for x in sys.argv[3].split(",")]; K=json.load(open(C))["data"]; S=[]
for f in F:
    x,y,z,w,a,b,c,h=K[f-1][:8]; M=np.array([[1-2*(b*b+c*c),2*(a*b-c*w),2*(a*c+b*w)],[2*(a*b+c*w),1-2*(a*a+c*c),2*(b*c-a*w)],[2*(a*c-b*w),2*(b*c+a*w),1-2*(a*a+b*b)]]); S.append(dict(name=f"f{f:04d}",pos=[x,y,z],fwd=(-M[:,2]).tolist(),up=M[:,1].tolist(),hfov=h,ev=ev,open=["back"] if f>336 else [],cmds=[]))
o=next(s for s in json.load(open(R+"world/src/LIGHT/film_all.json"))["shots"] if s["name"]=="f0605")
for s in S: s["open"]=o["open"]; s["cmds"]=o.get("cmds",[])
W=[dict(S[0],name="w0"),dict(S[-1],name="w1")]
json.dump(dict(out=R+f"checks/LIGHT/{n}",settle=240,measure=20,shots=W+S),open(R+f"world/src/LIGHT/{n}.json","w"),indent=1); print([ (s["name"],s["pos"],[round(v,3) for v in s["fwd"]],s["open"],s["cmds"]) for s in S])
