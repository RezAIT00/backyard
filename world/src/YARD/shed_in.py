"""shed_in.py: what stands inside the garden shed, seen through its window (fault 31: an empty brown box). Scanned things (Megascans, Fab licence: only inside the game, files never public), each set down on what is really under it. Flag "shedin" in YARD.json"""
import json,sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import glb; from mend_io import wr; from PIL import Image
E="C:/Backyard/unreal/export/"; J=json.load(open(E+"YARD.json")); assert not J.get("shedin"); f=open(E+"YARD.bin","r+b"); FL=-.10; H=[]; tag={}
#      scan, x, y, turn, start height (falls down from there), scale, picture size
L=[("residential_europeanrural_furniture_shelf_wood_worn_02",7.305,14.98,90,None,1.,1024),
   ("industrial_construction_bucket_paint_plastic_worn_02",7.30,15.33,40,1.3,.82,1024),("industrial_construction_bucket_plasic_paint",7.27,15.02,200,1.3,1.,512),("old_wooden_box",7.30,14.70,78,1.3,1.,512),
   ("wooden_container_uei",7.31,15.22,5,.80,.95,512),("wooden_storage_box_vimrdgh",7.31,14.70,93,.80,.9,512),("wooden_crate_wlk",7.30,15.18,86,.60,.92,512),("industrial_construction_bucket_plasic_paint",7.28,14.68,20,.60,.9,512),
   ("worn_wooden_crate",6.35,15.42,-14,None,1.,1024),("dirty_plastic_crate",6.38,15.40,-6,.9,.92,512),("wooden_stool_ucs",6.55,14.62,25,None,1.,512),("industrial_construction_bucket_plasic_paint",6.56,14.63,130,.9,1.05,512)]
for i,(n,x,y,a,z,s,px) in enumerate(L):
    P,T,N,U,I=glb.load(n); a=np.radians(a); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); P=P@R.T*s+[x,y,0]; N=N@R.T
    if z is None: top=FL
    else:      # highest point under the thing's foot
        b=P[P[:,2]<.02]; lo,hi=b[:,:2].min(0)+.01,b[:,:2].max(0)-.01; top=FL
        for Q in H: k=(Q[:,0]>lo[0])&(Q[:,0]<hi[0])&(Q[:,1]>lo[1])&(Q[:,1]<hi[1])&(Q[:,2]<z); top=max(top,np.percentile(Q[k,2],97.) if k.sum()>30 else top)
    P[:,2]+=top-.001; w=np.random.default_rng(i).dirichlet((1,1,1),14); fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); up=fn[:,2]>.85*np.maximum(np.linalg.norm(fn,axis=1),1e-12); H.append((P[T[up]][:,None]*w[None,:,:,None]).sum(2).reshape(-1,3))      # only what faces up can carry something
    if n not in tag:
        t=tag[n]=f"YARDIN_{len(tag)}"; I["base"].resize((px,px),Image.LANCZOS).save(f"{E}tex/{t}_base.png"); I["n"].resize((px,px),Image.LANCZOS).save(f"{E}tex/{t}_n.png"); o=np.asarray(I["orm"].resize((px,px),Image.LANCZOS)).copy(); o[...,0]=0; Image.fromarray(o).save(f"{E}tex/{t}_orm.png")
    m=dict(name=f"YARD_in_{i:02d}",slots=[["atlas",tag[n]]],cscale=1,opt=dict(col=0)); wr(f,m,P,T,N,U,np.ones((len(T),3,4),np.float32),np.zeros(len(T),np.int32)); J["meshes"].append(m); print(m["name"],n[:34],"stands at",round(top,3),"box",P.min(0).round(2),P.max(0).round(2))
f.close(); J["shedin"]=1; json.dump(J,open(E+"YARD.json","w"))
