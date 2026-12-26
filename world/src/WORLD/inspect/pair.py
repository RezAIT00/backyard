"""pair.py FOLDER first last    two pictures over each other with their names, into FOLDER/p/"""
import sys,cv2,numpy as np,os,glob
d=sys.argv[1]; F=sorted(f for f in (glob.glob(d+'/*.jpg') or glob.glob(d+'/*.png'))); a,b=int(sys.argv[2]),int(sys.argv[3]); os.makedirs(d+'/p',exist_ok=True)
for i in range(a,min(b,len(F)),2):
    I=[]
    for f in F[i:i+2]: im=cv2.imread(f); cv2.putText(im,os.path.basename(f)[:-4],(8,30),0,1,(0,0,0),5); cv2.putText(im,os.path.basename(f)[:-4],(8,30),0,1,(0,255,255),2); I.append(im)
    cv2.imwrite(f"{d}/p/{i:03d}.jpg",np.vstack(I),[1,92])
