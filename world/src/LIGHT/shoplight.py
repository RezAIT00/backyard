"""shoplight.py [DIR]    light only: linear light / surface colour from dump1.sh shopd (white = what a white card there would show), as a sheet with the finished picture, and numbers: pools (spread of the light on the floor), upper against lower shelves, under the boards, colour. LIGHT"""
import sys; R="C:/Backyard/"; sys.path.insert(0,R+"world/src/LIGHT"); import exrall,cv2,numpy as np,json
D=sys.argv[1] if len(sys.argv)>1 else R+"checks/LIGHT/shopd"; L=np.float32([.2126,.7152,.0722]); rows=[]
import re; ev={m[1]:float(m[2]) for m in re.finditer(r"BYSHOT (\S+) .*?eye ev (-?[\d.]+)",open(R+"unreal/tools/shots_shopd.log",errors="replace").read())}
print("view      ev   light on surfaces, stops below the brightest tenth: p50 p25 p10 p3 | colour R/G B/G of the light | top third / middle / bottom third of the picture (median)")
for n in ("aisle","shelf","counter","veg","door"):
    try: U=np.ascontiguousarray(exrall.read(f"{D}/{n}_SceneColor.exr")["RGB"]).astype(np.float32)/2**ev.get(n,0); C=np.ascontiguousarray(exrall.read(f"{D}/{n}_BaseColor.exr")["RGB"]).astype(np.float32)
    except Exception as e: print(n,e); continue
    I=np.minimum(U,1e3)/np.maximum(C,.04); I[C.max(2)<.02]=np.nan; y=I@L; v=y[np.isfinite(y)]; q=np.percentile(v,[90,50,25,10,3]); h=y.shape[0]; m=[np.nanmedian(y[a:b]) for a,b in ((0,h//3),(h//3,2*h//3),(2*h//3,h))]; c=np.nanmedian(I.reshape(-1,3),0)
    print(f"{n:8s} {ev.get(n,0):5.2f}   "+" ".join(f"{np.log2(x/q[0]):5.1f}" for x in q[1:])+f"   | {c[0]/c[1]:.2f} {c[2]/c[1]:.2f} | "+" ".join(f"{x:.2f}" for x in m))
    g=np.nan_to_num(np.clip(I/q[0]*.75,0,1))[:,:,::-1]**(1/2.2)*255; g=cv2.resize(cv2.GaussianBlur(np.ascontiguousarray(g),(0,0),1.5),(960,540),interpolation=3); rows.append(np.hstack([cv2.resize(cv2.imread(f"{D}/{n}.png"),(960,540),interpolation=3),np.uint8(g)]))
if rows: cv2.imwrite(D+"/light.jpg",np.vstack(rows),[1,88])
