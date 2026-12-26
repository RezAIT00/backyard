"""walkshots.py OUTNAME [step]    shot list for Mill Road: eye height on the east pavement (the walk), every `step` metres, both ways, the game's own eye. Writes OUTNAME.json here, pictures go to checks/YARD/mill/OUTNAME"""
import sys,json,math,os; H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(H+"/../../../..").replace("\\","/"); sys.path.insert(0,R+"/world"); import plan
n=sys.argv[1]; st=float(sys.argv[2]) if len(sys.argv)>2 else 15; L=plan.length(plan.ROADS[plan.MILL]["line"]); c=(plan.edge(plan.MILL)["verge_end"]+plan.edge(plan.MILL)["back"])/2; S=[]; s=-30.
def p(s): return plan.at(plan.MILL,s,c)[:2] if s>=0 else (215+s,-23.25+(plan.edge(plan.HOME)["verge_end"]+plan.edge(plan.HOME)["back"])/2)
def sh(n,a,b): z=float(plan.surface(*a))+1.65; d=[b[0]-a[0],b[1]-a[1],0]; l=math.hypot(*d); d=[d[0]/l,d[1]/l,-.05]; k=math.sqrt(1+.0025); return dict(name=n,pos=[a[0],a[1],z],fwd=[x/k for x in d],up=[0,0,1],hfov=80,free=True)
while s<L-6: S.append((s,p(s))); s+=st
o=[sh(f"f{int(s)+30:03d}",a,p(min(s+9,L))) for s,a in S]+[sh(f"b{int(s)+30:03d}",a,p(s-9)) for s,a in S[::-1]]; o=[dict(o[0],name="warm")]+o
json.dump(dict(out=R+"/checks/YARD/mill/"+n,settle=110,measure=30,shots=o),open(f"{H}/{n}.json","w")); print(len(o),"shots, road",round(L,1),"m; names = metres from 30 m before the corner")
