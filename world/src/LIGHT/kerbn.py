"""kerbn.py    pale one-pixel dots on object edges at the kerb: share of rows whose first pixel behind the dark joint has a surface more than 1.25x as bright as what lies behind it, with Nanite and without. LIGHT"""
import sys; R="C:/Backyard/"; sys.path.insert(0,R+"world/src/LIGHT"); import exrall,numpy as np
A=lambda n,k:np.ascontiguousarray(exrall.read(R+f"checks/LIGHT/kerbn/{n}_{k}.exr")["RGB"]).astype(np.float32)@np.float32([.2126,.7152,.0722])
for n in ("wide_nan1","wide_nan0"):
    P,B=A(n,"PreTonemapHDRColor"),A(n,"BaseColor"); r=[]
    for y in range(596,680): i=476+int(P[y,476:546].argmin()); j=i+1+int(np.argmax(P[y,i+1:i+6]>.5*np.median(P[y,i+5:i+10]))); r.append([P[y,j:j+2].max()/np.median(P[y,j+3:j+8]),B[y,j:j+2].max()/np.median(B[y,j+3:j+8])])
    r=np.array(r); print(n,"picture %.0f%% of rows, median %.2f   surface %.0f%%, median %.2f"%(100*(r[:,0]>1.25).mean(),np.median(r[:,0]),100*(r[:,1]>1.25).mean(),np.median(r[:,1])))
