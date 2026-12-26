"""sheet_paint.py: picture MILL_white, rows see paintlib.py"""
from paintlib import *
for k in range(3):
    y=I(.36*k); x=0; w=I(2.60); wr=[-.1,.35,.75][k]; hf,he=I(.15),I(.025); nl=[(a+r.uniform(-.004,.004),b+r.uniform(-.006,.006)) for a in(.025,2.575) for b in(.038,.112)]
    face(y,x,hf,w,wr,nails=nl,top=.5); face(y+hf,x,he,w,wr+.7,edge=.6,top=.3); face(y+hf+he,x,hf,w,wr-.1,nails=[]); face(y+2*hf+he,x,he,w,wr+.2,edge=.6)
for k in range(2):
    for s in range(4): face(I(1.08)+s*I(.10),k*2048,I(.10),I(1.45),[.1,.5][k],foot=1)
for k in range(24): face(I(.043*k)+2,I(2.62),I(.025),I(.15),.6,edge=1.,ends=False)
for a,z in((slice(I(1.08),I(1.08)+4*I(.10)),0),): 
    for k in(0,1): x=k*2048+I(1.45); m=2048-I(1.45); B[a,x:x+m]=B[a,x-1:x]; O[a,x:x+m]=.8
save("MILL_white",sys.argv[1])
