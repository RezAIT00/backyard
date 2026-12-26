import bpy, numpy as np
for o in bpy.data.objects:
    if o.type=="CURVES":
        c=o.data; n=len(c.curves); print("I",o.name,n,"pts",len(c.points),[ (a.name,a.data_type,a.domain) for a in c.attributes], "dims",[round(x,3) for x in o.dimensions], "loc",list(o.location))
        r=np.empty(len(c.points),np.float32); c.points.foreach_get("radius",r); print("I  radius",r.min(),np.median(r),r.max())
        P=np.empty(len(c.points)*3,np.float32); c.points.foreach_get("position",P); P=P.reshape(-1,3); print("I  first",P[:6].round(4).tolist(),"min",P.min(0),"max",P.max(0))
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.name.endswith("fuzz"):
        g=o.evaluated_get(dg).evaluated_geometry(); c=g.curves
        if c is None: print("I",o.name,"no curves"); continue
        r=np.empty(len(c.points),np.float32); c.points.foreach_get("radius",r); print("I",o.name,len(c.curves),"pts",len(c.points),"r",r.min(),np.median(r),[a.name for a in c.attributes],[m.name for m in c.materials])
        P=np.empty(len(c.points)*3,np.float32); c.points.foreach_get("position",P); P=P.reshape(-1,3); k=len(c.points)//len(c.curves); print("I   k",k,"len",np.linalg.norm(P[k-1::k][:1000]-P[::k][:1000],axis=1).mean())
for m in ("LIVING_rug_yarn","LIVING_rug_fringe","LIVING_throw_fringe","LIVING_chair_fuzz","LIVING_throw_fuzz","LIVING_sofa_fuzz"):
    m=bpy.data.materials.get(m)
    if m: print("I MAT",m.name,[(n.type,getattr(n,"attribute_name","")) for n in m.node_tree.nodes])
