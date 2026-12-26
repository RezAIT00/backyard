"""laps.py film.mp4 eye.csv out.jpg YAW_OF_THING YAW_OF_EYE y [w h zoom] [names...]   the same thing in every lap of lap.sh, enlarged. LIGHT"""
import cv2,numpy as np,csv,math,sys
f,e,o=sys.argv[1:4]; ty,ey=float(sys.argv[4]),float(sys.argv[5]); y,w,h,z=[int(v) for v in sys.argv[6:10]]; N=sys.argv[10:]
E=[(float(a["x"]),float(a["y"]),float(a["yaw"]),float(a["pitch"])) for a in csv.DictReader(open(e))]; n=len(E); L=n/len(N); c=cv2.VideoCapture(f); T=[]; d=lambda a,b:(a-b+180)%360-180
for l,nm in enumerate(N):
    r=[i for i in range(int(l*L)+150,min(n,int(l*L)+420)) if E[i][1]>9.5]; k=min(r,key=lambda i:abs(d(E[i][2],ey))); x=960-1185*math.tan(math.radians(d(ty,E[k][2]))); x0=int(min(max(0,x-w/2),1920-w)); c.set(1,k); im=c.read()[1]; q=im[y:y+h,x0:x0+w]
    g=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).astype(np.float32); s=(g-cv2.GaussianBlur(g,(0,0),1.5)).std(); q=cv2.resize(q,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC); v=d(E[k][2],E[k-1][2])*1185*math.pi/180
    print(f"{nm:14s} frame {k} at {E[k][0]:.2f} {E[k][1]:.2f} yaw {E[k][2]:.1f} turning {v:.1f} px/frame, fine detail {s:.2f}"); cv2.putText(q,f"{nm}  {k}",(8,28),0,.9,(0,0,255),2); T.append(q)
while len(T)%3: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]))
