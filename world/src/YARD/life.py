"""The animals and drifting things of the film, moved by their material (M_Life* in ue_yard_materials.py), plus the finches for GAME.  bl.sh publish/LIFE.blend life.py -> export/LIFE.*, world/life/YARD.json
hopper (bee, hoverfly, butterfly): custom data = range xy m, range z m, hops per second, phase.   butterfly vertex colour g: wing side 0 left, 1 right, b = how much wing.   crow: custom data = radius m, height m, speed m/s, phase
gnat: range, height, pace, phase.   seed: drift length m, phase, bob.   leaf: tint, age, period s, phase, height m, drift m, spin"""
import bpy, sys, os, json, numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+"/film"]; from treelib import *; import ground
R0="C:/Backyard/"; O=bpy.data.objects; A=W.Area("LIFE"); rng=np.random.default_rng(41); gz=lambda x,y:float(ground.z(x,y))
def part(o,off=(0,0,0),tag=(0,0,0)):
    me=o.data; P,T,L,M,N=geo(me); nm=[a.name for a in me.attributes]; uv=at(me,"UV")[L] if "UV" in nm else np.zeros((len(L),2),np.float32); c=np.ones((len(L),4),np.float32)
    if "col" in nm: a=me.attributes["col"]; v=np.empty(len(a.data)*4,np.float32); a.data.foreach_get("color",v); v=v.reshape(-1,4); c[:,:3]=(v[L] if a.domain=="CORNER" else v[T.ravel()])[:,:3]
    else: c[:,:3]=tag
    return P+np.asarray(off,np.float32),T,N[L],uv,c,M
def join(ps):
    n=0; Ts=[]
    for p in ps: Ts.append(p[1]+n); n+=len(p[0])
    return np.concatenate([p[0] for p in ps]),np.concatenate(Ts),np.concatenate([p[2] for p in ps]),np.concatenate([p[3] for p in ps]),np.concatenate([p[4] for p in ps]),np.concatenate([p[5] for p in ps])
def put(nm,p,slots,sid=None,**k): A.mesh(nm,p[0],p[1],p[2],uv=[p[3]],col=p[4],slots=slots,sid=sid,**k)
def places(nm,pos,cu,yaw=None,sc=1.):
    pos=np.asarray(pos,float); n=len(pos); A.place(nm,W.euler_mats(pos,np.stack([np.zeros(n),np.zeros(n),np.zeros(n) if yaw is None else yaw],1),np.ones((n,3))*np.reshape(sc,(-1,1))),np.asarray(cu,np.float32))
# flowers to visit: the beds from the plant export, clover heads from the lawn
J=json.load(open(W.EXP+"/PLANTS.json")); fl=[(r["at"][0]/100,-r["at"][1]/100,r["at"][2]/100+r["size"][2]*.30,min(r["size"][0],r["size"][1])*.42) for r in J["meshes"] if any(k in r["name"] for k in ("_lav","_budd","_rose","_hydr","_climb","_gera","_pel")) and "at" in r]; print("BY flowers",len(fl))
cl=np.concatenate([np.fromfile(f"{W.EXP}/LAWN_clovh_{i:02d}.inst",np.float32).reshape(-1,4,4)[:,:3,3]*[.01,-.01,.01] for i in range(8) if os.path.exists(f"{W.EXP}/LAWN_clovh_{i:02d}.inst")]); cl=cl[(cl[:,1]>3.8)&(np.abs(cl[:,0])<7)]
for nm,src,n in (("LIFE_bee","LIFE_bee_0",16),("LIFE_hoverfly","LIFE_hoverfly_3",7)):
    p=part(O[src]); put(nm,p,[("glass","LIFE_"+nm[5:]),("glass","LIFE_wing")],p[5]); at_=[]; cu=[]
    for i in range(n):
        if nm=="LIFE_bee" and i%2: q=cl[rng.integers(len(cl))]; at_.append(q+[0,0,.075]); cu.append([rng.uniform(.5,1.0),.05,rng.uniform(.22,.40),rng.uniform(0,900)])
        else: q=fl[rng.integers(len(fl))]; at_.append([q[0],q[1],q[2]]); cu.append([max(.18,q[3])*1.5,.22,rng.uniform(.25,.5) if nm=="LIFE_bee" else rng.uniform(.5,.9),rng.uniform(0,900)])
    places(nm,at_,cu)
o=O["LIFE_white"]; L_,R_=O["LIFE_white_L"],O["LIFE_white_R"]; put("LIFE_white",join([part(o)[:5]+(part(o)[5]*0,),part(L_,L_.matrix_local.translation,(0,0,1))[:5]+(part(L_)[5]*0,),part(R_,R_.matrix_local.translation,(0,1,1))[:5]+(part(R_)[5]*0,)]),[("life","white")]); places("LIFE_white",[[-4.6,10.2,.75],[3.4,12.3,.8]],[[5.2,.7,.42,17],[4.4,.7,.38,533]])
def loc(o): return np.array(o.matrix_local.translation)
def bird(pre,body,k):
    p=part(O[k+body]); 
    out={}
    for q in ("arm_L","arm_R","hand_L","hand_R"): out[q]=O[f"{k}_{q}"]
    return p,out
