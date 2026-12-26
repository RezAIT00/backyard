"""closeup.py [plants] [yard]: things the film only saw from afar and the walker sees from half a metre. Last step after leaves.py, petiole.py, chips.py (plants) and settle.py (yard).
plants: grass plumes = hundreds of small glumes on hair-thin twigs instead of 20 flat triangles; box = sprigs with single oval leaves instead of one cut-out picture. Flags "plume", "boxleaf" in PLANTS.json
yard: leaves on shed roof, gutter and patio = real leaf meshes (LITTER) in the place of the squares; shed board that stood 15 cm out of the roof is gone; tins and bottles on the shed's window sill with rust, labels and drips"""
import json,numpy as np,sys,os,time; from scipy.spatial import cKDTree; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import bywrite as W; E=W.EXP+"/"; F=np.array([.01,-.01,.01]); nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); rng=np.random.default_rng(77); t0=time.time()
def comps(T,n,P=None):
    if P is not None: k=np.unique(np.round(P/.04).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1); T=k[T]; n=k.max()+1
    l=cc(sp.coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(n,n)),directed=False)[1]; return l[T[:,0]],(l[k] if P is not None else l)
def perp(a): u=nrm(np.cross(a,np.where(abs(a[...,2:])<.9,[0,0,1.],[1.,0,0]))); return u,np.cross(a,u)
def plume(V,uv,col):
    """V all points of one old plume (cm) -> triangles (n,3,3), normals, uv, colours"""
    c=V.mean(0); a=np.linalg.eigh((V-c).T@(V-c))[1][:,2]; a*=np.sign(a[2]) or 1; s=(V-c)@a; s0,s1=np.percentile(s,[1,99]); L=s1-s0; k=np.clip(((s-s0)/L*6).astype(int),0,5); m=np.array([V[k==i].mean(0) if (k==i).any() else c+a*(s0+L*(i+.5)/6) for i in range(6)]); q=np.polyfit((np.arange(6)+.5)/6,m,2); ax=lambda u:q[0]*u[:,None]**2+q[1]*u[:,None]+q[2]
    n=int(20*L); nb=max(int(L*2.2),8); bu=np.sort(rng.uniform(0,.97,nb)); ba=np.arange(nb)*2.4+rng.normal(0,.4,nb); bl=rng.uniform(1.6,3.4,nb)*(1-bu*.62)*(.55+.45*np.minimum(bu/.12,1)); i=rng.integers(0,nb,n); f=rng.random(n)**.75      # side twigs, glumes sit along them
    T0=nrm(ax(bu+.01)-ax(bu-.01)); u,v=perp(T0); rad=np.cos(ba)[:,None]*u+np.sin(ba)[:,None]*v; bd=nrm(T0+rad*rng.uniform(.18,.42,(nb,1))); b0=ax(bu); base=b0[i]+bd[i]*(bl[i]*f)[:,None]+rng.normal(0,.09,(n,3)); d=nrm(bd[i]+rng.normal(0,.22,(n,3))); w,x=perp(d); th=rng.uniform(0,6.283,n)[:,None]; w=w*np.cos(th)+x*np.sin(th); l=rng.uniform(.5,.85,n)[:,None]; hw=rng.uniform(.055,.085,n)[:,None]; mid=base+d*l*.42
    A=[np.stack([base,mid+w*hw,base+d*l],1),np.stack([base,base+d*l,mid-w*hw],1)]; aw=rng.random(n)<.6; e=base+d*l*.8; A.append(np.stack([e+w*.014,e-w*.014,e+nrm(d+rng.normal(0,.2,(n,3)))*rng.uniform(.6,1.2,n)[:,None]],1)[aw]); bw=perp(bd)[0]; A.append(np.stack([b0-bw*.02,b0+bw*.02,b0+bd*bl[:,None]],1)); z=np.linspace(0,1,9); p=ax(z); r=.075*(1-z*.6)[:,None]; uu,vv=perp(nrm(np.gradient(p,axis=0))); ring=[p+r*(np.cos(g)*uu+np.sin(g)*vv) for g in (0,2.09,4.19)]
    for g in range(3): a0,a1=ring[g],ring[(g+1)%3]; A+=[np.stack([a0[:-1],a1[:-1],a1[1:]],1),np.stack([a0[:-1],a1[1:],a0[1:]],1)]
    X=np.concatenate(A); g=nrm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])); ce=X.mean(1); near=ax(np.clip(((ce-c)@a-s0)/L,0,1)); out=nrm(ce-near); g*=np.sign((g*out).sum(1))[:,None]+((g*out).sum(1)==0)[:,None]; N=nrm(g*.6+out*.6+[0,0,.15]); j=rng.integers(0,len(uv),len(X)); co=np.repeat((col[j]*np.r_[1,1,1,1])[:,None],3,1); co[...,:3]*=rng.uniform(.8,1.15,(len(X),1,1)); return X,np.repeat(N[:,None],3,1),np.repeat(uv[j].mean(1)[:,None],3,1),co
