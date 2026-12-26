"""stand_sim.py KIND[+KIND] PLACE   (Blender) fills one crate or basket of the farm stand: the pieces sink slowly between guide walls and come to rest in a heap. -> assets/mill/stand_X_PLACE.npz kind, 4x4 matrix in the frame of the stand.   bl.sh - stand_sim.py apple crate0"""
import bpy,sys,os,numpy as np,time; from mathutils import Matrix,Quaternion; A="C:/Backyard/assets/mill/"; t0=time.time(); place=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; bpy.ops.rigidbody.world_add(); W=S.rigidbody_world; W.substeps_per_frame=12; W.solver_iterations=20; END=300; W.point_cache.frame_end=END; Z=np.load(A+"stand_static.npz",allow_pickle=True); r=np.random.default_rng(sum(map(ord,place))); D=[d for d in Z["drop"] if d[2]==place]; X0=Z["X_"+place]; hx,hy,rim=Z["in_"+place]
def ob(n,P,T,X=None,passive=True,shape="MESH",mass=.1):
    me=bpy.data.meshes.new(n); me.from_pydata(P.tolist(),[],T.tolist()); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); o.matrix_world=Matrix((np.eye(4) if X is None else X).tolist()); bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.rigidbody.object_add(type="PASSIVE" if passive else "ACTIVE"); b=o.rigid_body; b.collision_shape=shape; b.use_margin=True; b.collision_margin=.0006; b.friction=.55; b.mass=mass; b.linear_damping=.99; b.angular_damping=.7; return o
ob("s",Z["P_"+place],Z["T_"+place]); ob("floor",np.array([[-9,-9,X0[2,3]-.012],[9,-9,X0[2,3]-.012],[9,9,X0[2,3]-.012],[-9,9,X0[2,3]-.012]]),np.array([[0,1,2],[0,2,3]]))
w=np.array([[-hx,-hy],[hx,-hy],[hx,hy],[-hx,hy]]); G=np.concatenate([np.c_[w,np.full(4,rim-.02)],np.c_[w*1.0,np.full(4,rim+4.)]]); ob("guide",G@X0[:3,:3].T+X0[:3,3],np.array([q for i in range(4) for q in((i,(i+1)%4,(i+1)%4+4),(i,(i+1)%4+4,i+4))])); K=[]; items=[(d[0],float(d[3]),float(d[4])) for d in D for _ in range(int(d[1]))]; r.shuffle(items); z=rim+.04
for i,(kind,a,b) in enumerate(items):
    d=np.load(A+kind+".npz",allow_pickle=True); P,T=d["P"].astype(float),d["T"]; c=(P.max(0)+P.min(0))/2; P=P-c; s=r.uniform(a,b); e=np.ptp(P,0)*s; q=r.normal(size=4); q/=np.linalg.norm(q); lx=ly=max(e)/2
    if kind in("zucchini","cucumber"): t=r.normal()*.10+(np.pi if r.random()<.5 else 0); q=np.array([np.cos(t/2),0,0,np.sin(t/2)]); lx,ly=e[0]/2+.01,e[1]/2+.012; z+=0 if i%4 else e[2]*1.2
    else: z+=max(e)*.62 if i%2 else 0
    x=(-1 if i%2 else 1)*r.uniform(.35,1)*max(hx-lx-.004,0); y=((i//2%2)*2-1)*r.uniform(.2,1)*max(hy-ly-.004,0); L=np.eye(4); L[:3,:3]=np.array(Quaternion(q.tolist()).to_matrix())*s; L[:3,3]=(x,y,z); K.append((kind,ob(f"d{i}",P,T,X0@L,False,"CONVEX_HULL",.12),c))
S.frame_end=END
for f in range(1,END+1): S.frame_set(f)
dg=bpy.context.evaluated_depsgraph_get(); out=[]; bad=0; I=np.linalg.inv(X0)
for kind,o,c in K:
    X=np.array(o.evaluated_get(dg).matrix_world); C=np.eye(4); C[:3,3]=-c; l=(I@X)[:3,3]
    if abs(l[0])>hx+.02 or abs(l[1])>hy+.02 or l[2]<0: bad+=1; continue
    out.append((kind,X@C,l[2]))
np.savez(A+f"stand_X_{place}.npz",kind=np.array([k for k,_,_ in out]),X=np.array([x for _,x,_ in out])); print("STANDSIM",place,len(out),"left out",bad,"highest middle over the rim cm",round((max(q for *_,q in out)-rim)*100,1),"s",round(time.time()-t0,1))
