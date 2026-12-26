"""Cuts single brick faces out of Poly Haven brick scans and packs them into one library: assets/town/town_bricks_{base,orm,n}.jpg + disp .npy + bricks.json {set: [[u0,v0,u1,v1, lum], ...]}   (system python)
Every brick of the hero walls is real geometry that wears one of these faces, so no wall pattern repeats."""
import cv2, numpy as np, json, os, sys
R="C:/Backyard/"; P=R+"assets/ph/"; O=R+"assets/town/town_bricks"
# name, set, how to tell mortar from brick (Lab), stretcher aspect range
SRC=[("red_brick","red",(3.,5.4)),("brick_4","red",(3.1,5.6)),("red_brick_03","dark",(2.4,4.2)),("brick_wall_001","clinker",(2.2,4.2)),("yellow_brick","buff",(2.6,5.2)),("large_red_bricks","soft",(2.1,3.4)),("brick_wall_005","worn",(2.,4.2))]
CW,CH=512,144; COLS=8; ROWS=28; SH=(ROWS*CH+64, COLS*CW)
# scans of new or wet brick are far too orange for a wall that stood in the sun for a hundred years (red over blue 5 to 7; real walls about 3)
SAT=dict(red=.66,soft=.56,dark=.85,clinker=.85,buff=.80,worn=.78)
def mute(g,s):
    l=(g[...,::-1]/255.)**2.2; y=(l@[.2126,.7152,.0722])[...,None]; return (np.clip(y+(l-y)*s,0,1)**(1/2.2)*255)[...,::-1].astype(np.uint8)
def find(name):
    im=cv2.imread(f"{P}{name}/{name}_Diffuse_4k.jpg"); d=cv2.imread(f"{P}{name}/{name}_Displacement_4k.png",cv2.IMREAD_UNCHANGED).astype(np.float32); d=d if d.ndim==2 else d[...,0]; d=cv2.resize(d,(im.shape[1],im.shape[0])); d=(d-np.percentile(d,1))/(np.percentile(d,99)-np.percentile(d,1))
    s=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA); ds=cv2.resize(d,(1024,1024),interpolation=cv2.INTER_AREA); lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(np.float32)
    # two groups by colour, depth and distance from the local height
    loc=ds-cv2.GaussianBlur(ds,(0,0),40); X=np.concatenate([lab*[.6,1.6,1.2],(loc*220)[...,None]],2).reshape(-1,4).astype(np.float32); _,lb,ce=cv2.kmeans(X,2,None,(3,30,.5),3,cv2.KMEANS_PP_CENTERS); lb=lb.reshape(1024,1024)
    m=(lb==int(np.argmax(ce[:,3]))).astype(np.uint8); m=cv2.morphologyEx(cv2.medianBlur(m,5),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,9),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=4); return im,d,m,st[1:]