def sprig(V,uv,col,bush):
    """one box sprig: rachis and pairs of oval leaves, each turned by a quarter"""
    c=V.mean(0); e=np.linalg.eigh((V-c).T@(V-c))[1]; a=e[:,2]; a=a*(np.sign(a@(c-bush)) or 1); nn=e[:,0]; s=(V-c)@a; b=c+a*s.min(); L=np.ptp(s); k=max(int(L/.62),4); u=(np.arange(k)+rng.uniform(.3,.6))/k; X=[];N=[];U=[];C=[]; sd=np.cross(nn,a)
    for i,t in enumerate(u):
        for q in (1,-1):
            r=(sd if i%2==0 else nn)*q; r=nrm(r+rng.normal(0,.22,3)); d=nrm(a*rng.uniform(.55,1.)+r); n=nrm(np.cross(np.cross(d,a),d)); n=n if n@a>0 else -n; w=np.cross(n,d); l=rng.uniform(1.25,1.75)*(1-.38*max(t-.55,0)/.45)*(.8+.2*min(t*4,1)); h=l*rng.uniform(.27,.33); p=b+a*t*L*.96; cup=h*rng.uniform(.15,.5); bend=l*rng.uniform(-.10,.04)
            P=np.array([p+d*.06,p+d*l*.34+w*h+n*cup,p+d*l*.70+w*h*.86+n*(cup+bend*.5),p+d*l+n*bend,p+d*l*.70-w*h*.86+n*(cup+bend*.5),p+d*l*.34-w*h+n*cup,p+d*l*.52+n*bend*.2]); f=[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)]; pn=np.stack([n,n-w*.45,n-w*.4,n,n+w*.4,n+w*.45,n]); j=rng.integers(0,len(uv)); cc_=col[j]*np.r_[np.full(3,rng.uniform(.78,1.2)),1]
            for z in f: X.append(P[list(z)]); N.append(nrm(pn[list(z)])); U.append(uv[j]*.35+uv[j].mean(0)*.65); C.append(np.repeat(cc_[None],3,0))
    return np.array(X),np.array(N),np.array(U),np.array(C),(b,b+a*L*.93)
