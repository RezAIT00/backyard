"""cov.py [DIR variants...]    grocer variants next to the Cycles daylight picture"""
import sys, os, re; A=sys.argv[1:]; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/gcmp.py").read().split("rows=[]")[0])
D2=R+"checks/LIGHT/"+(A[0] if A else "ref_cov")+"/"; V=A[1:] or ["cov","base","hit","merge","small","smallcov"]; T=open(D2+"report.txt",errors="replace").read(); ms=dict((m[0],m[1]) for m in re.findall(r"(\w+) frame [\d.]+ ms gpu [\d.]+ ms \(quiet quarter ([\d.]+)\)",T)); rows=[]
for n in ("low","veg","door"):
    c=cyc(n); q=[tag(c,n+" Cycles")]; print(f"{n:5s} Cycles   {st(c)}")
    for v in V:
        i=cv2.imread(D2+f"{n}_{v}.png"); i=cv2.resize(i,(960,540),interpolation=3); q.append(tag(i,f"{v} {ms.get(n+'_'+v,'')} ms")); print(f"{n:5s} {v:8s} {st(i)}  {ms.get(n+'_'+v)} ms")
    rows.append(np.hstack([cv2.resize(x,(640,360),interpolation=3) for x in q]))
cv2.imwrite(D2+"sheet.jpg",np.vstack(rows),[1,88])
