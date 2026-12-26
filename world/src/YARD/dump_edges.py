"""Recovers what the film's lawn script read from other teams' json files: bed outline, footprints of everything standing in the grass, soil maps.  ./bl.sh - dump_edges.py  -> edges.json, film_lawn.npz"""
import bpy, json, numpy as np, os, sys
R="C:/Backyard/"; P=R+"scene/backyard-pov-scene/publish/"; H=R+"world/src/YARD/"; from mathutils import Vector
sys.path.insert(0,R+"source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core"); import ground
def load(a, want=None):
    with bpy.data.libraries.load(P+a+".blend", link=False) as (s,d): d.objects=[n for n in s.objects if want is None or want(n)]
    for o in d.objects:
        if o and o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); return [o for o in d.objects if o and o.type=="MESH"]
def verts(o): v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",v); M=np.array(o.matrix_world); return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def boundary(o):
    c={}
    for p in o.data.polygons:
        vs=list(p.vertices)
        for a,b in zip(vs,vs[1:]+vs[:1]): k=(min(a,b),max(a,b)); c[k]=c.get(k,0)+1
    nx={}
    for (a,b),n in c.items():
        if n==1: nx.setdefault(a,[]).append(b); nx.setdefault(b,[]).append(a)
    loops=[]; seen=set()
    for s in nx:
        if s in seen: continue
        l=[s]; seen.add(s); q=s
        while True:
            t=[x for x in nx[q] if x not in seen]
            if not t: break
            q=t[0]; seen.add(q); l.append(q)
        loops.append(l)
    v=verts(o); return [v[l,:2] for l in sorted(loops,key=len,reverse=True)]
def hull(p):
    p=sorted(set(map(tuple,np.round(p,4)))); 
    if len(p)<3: return p
    def half(q):
        h=[]
        for a in q:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(a[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(a[0]-h[-2][0])<=0: h.pop()
            h.append(a)
        return h
    a,b=half(p),half(p[::-1]); return a[:-1]+b[:-1]
E={}; pl=load("PLANTS", lambda n:n in("PLANTS_bed_main","PLANTS_vegbox","PLANTS_bed_house") or n.startswith("PLANTS_pot"))
for o in pl:
    if o.name=="PLANTS_bed_main": b=boundary(o); print("BY bed loops",[len(q) for q in b]); E["main_bed"]=b[0][::2].round(4).tolist()
    elif o.name=="PLANTS_vegbox": E["veg_box"]=[list(map(float,q)) for q in hull(verts(o)[:,:2])]
F=[]; ya=load("YARD")
skip=("fence","gap","roof","string","wash_line","wash_hook","pegs","towel","tshirt","sock","gate","mat_","parasol_canvas","parasol_strap","shed_glass","shed_leaves","shed_liner","shed_sill","shed_trim","padlock","patio_leaves","bath_","birdbath_water","shed_roof","shed_boards","shed_iron","shed_gutter","junk")
for o in ya:
    n=o.name[5:]
    if n.startswith(skip): continue
    v=verts(o)
    if n=="hose":        # centre line on the grass
        q=v[(v[:,1]>3.5)&(v[:,2]<-.05)]; k=np.round(q[:,:2]/.06).astype(int); u,i=np.unique(k,axis=0,return_inverse=True); F.append(dict(name="hose",pts=[q[i.ravel()==j,:2].mean(0).round(3).tolist() for j in range(len(u))],r=.012)); continue
    if n.startswith("pavers") or n=="spare_slabs":  # one polygon per loose part
        me=o.data; par=np.arange(len(me.vertices)); ed=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get("vertices",ed); ed=ed.reshape(-1,2)
        for _ in range(60):
            m=np.minimum(par[ed[:,0]],par[ed[:,1]]); new=par.copy(); np.minimum.at(new,ed[:,0],m); np.minimum.at(new,ed[:,1],m); new=new[new]
            if (new==par).all(): break
            par=new
        for c in np.unique(par): F.append(dict(name=n,poly=[list(map(float,q)) for q in hull(v[par==c,:2])]))
        continue
    g=ground.z(v[:,0],v[:,1]); lo=v[(v[:,2]-g<.07)&(v[:,1]>3.55)]
    if len(lo)<3: continue
    if n.startswith("chair_plastic_b"):      # four legs, not one block
        c=lo[:,:2].mean(0); a=np.arctan2(*(lo[:,:2]-c).T); w=np.floor((a+np.pi)/(np.pi/2)).clip(0,3)
        for j in range(4):
            q=lo[w==j,:2]; F.append(dict(name="lawn_chair",poly=[list(map(float,t)) for t in hull(q)])) if len(q)>2 else None
        continue
    if n in ("football","tennis_ball","frisbee","sprinkler"): c=(v[:,:2].min(0)+v[:,:2].max(0))/2; F.append(dict(name={"tennis_ball":"tennis"}.get(n,n),x=float(c[0]),y=float(c[1]),r=float(np.ptp(v[:,:2],0).mean()/2*(.6 if n in("football","tennis_ball") else 1)))); continue
    F.append(dict(name=n,poly=[list(map(float,q)) for q in hull(lo[:,:2])]))
E["foot"]=F; json.dump(E,open(H+"edges.json","w")); print("BY foot",len(F),sorted({q["name"] for q in F}))
s=load("LAWN",lambda n:n in("LAWN_soil","LAWN_grass","LAWN_litter","LAWN_trodden")); D={}
for o in s:
    n=o.name[5:]; D[n+"_p"]=verts(o).astype("f4")
    for a in o.data.attributes:
        if a.name.startswith(".") or a.domain!="POINT" or a.name=="position": continue
        k={"FLOAT":("value",1,"f4"),"INT":("value",1,"i4"),"FLOAT_VECTOR":("vector",3,"f4")}.get(a.data_type)
        if k: x=np.empty(len(a.data)*k[1],k[2]); a.data.foreach_get(k[0],x); D[n+"_"+a.name]=x.reshape(-1,k[1]) if k[1]>1 else x
np.savez(H+"film_lawn.npz",**D,protos=np.array(sorted(n for n in bpy.data.objects.keys() if n.startswith(("LAWN_p_","TREES_fallen"))))); print("BY",{k:v.shape for k,v in D.items()})
