"""share of brown pixels per picture row, linear pictures of frame 471: python brown.py PNG..."""
import sys,numpy as np; from PIL import Image
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert("RGB").resize((1280,720),Image.LANCZOS),np.float32)/255; a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4); o=[]; l=[]
    for y in (470,520,570,620,670): b=a[y-25:y+25,250:1030].reshape(-1,3); o.append((b[:,0]>b[:,1]*1.02).mean()); l.append(b.mean()*100)
    print(f[-34:].ljust(34),"brown"," ".join("%.2f"%x for x in o)," light"," ".join("%.2f"%x for x in l))
