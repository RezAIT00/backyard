"""smuerr.py DIR [REF] [x0 y0 x1 y1]    pictures of one camera against the engine's reference light: brightness error in stops (blurred 1.5 px), whole picture or a part. LIGHT"""
import cv2,numpy as np,sys,glob,os; D=sys.argv[1]+"/"; ref=sys.argv[2] if len(sys.argv)>2 else "ref"; B=[int(x) for x in sys.argv[3:7]] or None
lin=lambda i:((i/255.+.055)/1.055)**2.4
def g(n): i=cv2.imread(D+n+".png").astype(np.float32); y=cv2.GaussianBlur(lin(i)@np.float32([.0722,.7152,.2126]),(0,0),1.5); return y[B[1]:B[3],B[0]:B[2]] if B else y
r=g(ref); 
for f in sorted(glob.glob(D+(ref[:-3] if ref.endswith("ref") else "")+"*.png")):
    n=os.path.basename(f)[:-4]; a=g(n); m=(r>.004)&(r<.8)&(a<.8); d=np.log2(np.maximum(a[m],1e-4)/r[m]); d0=np.median(d); print(f"{n:16s} median {d0:+.3f}  after taking that out: mean |.| {np.abs(d-d0).mean():.3f}  darkest 1 % {np.percentile(d-d0,1):+.2f} 5 % {np.percentile(d-d0,5):+.2f}  brightest 1 % {np.percentile(d-d0,99):+.2f}")
