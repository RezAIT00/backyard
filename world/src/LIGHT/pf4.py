"""pf4.py home|store   what the short range occlusion variants cost, alone on the machine: qshots.sh pf4_home Test_HERO_HOME, qshots.sh pf4_store Test_HERO_STORE, then prof.py checks/LIGHT/pf4_*/profile.log CAMERA .25 7. LIGHT"""
import json,sys; from aot import V,B; from smudge import A
R="C:/Backyard/"; W=R+"world/src/LIGHT/"
for m in ("home","store"):
    d=json.load(open(W+f"aot_{m}.json")); C={s["name"].split("_")[0]:s for s in d["shots"] if s["name"].endswith("_base")}; sh=[]
    for c in (("door","bed1") if m=="home" else ("ra","rb")):
        for i,k in enumerate(("base","hw","hw2","rej04","rej04h","noao","base2")): sh.append({**C[c],"name":f"{c}_{k}","settle":300 if i==0 else 100,"cmds":[f"{a} {b}" for a,b in {**B,**V.get(k,{})}.items()]})
    json.dump(dict(out=R+f"checks/LIGHT/pf4_{m}",settle=100,measure=60,profile=True,shots=sh),open(W+f"pf4_{m}.json","w"),indent=0); print(m,len(sh))
