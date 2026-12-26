"""Wear fields out of real peeling paint and rust (Poly Haven scans): signed distance to the edge of what is left of the paint, so a threshold makes more or less of the same natural shapes.
-> assets/town/town_wear_wood.png  R = paint left on wood, grain along u (wood_peeling_paint_weathered, .762 m)   G = primer left (weathered_peeling_timber turned by 90 degrees, 1.1 m)   B = fine relief
-> assets/town/town_wear_metal.png R = paint left on iron (rusty_metal_04, 2 m)"""
import cv2, numpy as np
R="C:/Backyard/"; P=R+"assets/ph/"; O=R+"assets/town/town_"
def sdf(m,k):      # .5 = edge, 1 = k pixels inside, wraps round
    n=m.shape[0]; t=np.tile(m,(3,3))[n-256:2*n+256,n-256:2*n+256]; a=cv2.distanceTransform(t.astype(np.uint8),cv2.DIST_L2,5); b=cv2.distanceTransform(1-t.astype(np.uint8),cv2.DIST_L2,5); d=(a-b)[256:-256,256:-256]; return np.clip(.5+np.sign(d)*(np.abs(d)/k)**.6*.5,0,1)
def two(im,w,seed=3):
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32)*w; _,lb,ce=cv2.kmeans(np.ascontiguousarray(lab.reshape(-1,3)[::7],np.float32),2,None,(3,30,.5),3,cv2.KMEANS_PP_CENTERS); d=[np.linalg.norm(lab-c,axis=2) for c in ce]; return d,ce
a=cv2.resize(cv2.imread(P+"wood_peeling_paint_weathered/wood_peeling_paint_weathered_diff_4k.jpg") if __import__("os").path.exists(P+"wood_peeling_paint_weathered/wood_peeling_paint_weathered_diff_4k.jpg") else cv2.imread(__import__("glob").glob(P+"wood_peeling_paint_weathered/*iff*4k.jpg")[0]),(2048,2048),interpolation=cv2.INTER_AREA)
d,ce=two(a,(.35,1.3,1.6)); paint=int(np.argmin(ce[:,2])); m1=cv2.medianBlur((d[paint]<d[1-paint]).astype(np.uint8),3); print("paint left",m1.mean())
b=cv2.resize(cv2.imread(__import__("glob").glob(P+"weathered_peeling_timber/*iff*4k.jpg")[0]),(2048,2048),interpolation=cv2.INTER_AREA); b=cv2.rotate(b,cv2.ROTATE_90_CLOCKWISE); lab=cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype(np.float32); m2=cv2.medianBlur(((lab[...,2]<140)&((lab[...,0]>120)|(lab[...,1]<124))).astype(np.uint8),5); print("primer left",m2.mean())
g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32); g=g-cv2.GaussianBlur(g,(0,0),14); g=np.clip(.5+g/90,0,1)
cv2.imwrite(O+"wear_wood.png",(np.dstack([g,sdf(m2,60),sdf(m1,60)])*255).astype(np.uint8))
c=cv2.resize(cv2.imread(__import__("glob").glob(P+"rusty_metal_04/*iff*2k.jpg")[0]),(2048,2048)); d,ce=two(c,(1,1.,1.)); pt=int(np.argmax(ce[:,0])); m3=cv2.medianBlur((d[pt]<d[1-pt]).astype(np.uint8),3); print("metal paint",m3.mean()); q=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32); q=np.clip(.5+(q-cv2.GaussianBlur(q,(0,0),14))/90,0,1); cv2.imwrite(O+"wear_metal.png",(np.dstack([q,q,sdf(m3,60)])*255).astype(np.uint8))
