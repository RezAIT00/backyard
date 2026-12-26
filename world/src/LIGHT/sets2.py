"""sets2.py    writes sets2.json: inside the shops and at their windows, normal lamps against MegaLights. No "ev": the eye of the game decides"""
import json, sys, math; R="C:/Backyard/"; sys.path.insert(0,R+"world"); import plan
def cam(a,b,down=-.06):
    v=plan.surface(*a); z=float(v[0] if isinstance(v,(tuple,list)) else v)+1.72; d=(b[0]-a[0],b[1]-a[1]); n=math.hypot(*d); return dict(pos=[a[0],a[1],z],fwd=[d[0]/n,d[1]/n,down],up=[0,0,1],hfov=78.)
P=dict(cafe=cam((196.4,-261),(195,-252)), books=cam((100.2,-272.5),(97.6,-264)), hardware=cam((177.5,-290.5),(176.5,-300)), bookswin=cam((103,-277.5),(98.5,-272)))
B={"r.MegaLights.EnableForProject":0}; S=dict(a_lamps=B, b_mega={"r.MegaLights.EnableForProject":1}); sh=[]
for p,c in P.items():
    print(p,[round(x,2) for x in c["pos"]])
    for w in range(2): sh.append({**c,"name":f"w_{p}{w}","cmds":[f"{k} {v}" for k,v in B.items()]})
    for n,s in S.items(): sh.append({**c,"name":f"{p}_{n}","cmds":[f"{k} {v}" for k,v in s.items()]})
json.dump(dict(out=R+"checks/LIGHT/sets2",settle=130,measure=24,profile=True,shots=sh),open("sets2.json","w"),indent=0); print(len(sh))
