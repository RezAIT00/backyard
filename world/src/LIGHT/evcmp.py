"""evcmp.py OLD NEW     two walks (folders with frames.csv): exposure at the same places, old against new, hall apart from living room and garden. LIGHT"""
import csv,sys,numpy as np
def rd(d):
    V=list(csv.DictReader(open(d+"/frames.csv"))); o=[]
    for r in V:
        try: o.append([float(r[k]) for k in("x","y","ev","m")])
        except (ValueError,KeyError,TypeError): pass
    return np.array(o)
A,B=(rd(d) for d in sys.argv[1:3]); where=lambda x,y:"hall" if -3.6<x<3.1 and -9.24<y<-5.66 else "living room, kitchen" if -5.6<x<7.4 and -5.66<=y<0 else "street, front" if y<-9.24 else "garden"
W=[where(x,y) for x,y in B[:,:2]]; R={}; sm=np.r_[0,np.sign(np.diff(np.convolve(B[:,3],np.ones(5)/5,"same")))]
for i,b in enumerate(B):
    d=np.hypot(A[:,0]-b[0],A[:,1]-b[1])+.05*np.abs(A[:,3]-b[3]); j=d.argmin()
    if d[j]<.4: R.setdefault(W[i],[]).append((A[j,2],b[2]))
for w,v in R.items(): v=np.array(v); e=v[:,1]-v[:,0]; print(f"{w:22s} {len(v):5d} frames  exposure old {np.median(v[:,0]):+.2f} new {np.median(v[:,1]):+.2f}   difference middle {np.median(e):+.2f}, 5 % to 95 % {np.percentile(e,5):+.2f} to {np.percentile(e,95):+.2f}")
