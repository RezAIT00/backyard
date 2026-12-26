"""The film's lawn maps, fed with the recovered outlines, plus what the game adds: the walked line to the side gate and the side passage down to the front."""
import sys, json, os, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+"/film"]; import maps as M; from maps import ground, noise, ss, seg, rect
E=json.load(open(H+"/edges.json")); M.EDGES=E; F=[]
for q in E["foot"]:
    if "pts" in q: F+=[dict(name="hose",x=a,y=b,r=.03) for a,b in q["pts"]]
    elif q["name"]=="lawn_chair": p=np.array(q["poly"]); c=p.mean(0); F.append(dict(name="lawn_chair",x=float(c[0]),y=float(c[1]),r=.03))
    else: F.append(q)
M.FOOT=F
GATE=dict(x0=-6.95,x1=-5.95,y=-.1); YEND=-9.4
WALK=[(-3.95,1.9),(-5.1,1.15),(-6.1,.45),(-6.45,-.1),(-6.5,-2.2),(-6.42,-4.6),(-6.55,-7.),(-6.5,-9.6)]        # patio edge -> gate -> along the house to the front
STONES=[[(p["x"]+a*p["hx"]*np.cos(p["a"])-b*p["hy"]*np.sin(p["a"]),p["y"]+a*p["hx"]*np.sin(p["a"])+b*p["hy"]*np.cos(p["a"])) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for p in json.load(open(H+"/stones.json"))] if os.path.exists(H+"/stones.json") else []
def maps(x,y,game=True):
    m=M.maps(x,y)
    if not game: return m
    n1,n2=noise(x,y,.55,11),noise(x,y,.16,12,2); d=seg(x,y,WALK); w=np.exp(-(d/(.26+.09*n1))**2)*(.50+.42*n1); w=np.clip(w+.10*n2*(w>.1),0,1)*ss(-3.6,-4.4,x)
    k=w>m["wear"]; new=np.maximum(m["wear"],w); r=np.clip(1-.93*ss(.20,1.12,new),.09,1)/np.clip(1-.93*ss(.20,1.12,m["wear"]),.09,1); m["den"]=m["den"]*r; m["hgt"]=np.clip(m["hgt"]-.42*(new-m["wear"]),.3,None); m["clover"]=m["clover"]*(1-new)/np.maximum(1-m["wear"],.05); m["wear"]=new
    for p in STONES: m["free"]=np.minimum(m["free"],M.poly(x,y,p)-.004)
    return m
