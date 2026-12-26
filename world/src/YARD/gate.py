"""The way out: the film's left gap fence rebuilt with a real gate in it, the left fence carried on to the front, stepping stones down the side passage.  bl.sh - gate.py -> world/blend/YARDGATE.blend, world/doors/YARD.json, stones.json (lawn.py keeps grass off them)
Built with the film's own fence builder (film/fence.py, film/yl.py), so boards, posts, rails, wear and iron are the same."""
import bpy, sys, os, json, math, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); W_="C:/Backyard/world"; sys.path.insert(0,H+"/film"); bpy.ops.wm.read_factory_settings(use_empty=True)
from yl import *; import fence as F
from mathutils import Matrix
C=bpy.data.collections.new("YARDGATE"); bpy.context.scene.collection.children.link(C)
G0,G1=1.05,2.05                                    # along x from the fence corner at -8: opening -6.95 .. -5.95
_,latch=F.run("sidegate",(-8.,-.1),(1,0),(0,1),2.39,False,C,R(8),gate=(G0,G1),silver=.4,out=True); g=dict(F.GATE)
leaf,ir=g["leaf"],g["iron"]; piv,Xg,Zg,n=[np.array(g[k],float) for k in ("piv","Xg","Zg","n")]; n[2]=0
F.run("fence_front",(-8.,-9.4),(0,1),(1,0),9.28,False,C,R(51),{17:"short",40:"new"},silver=.66,sink=((5.2,.03,.02),))
# thumb latch of the film's other gate on the far side, a forged pull on the garden side
b=Buf(); e=piv+Xg*(g["w"]-.055)+Zg*1.02; m=-n; 
tube(b,[e+m*(.012+.034*math.sin(math.pi*t))+Zg*(.085-.17*t) for t in np.linspace(0,1,11)],np.r_[.010,np.full(9,.0062),.010],8)
for s in (.085,-.085): box(b,e+m*.0125+Zg*s,(.030,.004,.042),np.stack([Xg,m,Zg],1),bev=.0015)
pull=b.obj("sidegate_pull",[F.iron()],C)
with bpy.data.libraries.load("C:/Backyard/scene/backyard-pov-scene/publish/YARD.blend",link=False) as (s,d): d.objects=[q for q in s.objects if q in ("YARD_gate_latch","YARD_pavers_0","YARD_pavers_1")]
O={o.name.split(".")[0]:o for o in d.objects}; lt=O["YARD_gate_latch"]; me=lt.data; Mw=np.array(lt.matrix_basis); print("BY latch",lt.matrix_world.translation[:],lt.matrix_basis.translation[:],lt.parent); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",V); V=V.reshape(-1,3)@Mw[:3,:3].T+Mw[:3,3]; q=V-[7.944,1.66,.92]      # film: n=(-1,0) d=(0,1)
at=piv+Xg*(g["w"]-.02)+Zg*1.12+n*.045; V=at+np.outer(q@np.array([-1.,0,0]),n)+np.outer(q[:,1],Xg)+np.outer(q[:,2],Zg); s_=np.linalg.det(np.stack([n,Xg,Zg]))*np.linalg.det(np.array([[-1.,0,0],[0,1,0],[0,0,1]])); lt.parent=None; lt.matrix_world=Matrix(); me.vertices.foreach_set("co",V.ravel()); me.flip_normals() if s_<0 else None; me.update(); C.objects.link(lt); lt.name="YARD_sidegate_latch"
# stepping stones: the film's own pavers, taken apart
rng=np.random.default_rng(12); st=[]; y=-.62; k=0; src=[]
for nm in ("YARD_pavers_0","YARD_pavers_1"):
    o=O[nm]; bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT"); src+=[x for x in bpy.context.selected_objects]
def box_of(o): v=np.array([o.matrix_world@x.co for x in o.data.vertices]); return v
src=[(o,box_of(o)) for o in src]; src=[(o,v) for o,v in src if np.ptp(v[:,0])>.28 and np.ptp(v[:,1])>.28]; print("BY pavers",len(src),[np.ptp(v,0).round(2).tolist() for _,v in src][:4])
while y>-9.3:
    o,v=src[int(rng.integers(len(src)))]; me=o.data.copy(); c=(v.max(0)+v.min(0))/2; x=-6.42+.10*math.sin(y*.9)+rng.normal(0,.035); a=rng.normal(0,.07); z=gz(x,y); tilt=rng.normal(0,.012,2); u=v-c; ca,sa=math.cos(a),math.sin(a); u=np.stack([u[:,0]*ca-u[:,1]*sa,u[:,0]*sa+u[:,1]*ca,u[:,2]+u[:,0]*tilt[0]+u[:,1]*tilt[1]],1); w=u+[x,y,z+.018-np.ptp(v[:,2])/2+.004]; me.vertices.foreach_set("co",w.ravel()); me.update(); p=bpy.data.objects.new(f"YARD_side_stone_{k:02d}",me); C.objects.link(p); p["ue_join"]="YARD_side_stones"; st.append(dict(x=x,y=y,a=a,hx=float(np.ptp(v[:,0])/2),hy=float(np.ptp(v[:,1])/2))); y-=.66+rng.normal(0,.03); k+=1
for o,_ in src: bpy.data.objects.remove(o)
json.dump(st,open(H+"/stones.json","w"))
for o in (leaf,ir,lt,pull): o["solo"]=1
for o in list(C.objects)+[q for c in C.children for q in c.objects]:
    if not o.name.startswith("YARD"): o.name="YARD_"+o.name
hin=(piv+n*.036).round(4).tolist(); json.dump(dict(doors=[dict(id="YARD_sidegate",hinge=hin,open=-100,parts=[leaf.name,ir.name,lt.name,pull.name],kind="gate",prompt="Open the gate",weight=1.1)]),open(W_+"/doors/YARD.json","w"),indent=1)
print("BY gate hinge",hin,"width",round(float(g["w"]),3),"objects",[(o.name,len(o.data.polygons)) for o in bpy.data.objects if o.users_collection][:12],"stones",len(st))
bpy.context.scene.render.resolution_x=1280; bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=W_+"/blend/YARDGATE.blend",compress=True)