if "plants" in sys.argv:
    J=json.load(open(E+"PLANTS.json")); f=open(E+"PLANTS.bin","rb"); g=open(E+"PLANTS.new","wb"); assert J.get("petiole") and not J.get("plume")
    for m in J["meshes"]:
        nv,nt,nuv=m["nv"],m["nt"],m.get("nuv",1); f.seek(m["off"]); rd=lambda n,t=np.float32:np.frombuffer(f.read(n*4),t); P=rd(nv*3).reshape(-1,3); T=rd(nt*3,np.int32).reshape(-1,3); N=rd(nt*9).reshape(-1,3,3); U=[rd(nt*6).reshape(-1,3,2) for _ in range(nuv)]; C=rd(nt*12).reshape(-1,3,4); S=rd(nt,np.int32); m["off"]=g.tell()
        ip=[i for i,s in enumerate(m["slots"]) if s[1] in ("PLANTS_plume","PLANTS_box")]; iv=[i for i,s in enumerate(m["slots"]) if s[0]=="vc"]
        if ip and nt>300 and nuv==1:
            k=S==ip[0]; box=m["slots"][ip[0]][1]=="PLANTS_box"; lt,_=comps(T[k],nv); Tk,Uk,Ck=T[k],U[0][k],C[k]; o=np.argsort(lt,kind="stable"); u,s=np.unique(lt[o],return_index=True); G=np.split(o,s[1:]); R=[]; ST=[]
            if not box:      # pieces of the same plume: close and in line
                pt=[P[np.unique(Tk[q])] for q in G]; al=np.concatenate(pt); ow=np.repeat(np.arange(len(pt)),[len(q) for q in pt]); pr=cKDTree(al).query_pairs(1.1,output_type="ndarray"); x,y=ow[pr[:,0]],ow[pr[:,1]]; l=cc(sp.coo_matrix((np.ones(len(x)),(x,y)),shape=(len(pt),)*2),directed=False)[1]; n_=0
                for q in range(l.max()+1):
                    i=np.nonzero(l==q)[0]; V=np.concatenate([pt[j] for j in i]); tr=np.concatenate([G[j] for j in i])
                    if np.linalg.norm(np.ptp(V,axis=0))<7: continue
                    R.append(plume(V.astype(float),Uk[tr],Ck[tr].mean(1))); n_+=1
                m["shape"]=0; print(m["name"],"plumes",n_,"triangles",k.sum(),"->",sum(len(r[0]) for r in R),"longest cm",round(max(np.linalg.norm(np.ptp(r[0].reshape(-1,3),axis=0)) for r in R),1))
            else:
                bush=np.array([P[:,0].mean(),P[:,1].mean(),P[:,2].min()+.3*np.ptp(P[:,2])])
                for q in G: r=sprig(P[np.unique(Tk[q])].astype(float),Uk[q],Ck[q].mean(1),bush); R.append(r[:4]); ST.append(r[4])
                print(m["name"],"sprigs",len(G),"triangles",k.sum(),"->",sum(len(r[0]) for r in R))
            X,NN,UU,CC=[np.concatenate(z) for z in zip(*R)]; sl=np.full(len(X),ip[0],np.int32)
            if ST and iv:      # the rachis
                A,B=np.array([z[0] for z in ST]),np.array([z[1] for z in ST]); d=nrm(B-A); p,q=perp(d); r=[p*np.cos(h)+q*np.sin(h) for h in (0,2.0944,4.1888)]; Y=[];M=[]
                for h in range(3): a0,a1=r[h],r[(h+1)%3]; Y+=[np.stack([A+a0*.07,A+a1*.07,B+a1*.035],1),np.stack([A+a0*.07,B+a1*.035,B+a0*.035],1)]; M+=[np.stack([a0,a1,a1],1),np.stack([a0,a1,a0],1)]
                Y,M=np.concatenate(Y),np.concatenate(M); c3=np.broadcast_to(np.array([.40,.45,.22,.6]),(len(Y),3,4)); X,NN,UU,CC,sl=np.concatenate([X,Y]),np.concatenate([NN,M]),np.concatenate([UU,np.zeros((len(Y),3,2))]),np.concatenate([CC,c3]),np.r_[sl,np.full(len(Y),iv[0],np.int32)]
            fl=np.sign((nrm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]))*N.mean(1)).sum(1).mean()); w=np.sign((np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])*NN.mean(1)).sum(1)); z=w!=fl; X[z],NN[z],UU[z],CC[z]=X[z][:,::-1],NN[z][:,::-1],UU[z][:,::-1],CC[z][:,::-1]
            T=np.concatenate([T[~k],nv+np.arange(len(X)*3).reshape(-1,3)]); P=np.concatenate([P,X.reshape(-1,3)]); N=np.concatenate([N[~k],NN]); U=[np.concatenate([U[0][~k],UU])]; C=np.concatenate([C[~k],np.clip(CC,0,1)]); S=np.concatenate([S[~k],sl]); q,i=np.unique(T,return_inverse=True); P=P[q]; T=i.reshape(-1,3); m["nv"],m["nt"]=len(P),len(T); m["size"]=(np.ptp(P,axis=0)*.01).tolist()
        [g.write(np.ascontiguousarray(a,dtype=t).tobytes()) for a,t in [(P,np.float32),(T,np.int32),(N,np.float32)]+[(x,np.float32) for x in U]+[(C,np.float32),(S,np.int32)]]
    f.close(); g.close(); J["plume"]=J["boxleaf"]=1; json.dump(J,open(E+"PLANTS.json","w")); os.replace(E+"PLANTS.new",E+"PLANTS.bin"); print("plants s",round(time.time()-t0))
