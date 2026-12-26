"""sillset.py: scans on the board behind the shed window (instead of the turned shapes YARD_sill_things in LITTER): oil tin, oil can, two clay pots in one another, gloves, two screwdrivers. All Poly Haven, CC0. After sillscan.py + sillconv.py + shedwood.py. Always the same result, can be repeated.   python sillset.py"""
import json,os,sys,shutil,cv2,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from mend_io import wr; R=H+"/../../../"; E=R+"unreal/export/"; S=R+"checks/YARD/sill/"; Z0=.799
#    scan, x, y, turn, scale, extra height, objects to take
L=[("garden_gloves_01",5.205,14.835,100,.74,0,None),("planter_pot_clay",5.212,15.045,20,.44,0,None),("planter_pot_clay",5.2135,15.046,75,.44,.020,None),("small_oil_can_01",5.222,15.255,96,.86,0,None),("oil_tin",5.214,15.475,84,.90,0,None),("screwdrivers_02",5.140,15.050,9,.80,0,None)]
J=json.load(open(E+"YARD.json")); f=open(E+"YARD.bin","r+b"); J["meshes"]=[m for m in J["meshes"] if not m["name"].startswith("YARD_onsill_")]; base={}
for i,(n,x,y,a,s,up,_) in enumerate(L):
    D=np.load(S+n+".npz",allow_pickle=True); P,T,N,U=D["P"].astype(float)*s,D["T"],D["N"],D["U"]; a=np.radians(a); Q=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); P=P@Q.T; N=N@Q.T; c=(P.min(0)+P.max(0))/2; P=P-[c[0],c[1],0]+[x,y,Z0+up-.0006]
    for k in("base","n","orm"): shutil.copyfile(f"{S}{n}_{k}.png",f"{E}tex/YARDSILL_{n}_{k}.png")
    if n.startswith("garden_gl"):   # the maker's label off: weave from just above it, soft edge
        for k in("base","n","orm"): q=f"{E}tex/YARDSILL_{n}_{k}.png"; I=cv2.imread(q).astype(np.float32); w=np.zeros(I.shape[:2],np.float32); cv2.fillPoly(w,[np.array([[166,686],[282,712],[278,772],[164,744]])],1); w=cv2.GaussianBlur(cv2.dilate(w,np.ones((5,5))),(0,0),2.5)[...,None]; cv2.imwrite(q,np.clip(I*(1-w)+np.roll(I,82,0)*w+.5,0,255).astype(np.uint8))
    g=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); s0=np.sign(np.median((g*N.mean(1)).sum(1))); print(i,n,"x",P[:,0].min().round(3),P[:,0].max().round(3),"y",P[:,1].min().round(3),P[:,1].max().round(3),"z",P[:,2].min().round(3),P[:,2].max().round(3),"turning",s0)
    m=dict(name=f"YARD_onsill_{i}",slots=[["atlas","YARDSILL_"+n]],cscale=1,opt=dict(col=0),nuv=1); wr(f,m,P,T,N,U,np.ones((len(T),3,4)),np.zeros(len(T),np.int32)); J["meshes"].append(m)
f.close(); t=E+"YARD.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"YARD.json")
K=json.load(open(E+"LITTER.json")); n=len(K["meshes"]); K["meshes"]=[m for m in K["meshes"] if m["name"]!="YARD_sill_things"]; t=E+"LITTER.json.tmp"; json.dump(K,open(t,"w")); os.replace(t,E+"LITTER.json"); print("LITTER meshes",n,"->",len(K["meshes"]))
