"""outward.py [write]: pieces that are inside out in the film (WORLD's "seen from behind"): corners swapped, normals turned. Closed pieces by their volume, sheets that lie (roofing felt, soil, water) by looking up. Harmless twice."""
import sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP
E=FP.E; W="write" in sys.argv; SHEET=("YARD_shed_roof","YARD_birdbath_water","PLANTS_potsoil"); SOLID=("YARD_fence_left","YARD_fence_right","YARD_fence_rear","YARD_fence_front","YARD_sidegate","YARD_wash_post","YARD_parasol_canvas","YARD_parasol_strap","YARD_sock_0","YARD_sock_1")
for A in ("YARD","YARDGATE","PLANTS"):
    J=json.load(open(E+A+".json")); f=open(E+A+".bin","r+b" if W else "rb")
    for m in J["meshes"]:
        nm=m["name"]; sh=nm.split(".")[0] in SHEET
        if not(sh or nm in SOLID): continue
        nv,nt=m["nv"],m["nt"]; nuv=m.get("nuv",1); P,T,N,U,C=FP.read(f,m); X=P[T].astype(float); n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); a=np.linalg.norm(n,axis=1)+1e-9; l=FP.pieces(P,T); k=l.max()+1; ar=np.bincount(l,a)
        up=-np.bincount(l,n[:,2])/ar      # Unreal winding: the face looks against the cross product
        c=np.stack([np.bincount(l,X.mean(1)[:,i]*a) for i in range(3)],1)/ar[:,None]; vol=np.bincount(l,(np.cross(X[:,0]-c[l],X[:,1]-c[l])*(X[:,2]-c[l])).sum(1)); bad=(up<-.3) if sh else (vol>0)&(np.abs(vol)/ar**1.5>1e-3)
        print(A,nm,"nuv",nuv,"pieces",k,"turned",int(bad.sum()),"up" if sh else "vol",(up if sh else np.sign(vol))[:6].round(2),"stored normal z",np.bincount(l,N[:,:,2].mean(1)*a)[:6].round(1) if sh else "")
        if W and bad.any():
            t=bad[l]; s=lambda B:np.where(t.reshape((-1,)+(1,)*(B.ndim-1)),B[:,[0,2,1]],B); f.seek(m["off"]+nv*12); f.write(s(T).astype(np.int32).tobytes()); N2=s(N).copy(); N2[t]*=-1; f.write(N2.astype(np.float32).tobytes()); g=f.tell(); U4=np.fromfile(f,np.float32,nt*3*2*nuv).reshape(nt,3,-1); f.seek(g); f.write(s(U4).astype(np.float32).tobytes()); g=f.tell(); f.seek(g); f.write(s(C).astype(np.float32).tobytes())
    f.close()