if "yard" in sys.argv:
    J=json.load(open(E+"YARD.json")); f=open(E+"YARD.bin","r+b"); R={m["name"]:m for m in J["meshes"]}; L=json.load(open(E+"LITTER.json")); assert not L.get("closeup"); put={}
    def rd(m): f.seek(m["off"]); P=(np.frombuffer(f.read(m["nv"]*12),np.float32).reshape(-1,3)+np.array(m["at"],np.float32))*F; return P.astype(float),np.frombuffer(f.read(m["nt"]*12),np.int32).reshape(-1,3)
    def wr(m,P): f.seek(m["off"]); f.write((P/F-np.array(m["at"],np.float64)).astype(np.float32).tobytes())
    M={q["name"]:q for q in L["meshes"]}; maple=[n for n in M if n.startswith("TREES_fallen_") and "twig" not in n and "birch" not in n]; birch=[n for n in M if "fallen_birch" in n]
    for n,sh in (("YARD_shed_leaves",.45),("YARD_patio_leaves",.6)):
        m=R[n]; P,T=rd(m); _,lv=comps(T,len(P),P*100); k=0
        for p in np.unique(lv):
            V=P[lv==p]; c=V.mean(0); w,e=np.linalg.eigh((V-c).T@(V-c)); a=e[:,0]*(np.sign(e[2,0]) or 1); size=np.linalg.norm(np.ptp(V,axis=0)); bi=rng.random()<sh; q=rng.choice(birch if bi else maple); s=rng.uniform(.8,1.15) if bi else np.clip(size*1.5/max(M[q]["size"][:2]),.42,.8); a=nrm(a+[0,0,.35]); x=nrm(np.cross(a,[.3,.9,.1])); y=np.cross(a,x); h=rng.uniform(0,6.283); X=np.stack([x*np.cos(h)+y*np.sin(h),y*np.cos(h)-x*np.sin(h),a],1); A=np.eye(4); A[:3,:3]=X*s; A[:3,3]=c-a*max(((V-c)@a).max()*.6,.002); put.setdefault(q,[]).append(A); k+=1
        wr(m,np.array([6.3,14.9,.4] if "shed" in n else [2.5,2.1,-.6])+(P-P.mean(0))*.002); print(n,"->",k,"real leaves")
    m=R["YARD_shed_boards"]; P,T=rd(m); _,lv=comps(T,len(P),P*100); n=0
    for p in np.unique(lv):
        q=P[lv==p]
        if np.ptp(q[:,0])<.06 and q[:,2].min()>1.56 and np.ptp(q[:,1])>1: P[lv==p]=np.array([6.3,14.9,.3])+(q-q.mean(0))*.002; n+=1
    wr(m,P); print("boards out of the roof removed",n)
    m=R["YARD_shed_sill_tins"]; P,T=rd(m); wr(m,np.array([6.3,14.9,.3])+(P-P.mean(0))*.002); f.close()
    B=np.diag([1.,-1.,1.,1.])
    for n,A in put.items():
        X=B@np.array(A)@B; X[:,:3,3]*=100; a=np.fromfile(E+n+".inst",np.float32).reshape(-1,4,4); b=X.astype(np.float32); b=b.transpose(0,2,1) if abs(a[0,3,:3]).max()>1 else b; np.concatenate([a,b]).tofile(E+n+".inst"); np.concatenate([np.fromfile(E+n+".cust",np.float32),rng.random(len(A)).astype(np.float32)]).tofile(E+n+".cust"); M[n]["inst"]=len(a)+len(A)
    # tins: turned shapes, 48 sides, a point every 2.5 mm, everything in the vertex colour
    def vn(x,y,sd):
        g=np.random.default_rng(sd).random((64,64)); i,j=np.floor(x).astype(int),np.floor(y).astype(int); a,b=x-i,y-j; a,b=a*a*(3-2*a),b*b*(3-2*b); return (g[i%64,j%64]*(1-a)+g[(i+1)%64,j%64]*a)*(1-b)+(g[i%64,(j+1)%64]*(1-a)+g[(i+1)%64,(j+1)%64]*a)*b
    fb=lambda x,y,sd:.5*vn(x,y,sd)+.3*vn(x*2.1,y*2.1,sd+1)+.2*vn(x*4.3,y*4.3,sd+2); PP=[];TT=[];CO=[]
    def lathe(c,pro,color,n=48,step=.0025):
        pro=np.array(pro,float); d=np.linalg.norm(np.diff(pro,axis=0),axis=1); q=np.concatenate([np.stack([np.linspace(pro[i,k],pro[i+1,k],max(int(np.ceil(d[i]/step)),1),endpoint=False) for k in (0,1)],1) for i in range(len(d))]+[pro[-1:]]); th=np.arange(n)/n*6.28318; R_,Z=np.meshgrid(q[:,0],th,indexing="ij")[0],np.repeat(q[:,1][:,None],n,1); Th=np.repeat(th[None],len(q),0); X=np.stack([c[0]+R_*np.cos(Th),c[1]+R_*np.sin(Th),c[2]+Z],-1); i,j=np.meshgrid(np.arange(len(q)-1),np.arange(n),indexing="ij"); a,b,cc2,dd=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j; t=np.concatenate([np.stack([a,b,cc2],-1).reshape(-1,3),np.stack([a,cc2,dd],-1).reshape(-1,3)]); o=sum(len(p) for p in PP); PP.append(X.reshape(-1,3)); TT.append(t+o); CO.append(np.clip(color(Th.ravel(),Z.ravel(),R_.ravel()),0,1))
    mix=lambda a,b,k:np.asarray(a)*(1-k[:,None])+np.asarray(b)*k[:,None]; full=lambda c,n:np.tile(np.array(c,float),(n,1)); ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    def rust(C,t,z,a,sd): k=ss(1-a,1-a+.12,fb(t*5+3,z*90,sd)); return mix(C,mix([.30,.15,.08],[.46,.26,.13],fb(t*14,z*260,sd+9)),k)
    def paint(t,z,r):      # paint tin: bare tin rim, printed band, blue-green drips of the shed's paint
        C=full([.58,.58,.56],len(t)); C=mix(C,[.80,.77,.66],((z>.014)&(z<.098)&(r>.05)).astype(float)); C=mix(C,[.20,.35,.42],((z>.040)&(z<.072)&(r>.05)&(np.cos(t-3.4)>-.1)).astype(float)); dl=.03+.075*vn(t*4.5,t*0,5)**2*2; C=mix(C,[.38,.55,.56],((z>.112-dl)&(vn(t*9,t*0+3,6)>.45)).astype(float)); C=rust(C,t,z,.30,20); return C*(.82+.25*fb(t*9,z*200,31))[:,None]
    def bottle(t,z,r):      # brown bottle with a torn label and dust on the shoulder
        C=full([.20,.115,.05],len(t)); lb=((z>.045)&(z<.115)&(np.cos(t-3.0)>-.35+.2*vn(z*160,t*0,8))).astype(float); C=mix(C,[.76,.70,.55],lb); C=mix(C,[.45,.17,.12],lb*((z>.092)&(z<.103))); C=mix(C,[.25,.22,.2],lb*((z>.055)&(z<.083)&(np.modf(z*230)[0]<.35)&(vn(t*30,z*230//1,3)>.35))); return mix(C,[.52,.48,.40],.30*ss(.12,.16,z)+.12*fb(t*7,z*120,41))
    def jar(t,z,r): C=full([.50,.30,.17],len(t)); C=rust(C,t,z,.72,50); C=mix(C,[.60,.60,.57],ss(.62,.72,fb(t*4,z*70,52))); return C*(.7+.45*fb(t*12,z*300,53))[:,None]*np.where((r<.030)&(z>.02),.45,1.)[:,None]
    def oil(t,z,r): C=full([.55,.13,.09],len(t)); b=(z>.05)&(z<.10); C=mix(C,[.80,.74,.58],b.astype(float)); C=mix(C,[.12,.12,.14],(b&(abs(z-.075)<.008)&(np.cos(t-3.2)>.2)).astype(float)); C=rust(C,t,z,.38,60); return C*(.8+.25*fb(t*9,z*200,61))[:,None]
    def pot(t,z,r): C=mix([.58,.31,.20],[.66,.42,.30],fb(t*6,z*110,70)); C=mix(C,[.74,.68,.58],ss(.55,.75,fb(t*3+5,z*50,71))*.7); return C*np.where((r<.034)&(z>.01),.42,1.)[:,None]
    z0=.757; can=lambda R,h,rim=.002:[(0,0),(R-.002,0),(R,.002),(R+rim,.004),(R,.006),(R,h-.006),(R+rim,h-.003),(R+rim*.5,h),(R-.004,h),(R-.006,h-.005),(R-.012,h-.005),(R-.013,h-.003),(0,h-.003)]
    lathe((5.196,15.30,z0),can(.054,.118),paint); lathe((5.19,15.03,z0),[(0,0),(.028,0),(.030,.003),(.030,.118),(.026,.137),(.014,.152),(.0115,.160),(.0115,.186),(.0135,.187),(.0135,.198),(0,.199)],bottle)
    lathe((5.214,15.42,z0),[(0,0),(.034,0),(.036,.002),(.036,.118),(.030,.128),(.012,.134),(.010,.150),(.010,.166),(0,.167)],oil); lathe((5.231,14.90,z0),[(0,0),(.046,0),(.048,.003),(.048,.112),(.050,.114),(.048,.117),(.045,.114),(.045,.090),(0,.088)],jar); lathe((5.215,15.165,z0),[(0,0),(.026,0),(.037,.052),(.041,.052),(.043,.070),(.038,.070),(.036,.054),(.026,.012),(0,.012)],pot); lathe((5.217,15.163,z0+.013),[(0,0),(.026,0),(.037,.052),(.041,.052),(.043,.070),(.038,.070),(.036,.054),(.026,.012),(0,.012)],pot)
    for a,b,h,c1 in ((.35,.02,.175,[.52,.36,.20]),(-.4,.25,.160,[.32,.30,.29]),(.1,-.42,.185,[.62,.50,.33])):      # brushes and a stick in the tin
        o=np.array([5.231,14.90,z0+.05]); e=o+np.array([a*.09,b*.09,h-.05]); d=(e-o)/np.linalg.norm(e-o); u=np.cross(d,[1,0,0]); u/=np.linalg.norm(u); v=np.cross(d,u); n=12; s=np.linspace(0,1,30); ra=.0045+.0035*np.sin(s*3.1)**2; X=(o+d*np.linalg.norm(e-o)*s[:,None])[:,None]+ra[:,None,None]*(np.cos(np.arange(n)/n*6.283)[None,:,None]*u+np.sin(np.arange(n)/n*6.283)[None,:,None]*v); i,j=np.meshgrid(np.arange(29),np.arange(n),indexing="ij"); A,B_,C_,D=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j; ofs=sum(len(p) for p in PP); PP.append(X.reshape(-1,3)); TT.append(np.concatenate([np.stack([A,B_,C_],-1).reshape(-1,3),np.stack([A,C_,D],-1).reshape(-1,3),[[29*n,29*n+k,29*n+k+1] for k in range(1,n-1)]])+ofs); q=np.repeat(s,n); CO.append(np.array(c1)*(.7+.5*fb(q*40,np.tile(np.arange(n),30)*.5,80))[:,None])
    gx,gy=np.meshgrid(np.linspace(5.108,5.30,50),np.linspace(14.62,15.62,260),indexing="ij"); n=len(gx.ravel()); i,j=np.meshgrid(np.arange(49),np.arange(259),indexing="ij"); a=i*260+j; ofs=sum(len(p) for p in PP); PP.append(np.stack([gx,gy,np.full_like(gx,z0)],-1).reshape(-1,3)); TT.append(np.concatenate([np.stack([a,a+260,a+261],-1).reshape(-1,3),np.stack([a,a+261,a+1],-1).reshape(-1,3)])+ofs); CO.append(np.clip(mix([.42,.35,.27],[.60,.54,.45],fb(gx.ravel()*190,gy.ravel()*14,90))*(.72+.5*fb(gx.ravel()*60,gy.ravel()*60,91))[:,None],0,1))      # the board, dusty
    P=np.concatenate(PP); T=np.concatenate(TT); col=np.c_[np.concatenate(CO),np.ones(len(P))]; c0=np.array([5.2,15.1,.757])
    N=np.zeros_like(P); fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); [np.add.at(N,T[:,k],fn) for k in range(3)]; N=nrm(N)
    tmp=W.Area("CLOSEUP"); tmp.mesh("YARD_sill_things",P-c0,T,N=N,col=col,slots=[("soilbit","sill")],at=c0); tmp.done(); b=open(E+"CLOSEUP.bin","rb").read(); g=open(E+"LITTER.bin","ab"); q=tmp.J["meshes"][0]; q["off"]=g.tell(); g.write(b); g.close(); L["meshes"].append(q); L["closeup"]=1; json.dump(L,open(E+"LITTER.json","w")); os.remove(E+"CLOSEUP.bin"); os.remove(E+"CLOSEUP.json"); print("sill things",len(T),"triangles; yard s",round(time.time()-t0))
