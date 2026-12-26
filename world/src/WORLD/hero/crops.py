import cv2, numpy as np, sys
R="C:/Backyard/"; P=sys.argv[1]; K=8192/44; HV=11; I=[cv2.imread(R+f"world/hero/{P}_{k}.png",-1) for k in ("n","u1","u2")]
def crop(im,u0,v1,w): x=int(u0*K); y=int((HV-v1)*K); s=int(w*K); return cv2.resize(im[y:y+s,x:x+s,:3],(620,620),interpolation=cv2.INTER_AREA)
C=[tuple(map(float,a.split(","))) for a in sys.argv[2:]]; cv2.imwrite(R+"checks/WORLD/hero_crop.jpg",np.vstack([np.hstack([crop(i,*c) for i in I]) for c in C]))
