# strip.py OUT FILM FIRST N side ... : several films below each other, N pictures, 640 px at the side where things come in
import cv2,sys,numpy as np
R=[]; a=sys.argv[2:]
for f,i,n,s in zip(a[0::4],a[1::4],a[2::4],a[3::4]):
    c=cv2.VideoCapture(f); i=int(i); c.set(1,i); q=[]
    for j in range(int(n)):
        ok,b=c.read(); b=b[150:1000,1280:] if s=='r' else b[150:1000,:640]; b=cv2.resize(b,(150,200),interpolation=cv2.INTER_AREA); cv2.putText(b,str(i+j),(3,14),0,.45,(0,255,255),1); q.append(b)
    while len(q)%16: q.append(np.zeros_like(q[0]))
    R+= [np.hstack(q[k:k+16]) for k in range(0,len(q),16)]; R.append(np.full((8,2400,3),(0,0,255),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack(R))
