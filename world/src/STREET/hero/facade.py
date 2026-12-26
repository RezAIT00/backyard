"""facade.py HOUSE S|E x0 x1 z0 z1 OUT : draws the front (S) or the right side (E) of a cached house straight on: wall texture x painted colour x plain sun. No queue"""
import sys,pickle,numpy as np; H="C:/Backyard/world/src/STREET"; sys.path[:0]=[H,H+"/../.."]; from PIL import Image
id,face,x0,x1,z0,z1,out=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7]),sys.argv[7]; Wd=1500; S=Wd/(x1-x0); Ht=int((z1-z0)*S)
h=pickle.load(open(f"{H}/cache/{id}.pkl","rb"))
T=(np.asarray(Image.open("C:/Backyard/assets/STREET/STREET_wallbrick_base.png").convert("RGB").resize((1024,1024),Image.LANCZOS),float)/255)**2.2
img=np.zeros((Ht,Wd,3))+(.35,.5,.8); zb=np.full((Ht,Wd),1e9); sun=np.array([-.35,-.65,.68]) if face=="S" else np.array([.65,-.35,.68]); view=np.array([0,-1,0]) if face=="S" else np.array([1,0,0])
for m in (h.B,h.W,h.R):
    inv=np.array(list(m.keys),object)
    for lst,K in ((m.q,4),(m.t,3)):
        gl=m.keys.get("glass",-1)
        for P,n,uv,c,k in lst:
            g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ok=((g@view)>0)&(k!=gl); P,uv,c,k,g=P[ok],uv[ok],c[ok],k[ok],g[ok]; g=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12); lit=.35+.75*np.maximum(0,g@sun)
            X=P[...,0] if face=="S" else P[...,1]; Y=P[...,1] if face=="S" else -P[...,0]; U=(X-x0)*S; V=(z1-P[...,2])*S; br=np.array([str(a) in("brick","brick_red") for a in inv])[k]; dk=np.array([False for a in inv])[k]
            for tri in ((0,1,2),)+(((0,2,3),) if K==4 else ()):
                u,v,y=U[:,tri],V[:,tri],Y[:,tri]; a0,a1,b0,b1=np.floor(u.min(1)).astype(int),np.ceil(u.max(1)).astype(int),np.floor(v.min(1)).astype(int),np.ceil(v.max(1)).astype(int)
                for i in np.flatnonzero((a1>0)&(a0<Wd)&(b1>0)&(b0<Ht)):
                    A0,A1,B0,B1=max(a0[i],0),min(a1[i],Wd),max(b0[i],0),min(b1[i],Ht)
                    if A1<=A0 or B1<=B0: continue
                    px,py=np.meshgrid(np.arange(A0,A1)+.5,np.arange(B0,B1)+.5); d=(v[i,1]-v[i,2])*(u[i,0]-u[i,2])+(u[i,2]-u[i,1])*(v[i,0]-v[i,2])
                    if abs(d)<1e-9: continue
                    w0=((v[i,1]-v[i,2])*(px-u[i,2])+(u[i,2]-u[i,1])*(py-v[i,2]))/d; w1=((v[i,2]-v[i,0])*(px-u[i,2])+(u[i,0]-u[i,2])*(py-v[i,2]))/d; w2=1-w0-w1; q=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
                    if not q.any(): continue
                    yy=w0*y[i,0]+w1*y[i,1]+w2*y[i,2]; zz=zb[B0:B1,A0:A1]; q&=yy<zz
                    if not q.any(): continue
                    zz[q]=yy[q]; w=np.stack([w0[q],w1[q],w2[q]],1); C=w@c[i][list(tri)]
                    if br[i]: t=w@uv[i][list(tri)]/3.41328; C=C*T[((1-t[:,1]%1)*1023).astype(int),((t[:,0]%1)*1023).astype(int)]
                    pass
                    img[B0:B1,A0:A1][q]=C*lit[i]
Image.fromarray((np.clip(img*1.6,0,1)**(1/2.2)*255).astype(np.uint8)).save(out,quality=92); print(out,Wd,Ht)
