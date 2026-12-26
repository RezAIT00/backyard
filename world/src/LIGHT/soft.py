"""soft.py make | read     soft start of the card (HOME hang of 25 Dec): is anything of it left in the picture? every place twice as always, then without shadows, Lumen and second queue, switched on one after the other, then every place again. LIGHT"""
import json,sys,os,re,numpy as np
R="C:/Backyard/"; S=json.load(open(R+"world/src/LIGHT/stills.json")); P=json.load(open(R+"world/src/LIGHT/pf9.json")); L=json.load(open(R+"world/src/LIGHT/lr2.json"))
G={s["name"]:s for J in (S,P,L) for s in J["shots"]}
PL=[("room",G["room_new"],.9),("kdoor",G["kdoor_new"],.3),("hall",G["rev_10175_l4"],1.334),("lawn",G["g_door2"],-1.2),("street",dict(pos=[1.2,-16,1.68],fwd=[-1,.35,-.02],hfov=78),-1.6),("yard",G["bed_ship"],-1.4)]
def shot(n,b,ev,settle,cmds=()): return dict(name=n,pos=b["pos"],fwd=b["fwd"],up=[0,0,1],hfov=b.get("hfov",78),ev=ev,settle=settle,cmds=list(cmds))
if sys.argv[1]=="make":
    OFF=["r.RDG.AsyncCompute 0","ShowFlag.DynamicShadows 0","ShowFlag.LumenGlobalIllumination 0","ShowFlag.LumenReflections 0"]
    n=[shot("load_"+k,b,ev,60) for k,b,ev in PL]+[shot(k+t,b,ev,s) for k,b,ev in PL for t,s in (("_1",150),("_2",90))]
    b,ev=PL[0][1:]; w=[shot("w0_nothing",b,ev,12,OFF),shot("w1_shadows",b,ev,12,["ShowFlag.DynamicShadows 2"]),shot("w2_lumen",b,ev,12,["ShowFlag.LumenGlobalIllumination 2","ShowFlag.LumenReflections 2"]),shot("w3_queue",b,ev,90,["r.RDG.AsyncCompute 1"])]
    json.dump(dict(out=R+"checks/LIGHT/soft",settle=90,measure=30,shots=n+w+[shot(k+"_s",b,ev,150) for k,b,ev in PL]),open(R+"world/src/LIGHT/soft.json","w"),indent=0); os.makedirs(R+"checks/LIGHT/soft",exist_ok=True)
else:
    from PIL import Image
    im=lambda d,n:np.asarray(Image.open(R+f"checks/LIGHT/{d}/{n}.png").convert("RGB")).astype(float)
    bl=lambda a:a[:a.shape[0]//8*8,:a.shape[1]//8*8].reshape(a.shape[0]//8,8,a.shape[1]//8,8,3).mean((1,3))
    def d(a,b): x=np.abs(bl(a)-bl(b)).max(2); return f"mean {x.mean():5.2f} worst {x.max():4.0f} brightness {b.mean()/a.mean():.4f}"
    tm=lambda f:{l.split()[0]:l for l in open(R+f"checks/LIGHT/{f}/report.txt")}
    Q={l.split()[0]:l.split("gpu")[1].split()[0] for l in open(R+"checks/LIGHT/soft/report.txt") if "gpu" in l}; I=lambda n:im("soft",n)
    for k,_,_ in PL: a,a2,b=I(k+"_1"),I(k+"_2"),I(k+"_s"); print(f"{k:7s} normal/normal {d(a,a2)} | normal/after the soft start {d(a,b)}, {d(a2,b)} | gpu {Q[k+'_1']} {Q[k+'_2']} / {Q[k+'_s']}")
    for k in ("w0_nothing","w1_shadows","w2_lumen","w3_queue"): print(k,d(I("room_1"),I(k)),Q[k])