def main():
    B=np.zeros((*SH,3),np.uint8); OR=np.zeros_like(B); N=np.full_like(B,128); N[...,0]=255; H=np.zeros(SH,np.float32); reg={}; k=0; dbg=[]
    per={"red_brick":52,"brick_4":34,"red_brick_03":30,"brick_wall_001":28,"yellow_brick":36,"large_red_bricks":18,"brick_wall_005":22}
    for name,st_,(a0,a1) in SRC:
        im,d,m,C=find(name); q=im.shape[1]/1024; got=[]
        for x,y,w,h,ar in C:
            if x<3 or y<3 or x+w>1021 or y+h>1021 or h<14 or not a0<w/h<a1 or ar/(w*h)<.80: continue
            got.append((ar/(w*h),x,y,w,h))
        if got: hm=np.median([g[4] for g in got]); got=[g for g in got if .72*hm<g[4]<1.3*hm]
        got.sort(reverse=True); got=got[:per[name]]; print(name,len(C),"parts ->",len(got)); v=cv2.resize(im,(1024,1024)); [cv2.rectangle(v,(x,y),(x+w,y+h),(255,255,0),2) for _,x,y,w,h in got]; dbg.append(cv2.resize(v,(512,512)))
        ro=cv2.imread(f"{P}{name}/{name}_Rough_4k.jpg",0); ao=cv2.imread(f"{P}{name}/{name}_AO_4k.jpg",0); nn=cv2.imread(f"{P}{name}/{name}_nor_dx_4k.jpg")
        ro=cv2.resize(ro,im.shape[1::-1]); ao=cv2.resize(ao,im.shape[1::-1]) if ao is not None else np.full(im.shape[:2],255,np.uint8); nn=cv2.resize(nn,im.shape[1::-1])
        for _,x,y,w,h in got:
            if k>=COLS*ROWS: break
            i=1.5; X0,X1,Y0,Y1=(int(round(t*q)) for t in (x+i,x+w-i,y+i,y+h-i)); r,c=divmod(k,COLS); cx,cy=c*CW,r*CH; f=lambda a:cv2.resize(a[Y0:Y1,X0:X1],(CW,CH),interpolation=cv2.INTER_AREA if X1-X0>CW else cv2.INTER_CUBIC)
            g=mute(f(im),SAT[st_]); B[cy:cy+CH,cx:cx+CW]=g; OR[cy:cy+CH,cx:cx+CW]=np.dstack([np.zeros((CH,CW),np.uint8),f(ro),f(ao)]); N[cy:cy+CH,cx:cx+CW]=f(nn); H[cy:cy+CH,cx:cx+CW]=f(d); H[cy:cy+CH,cx:cx+CW]-=np.median(f(d))
            lin=(g[...,::-1]/255.)**2.2; reg.setdefault(st_,[]).append([cx/SH[1],1-(cy+CH)/SH[0],(cx+CW)/SH[1],1-cy/SH[0],*[round(float(t),4) for t in lin.reshape(-1,3).mean(0)]]); k+=1
    # the same faces under old white paint: what is left follows the wear of a real painted sheet of iron
    for lib,(seed,sh) in enumerate(((4,0),(11,2))):   # two libraries: another pattern and another amount on every face
        rg=np.random.default_rng(seed); Pt=B.astype(np.float32); cov=[.0,.05,.16,.34,.62]
        def fbm(): return sum(w*(lambda q:(q-q.mean())/q.std())(cv2.GaussianBlur(rg.normal(0,1,(CH+8,CW+8)).astype(np.float32),(0,0),s*1.35,sigmaY=s))[4:-4,4:-4] for s,w in ((34,.9),(15,.62),(6.5,.42),(2.6,.26),(1.1,.15)))
        for i in range(k):
            r,c=divmod(i,COLS); h=H[r*CH:(r+1)*CH,c*CW:(c+1)*CW]; w=fbm()+1.1*np.clip((h-h.mean())/(h.std()+1e-4),-1.5,1.5); yy,xx=np.mgrid[0:CH,0:CW]; e=np.minimum(np.minimum(xx,CW-xx)*.6,np.minimum(yy,CH-yy)); w=w+.9*np.exp(-e/7.); w=w+.9*np.interp(xx+.25*yy,np.linspace(0,CW,7),rg.normal(0,1,7)); th=np.quantile(w,1-max(cov[(i+sh)%5],.004)); nz=lambda q:(lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(CH,CW)).astype(np.float32),(0,0),q)); hz=np.clip(.30+.16*nz(17)+.10*nz(1.1)-.10*np.clip((h-h.mean())/(h.std()+1e-4),-1.5,1.5),.04,.66)[...,None]; f=1-np.clip((w-th)/.22+.5,0,1)[...,None]; sl=(slice(r*CH,(r+1)*CH),slice(c*CW,(c+1)*CW)); g=Pt[sl]; lum=g.mean(2,keepdims=True); rel=lum-cv2.GaussianBlur(lum,(0,0),20)[...,None]; pa=np.clip(212+rel*.55+rg.normal(0,3)+0*g,0,255)*np.array([.93,.985,1.]); g=g*(1-hz)+np.array([168,178,182.])*hz; Pt[sl]=(g*(1-f)+pa*f)*(1-np.clip(1-np.abs(f-.5)*2,0,1)*.16)   # a thin pale film stays in the pores where the paint is gone
        cv2.imwrite(R+f"assets/town/town_bricks{'pq'[lib]}_base.jpg",np.clip(Pt,0,255).astype(np.uint8),[1,95])
    cv2.imwrite(O+"_base.jpg",B,[1,95]); cv2.imwrite(O+"_orm.jpg",OR,[1,93]); cv2.imwrite(O+"_n.jpg",N,[1,95]); np.save(R+"world/src/TOWN/hero/bricks_disp.npy",cv2.resize(H,(SH[1]//8,SH[0]//8),interpolation=cv2.INTER_AREA)); json.dump(reg,open(R+"world/src/TOWN/hero/bricks.json","w")); print({a:len(b) for a,b in reg.items()},k,SH); cv2.imwrite(R+"checks/TOWN/br_dbg.jpg",np.vstack([np.hstack(dbg[:4]),np.hstack(dbg[4:]+[cv2.resize(B,(512,512))]*(8-len(dbg)))]))
main()