c,w=bird("crow","","LIFE_crow_0"); 
def shift(o): return loc(o)+(loc(o.parent) if o.parent and "arm" in o.parent.name else 0)
def tagalpha(p,a): q=list(p); q[4]=p[4].copy(); q[4][:,3]=a; return tuple(q[:5])+(p[5]*0,)
sh=float(abs(loc(w["arm_R"])[0])); wr=float(abs(loc(w["hand_R"])[0])); print("BY crow shoulder",loc(w["arm_R"]).round(3),"wrist",loc(w["hand_R"]).round(3)); put("LIFE_crow",join([tagalpha(c,0.)]+[tagalpha(part(q,shift(q)),.5 if "arm" in k else 1.) for k,q in w.items()]),[("life","crow")]); places("LIFE_crow",[[10,70,0],[-60,20,0],[20,-120,0]],[[95,48,9.5,.1],[130,62,10.5,.45],[110,41,9,.8]])
f=[]
for nm,src in (("LIFE_finch","LIFE_finch_a"),("LIFE_finch_fly","LIFE_finch_a_fly"),("LIFE_finch_arm_L","LIFE_finch_a_arm_L"),("LIFE_finch_arm_R","LIFE_finch_a_arm_R"),("LIFE_finch_hand_L","LIFE_finch_a_hand_L"),("LIFE_finch_hand_R","LIFE_finch_a_hand_R")):
    p=part(O[src]); put(nm,p,[("life","finch" if nm in("LIFE_finch","LIFE_finch_fly") else "finch_wing")],p[5]*0,at=(0,-60,-20))      # wings and flying body wait far under the ground, GAME takes the meshes
O_=lambda n:np.array(O[n].matrix_world); s=bpy.context.scene; s.frame_set(1); g=[]
for n in ("LIFE_finch_a","LIFE_finch_b","LIFE_finch_wire"): M=np.array(O[n].evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world); g.append(M); print("BY",n,M[:3,3].round(3))
# GAME places and moves the finches from world/life/YARD.json, so none stands in the level (the mesh waits under the ground like the flying parts)
p=part(O["LIFE_gnat_src"]); put("LIFE_gnat",p,[("life","gnat")],p[5]*0); n=170; q=np.array([(-6.0,12.2,.95,.5,.62),(7.0,12.5,1.35,.45,.5),(-3.1,8.9,1.75,.6,.45),(2.4,9.2,1.3,.4,.4)])[np.minimum(rng.integers(0,6,n),3)]; places("LIFE_gnat",q[:,:3]+rng.normal(0,.12,(n,3)),np.stack([q[:,3]*rng.uniform(.3,1.1,n),q[:,4]*rng.uniform(.3,1.1,n),rng.uniform(.7,1.5,n),rng.uniform(0,900,n)],1),sc=rng.uniform(.9,1.5,n))
p=part(O["LIFE_seed_src"]); put("LIFE_seed",p,[("life","seed")],p[5]*0); n=26; places("LIFE_seed",np.stack([rng.uniform(-16,8,n),rng.uniform(0,20,n),rng.uniform(.5,4.2,n)],1),np.stack([rng.uniform(16,26,n),rng.uniform(0,1,n),rng.uniform(.1,.35,n)],1),sc=rng.uniform(.8,1.2,n))
for i,n in enumerate(("LIFE_leaf_g2","LIFE_leaf_g1","LIFE_leaf_first","LIFE_leaf_g3")):
    leaf(A,f"LIFE_fall_{i}",O[n],"fall"); k=6; x,y=rng.uniform(-6.6,.6,k),rng.uniform(5.4,14.2,k); t,a=[(.5,.42),(.75,.62),(.4,.25),(.6,.8)][i]; A.place(f"LIFE_fall_{i}",W.euler_mats(np.stack([x,y,[gz(u,v)+.035 for u,v in zip(x,y)]],1),np.stack([rng.normal(0,.2,k),rng.normal(0,.2,k),rng.uniform(0,6.28,k)],1),np.ones((k,3))*rng.uniform(.85,1.05,(k,1))),np.stack([np.full(k,t),np.full(k,a),rng.uniform(70,190,k),rng.uniform(0,1,k),rng.uniform(3.2,5.8,k),rng.uniform(.6,2.2,k),rng.uniform(2,5,k)],1))
A.done(); fa=O["LIFE_finch_a_arm_R"]; fh=O["LIFE_finch_a_hand_R"]
os.makedirs(R0+"world/life",exist_ok=True); PE=[[2.05,10.42,.41,60,.10],[2.48,10.72,.41,-120,.10],[-7.98,8.4,1.70,10,.06],[-3.2,16.98,1.70,-90,.06],[7.95,9.8,1.70,180,.06],[4.32,6.36,1.84,200,0],[.41,17.95,5.355,172,0],[-1.9,6.3,-.15,30,.30],[1.6,8.2,-.15,140,.35],[-2.6,-.18,2.75,80,.10],[5.9,14.6,2.10,120,.12]]
json.dump(dict(birds=[dict(id=f"YARD_finch_{k}",kind="finch",mesh="/Game/LIFE/Meshes/LIFE_finch",feet=.036,fly=dict(body="/Game/LIFE/Meshes/LIFE_finch_fly",**{q:f"/Game/LIFE/Meshes/LIFE_finch_{q}" for q in ("arm_L","arm_R","hand_L","hand_R")},shoulder=[round(float(v),4) for v in loc(fa)],wrist=[round(float(v),4) for v in loc(fh)]),flap=[17,52],shoulder=[round(float(v),4) for v in loc(fa)],wrist=[round(float(v),4) for v in loc(fh)],faces="film +Y",start=i,perches=PE,speed=8,hz=17,amp=52,bound=[.09,.16,.12,.26],folded=[8,-66,0,-100],flee=3.2,fleeRun=6,stay=[8,40]) for i,k in enumerate("abc")]),open(R0+"world/life/YARD.json","w"),indent=1)
