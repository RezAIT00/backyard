# turnp.py FILM : speed of the head turn (pixels a picture, by phase shift) per 0.25 s
import cv2,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]); p=None; V=[]
while 1:
    ok,b=c.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(b,(480,270),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)
    if p is not None: V.append(cv2.phaseCorrelate(p,g,cv2.createHanningWindow((480,270),cv2.CV_32F))[0][0]*4)
    p=g
V=np.array(V); print(sys.argv[1],len(V),' '.join(f'{i/60:.2f}:{np.median(V[i:i+15]):.0f}' for i in range(0,len(V),15) if abs(np.median(V[i:i+15]))>12))
