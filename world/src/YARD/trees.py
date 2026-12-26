"""The film's maple and birch with everything the wind and the leaf colours need, plus the fallen leaves of the lawn.  bl.sh publish/TREES.blend trees.py  -> export/TREES.* and export/LITTER.*
leaf vertex colour: r damage, g phase/2pi, b distance from the stalk's foot along the leaf /.16 m, a across .5+x/.32 m. uv.u < 0 = stalk or twig, colour number -2-u.
leaf custom data: tint, age, w3 (m at full gust: limb, branch, twig), ph3, phase, scale.   wood: uv1..3 = w3, ph3; colour = sqrt(radius/.17), moss, scar, bud"""
import bpy, sys, os, numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import bywrite as W
OLD=("nuv" not in open("C:/Backyard/unreal/Backyard/Source/BackyardEditor/ByImport.cpp").read())
from treelib import *
O=bpy.data.objects; A=W.Area("TREES")
def shoots(ob,coll,pre,slot,scale=1.):
    me=O[ob].data; pr=at(me,"proto"); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",P); P=P.reshape(-1,3); names=sorted(o.name for o in bpy.data.collections[coll].objects); s=at(me,"size")/scale; Mx=W.quat_mats(P,at(me,"rot"),s); cu=np.concatenate([np.stack([at(me,"tint"),at(me,"age")],1),at(me,"w"),at(me,"ph"),at(me,"lph")[:,None],s[:,None]],1)
    for i,n in enumerate(names):
        k=pr==i
        if k.any(): nm=f"TREES_{pre}_{i:02d}"; leaf(A,nm,O[n],slot,scale); A.place(nm,Mx[k],cu[k])
    print("BY",ob,len(P),"instances",len(names),"protos")
shoots("TREES_hero_shoots","TREES_P_mshoot","mshoot","maple"); shoots("TREES_hero_leaves","TREES_P_maple","mleaf","maple",.1); shoots("TREES_hero_near","TREES_P_near","mnear","maple_near",.1); shoots("TREES_birch_shoots","TREES_P_bshoot","bshoot","birch")
def wood(ob,slot,nm):
    me=O[ob].data; P,T,L,M,N=geo(me); q=T.ravel(); w,ph=at(me,"w"),at(me,"ph"); ex=[w[:,:2],np.stack([w[:,2],ph[:,0]],1),ph[:,1:]]; col=np.stack([np.sqrt(np.clip(at(me,"rad")/.17,0,1)),at(me,"moss"),at(me,"scar"),at(me,"bud")],1); uv=[at(me,"UVMap")[L]]
    if OLD: np.concatenate([e[q] for e in ex],1).astype(np.float32).tofile(f"{W.EXP}/{nm}.uvx")
    else: uv+=ex
    A.mesh(nm,P,T,N[L],uv=uv,col=col,slots=[("wood",slot)],at=(0,0,0),nocol=True)
    # what stops a person: trunk and limbs thicker than 7 cm up to 2.6 m, as an invisible mesh of its own. Twigs do not (the robot climbed them like stairs)
    r=at(me,"rad"); k=(r[T].min(1)>.035)&(P[T][:,:,2].min(1)<2.4); u,i=np.unique(T[k],return_inverse=True); A.mesh(nm.replace("_wood","_trunk"),P[u],i.reshape(-1,3),slots=[("soil","LAWN_walk")],at=(0,0,0)); print("BY",nm,"stops you:",k.sum(),"tris",P[u].min(0).round(2),P[u].max(0).round(2)); return P,w,ph
Pw,w,ph=wood("TREES_hero_wood","maple","TREES_maple_wood"); wood("TREES_birch_wood","birch","TREES_birch_wood")
# the one leaf the film takes in his hand, and its stalk, as they hang at rest
bpy.context.scene.frame_set(1); dg=bpy.context.evaluated_depsgraph_get(); o=O["TREES_hero_leaf"]; P0=np.array(o.matrix_world.translation); j=np.argmin(((Pw-P0)**2).sum(1)); cu=np.concatenate([[.62,.10],w[j],ph[j],[1.,1.]])[None]; leaf(A,"TREES_hero_leaf",o,"maple_hero"); A.place("TREES_hero_leaf",np.array(o.matrix_world)[None],cu); print("BY hero leaf at",P0.round(3),"wood",np.linalg.norm(Pw[j]-P0).round(3))
class E: pass
ev=O["TREES_hero_petiole"].evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev); e=E(); e.data=me; me.attributes.new("UVMap","FLOAT2","CORNER") if "UVMap" not in me.attributes else 0; me.materials.clear() if not len(me.materials) else 0; me.materials.append(bpy.data.materials["TREES_petiole_red"]) if not len(me.materials) else 0; leaf(A,"TREES_hero_petiole",e,"maple_hero"); A.place("TREES_hero_petiole",np.eye(4)[None],cu); A.done()
# fallen leaves and twigs
Z=np.load(H+"/litter_places.npz"); pub=os.path.dirname(bpy.data.filepath)
with bpy.data.libraries.load(pub+"/LAWN.blend",link=False) as (s,d): d.objects=[n for n in s.objects if n in Z.files]
B=W.Area("LITTER"); rng=np.random.default_rng(3)
for o in d.objects:
    k=[m.name for m in o.data.materials]; slot=k[0].replace("TREES_fallen_",""); slot=slot+("_f" if slot=="birch" else ""); M=Z[o.name]; leaf(B,o.name,o,slot)
    if len(M): B.place(o.name,M,np.stack([rng.random(len(M))],1))
B.done()
