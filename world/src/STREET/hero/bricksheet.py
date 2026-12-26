"""Sheets for HOME fault 101: photo | ours | photo, the brick wall from 25 m and from 5 m.
python bricksheet.py [folder with u21_*.png] [out folder]   photos: checks/STREET/photos/brick (LINKS.md), only for comparison, never in the game"""
import sys,os; from PIL import Image
R="C:/Backyard/checks/STREET/"; U=sys.argv[1] if len(sys.argv)>1 else R+"hero/ue"; O=sys.argv[2] if len(sys.argv)>2 else R+"hero/sheets"
P=R+"photos/brick/"; H=760
# name, [file, crop left top right bottom in parts of the picture]
S=dict(brick_25m=[(P+"p1.jpg",(0,0,1,1)),(U+"/u21_s6_25.png",(.10,0,.90,1)),(P+"p8.jpg",(0,0,1,1))],
       brick_5m=[(P+"p2.jpg",(.12,.22,.92,.62)),(U+"/u21_s6_5.png",(.12,0,.88,1)),(P+"p1.jpg",(.28,.40,.62,.74))])
for n,l in S.items():
    if not all(os.path.exists(f) for f,_ in l): print("missing",[f for f,_ in l if not os.path.exists(f)]); continue
    a=[]
    for f,b in l:
        im=Image.open(f).convert("RGB"); w,h=im.size; im=im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h))); a.append(im.resize((round(im.width*H/im.height),H),Image.LANCZOS))
    o=Image.new("RGB",(sum(i.width for i in a)+12*(len(a)-1),H),(255,255,255)); x=0
    for i in a: o.paste(i,(x,0)); x+=i.width+12
    o.save(f"{O}/{n}.jpg",quality=92); print(f"{O}/{n}.jpg",o.size)
