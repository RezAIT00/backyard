"""stones.py: single stones out of the rock scans, made upright (thinnest way up) and long side = 1 -> assets/mill/stones.npz (Pi Ti Ni Ui = mesh, Hi = few points round it for the physics, pic = picture, size)"""
import numpy as np; from scipy.spatial import ConvexHull; R="C:/Backyard/assets/mill/"; o={}; n=0; sz=[]; pic=[]
for k in "GCEFHJ":
    D=np.load(R+f"rock{k}.npz",allow_pickle=True)
    for b in np.unique(D["OB"]):
        if k=="F" and b not in(1,3,5): continue
        m=D["OB"]==b; T=D["T"][m]; q,i=np.unique(T,return_inverse=True); P=D["P"][q].astype(float); T=i.reshape(-1,3); N=D["N"][m]; h=P[ConvexHull(P).vertices]; c=(h.min(0)+h.max(0))/2; w,V=np.linalg.eigh(np.cov((h-h.mean(0)).T)); V=V[:,::-1]; V[:,2]*=np.sign(np.linalg.det(V)); P=(P-c)@V; N=N@V; s=np.ptp(P,0).max(); P/=s; c=(P.min(0)+P.max(0))/2; P-=c; h=P[ConvexHull(P).vertices]
        d=np.random.default_rng(1).normal(size=(90,3)); h=h[np.unique((h@d.T).argmax(0))]; e=np.linalg.norm(P[T[:,1]]-P[T[:,0]],axis=1)
        o[f"P{n}"],o[f"T{n}"],o[f"N{n}"],o[f"U{n}"],o[f"H{n}"]=P.astype(np.float32),T.astype(np.int32),N.astype(np.float32),D["U"][m],h; sz.append(np.ptp(P,0)); pic.append("rock"+k); print(n,k,b,np.ptp(P,0).round(2),"tris",len(T),"hull",len(h)); n+=1
np.savez(R+"stones.npz",n=n,size=np.array(sz),pic=np.array(pic),**o)
