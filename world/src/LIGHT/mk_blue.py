"""mk_blue.py -> blue.json: does the smoother (TSR) take blue and light away? Four film cameras with: base, deep = history with 16 bit colour, alpha = the smoother and with it every later step in 16 bit instead of 11/11/10 (materials write in the format they read), pre = pre-exposure .02 (its averaging is by 1/(brightness+4)). dump1.sh blue Test_HERO_HOME, then blue.py. LIGHT"""
import json; W="C:/Backyard/world/src/LIGHT/"; d=json.load(open(W+"film_dump.json")); J={s["name"]:s for s in d["shots"]}
P="r.TSR.History.R11G11B10"; E="r.EyeAdaptation.PreExposureOverride"; A="r.TSR.AlphaChannel"; V=dict(base=(1,0,-1),deep=(0,0,-1),alpha=(1,0,1),pre=(1,.02,-1),alphapre=(1,.02,1),base2=(1,0,-1)); o=[]
for n in ("f0820","f0330","f0471","f1240"):
    for i,(k,(p,e,a)) in enumerate(V.items()): s=dict(J[n],name=f"{n}_{k}"); s["cmds"]=J[n]["cmds"]+[f"{P} {p}",f"{E} {e}",f"{A} {a}"]; s["settle"]=300 if i==0 else 120; o.append(s)
json.dump(dict(d,out=d["out"].replace("dump","blue"),shots=o),open(W+"blue.json","w"),indent=1)
