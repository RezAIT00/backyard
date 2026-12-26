"""wall_sim.py (in Blender, bl.sh -): an old field wall without mortar, laid course by course and then left to gravity (rigid bodies between two boards that lean in). Straight along +X from 0 to L, ground at z 0 -> assets/mill/wall_NAME.npz: kind, place, quaternion (wxyz), size of every stone.
   wall_sim.py NAME L SEED H [low=a,b:h ...] [fall=N]     low: between a and b metres only h high (fallen, one climbs over there), fall = stones lying beside it"""
import bpy,sys,math,numpy as np; from mathutils import Matrix,Quaternion,Vector,Euler
R="C:/Backyard/assets/mill/"; A=sys.argv[sys.argv.index("--")+1:]; NM,L,SEED,H=A[0],float(A[1]),int(A[2]),float(A[3]); r=np.random.default_rng(SEED); LOW=[]; FALL=6
for a in A[4:]:
    if a.startswith("low="): q,h=a[4:].split(":"); x,y=q.split(","); LOW.append((float(x),float(y),float(h)))
    if a.startswith("fall="): FALL=int(a[5:])
def top(u):
    h=H*(1+.07*math.sin(u*1.7+SEED)+.05*math.sin(u*.6+2*SEED))
    for a,b,k in LOW: t=np.clip(min(u-a,b-u)/.55+.5,0,1); h=h*(1-t)+k*t
    return h
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.frame_end=300; bpy.ops.rigidbody.world_add(); W=S.rigidbody_world; W.substeps_per_frame=12; W.solver_iterations=24; W.point_cache.frame_end=300
D=np.load(R+"stones.npz"); K=int(D["n"]); hull=[]
for i in range(K):
    m=bpy.data.meshes.new(f"h{i}"); m.from_pydata(D[f"H{i}"].tolist(),[],[]); hull.append(m)
siz=D["size"]                                           # of the stone with its long side = 1: length, width, height
def passive(n,x,s,z=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=x); o=bpy.context.object; o.name=n; o.scale=s; bpy.ops.object.transform_apply(location=False,scale=True); bpy.ops.rigidbody.object_add(type="PASSIVE"); o.rigid_body.collision_shape="BOX"; o.rigid_body.friction=1.; o.rigid_body.use_margin=True; o.rigid_body.collision_margin=.001; return o
passive("ground",(L/2,0,-.5),(L+12,12,1)); B=[passive(f"b{k}",(L/2,k*.42,.72),(L+1.5,.05,1.5)) for k in(-1,1)]; [setattr(o,"rotation_euler",(k*.13,0,0)) for k,o in zip((-1,1),B)]; E=[passive(f"e{k}",((-.3 if k<0 else L+.3),0,.6),(.5,1.2,1.2)) for k in(-1,1)]
ST=[]
def stone(i,s,x,rot):
    o=bpy.data.objects.new(f"s{len(ST)}",hull[i]); S.collection.objects.link(o); o.scale=(s,)*3; o.location=x; o.rotation_mode="QUATERNION"; o.rotation_quaternion=rot; ST.append((o,i,s)); return o
flat=[i for i in range(K) if siz[i][2]<.62]; z=.03; c=0
while z<H*1.75:
    big=(.60,.86) if c==0 else (.40,.68) if z<H*.9 else (.36,.60); hh=[]
    for side in(-1,1):
        u=r.uniform(-.1,.12)
        while u<L-.1:
            i=int(r.choice(flat)) if r.random()<.8 else int(r.integers(K)); s=r.uniform(*big); thru=c>0 and r.random()<.12; l=s*(siz[i][1] if thru else siz[i][0]); um=u+l/2
            if um>L+.1: break
            if z<top(um)*1.7-.05:
                yaw=(math.pi/2 if thru else 0)+(math.pi if r.random()<.5 else 0)+r.normal(0,.08); o=stone(i,s,(um,side*(.02 if thru else max(.08,.40-s*siz[i][1]/2-.022*c)),z+s*siz[i][2]/2+r.uniform(0,.03)),(Matrix.Rotation(yaw,3,"Z")@Matrix.Rotation(math.pi if r.random()<.5 else 0,3,"X")).to_quaternion()); hh.append(s*siz[i][2])
            u+=l*.985+.004
    for _ in range(int(L*1.6)):                        # small stones between the two faces
        u=r.uniform(.1,L-.1)
        if z<top(u)*1.7-.1: i=int(r.integers(K)); stone(i,r.uniform(.14,.24),(u,r.uniform(-.07,.07),z+.12),Quaternion(r.normal(size=4)).normalized())
    z+=(np.mean(hh) if hh else .15)*1.10+.012; c+=1
for _ in range(FALL):
    a=LOW[int(r.integers(len(LOW)))] if LOW and r.random()<.75 else (0,L,0); u=r.uniform(a[0]-.4,a[1]+.4); i=int(r.integers(K)); stone(i,r.uniform(.24,.55),(u,(1 if r.random()<.62 else -1)*r.uniform(.66,1.35),.35),Quaternion(r.normal(size=4)).normalized())
for o,i,s in ST: S.view_layers[0].objects.active=o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.rigidbody.object_add(type="ACTIVE"); b=o.rigid_body; b.collision_shape="CONVEX_HULL"; b.use_margin=True; b.collision_margin=.0015; b.friction=.95; b.restitution=0; b.mass=max(1,2600*s**3*siz[i][1]*siz[i][2]*.55); b.linear_damping=.12; b.angular_damping=.35
import time; t=time.time()
for f in range(1,301): S.frame_set(f)
dg=bpy.context.evaluated_depsgraph_get(); X=[]; 
for o,i,s in ST: M=o.evaluated_get(dg).matrix_world; p,q,_=M.decompose(); X.append((i,p.x,p.y,p.z,q.w,q.x,q.y,q.z,s))
X=np.array(X); ok=(X[:,3]>-.2)&(abs(X[:,2])<2.6)&(X[:,1]>-1.5)&(X[:,1]<L+1.5); np.savez(R+f"wall_{NM}.npz",X=X[ok]); w=X[ok]; hi=[round(float(w[(w[:,1]>a)&(w[:,1]<a+1)&(abs(w[:,2])<.5),3].max(initial=0)),2) for a in range(int(L))]; print("WALL",NM,"stones",ok.sum(),"of",len(X),"top per metre",hi,"beside",int((abs(w[:,2])>.55).sum()),"s",round(time.time()-t))
