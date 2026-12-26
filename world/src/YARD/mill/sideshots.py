"""sideshots.py NAME s,off,z,ts,toff,tz[,hfov] ...   shot list with free places on Mill Road (metre, distance from the middle +E -W, height over the ground)"""
import sys,json,math,os; H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(H+"/../../../..").replace("\\","/"); sys.path.insert(0,R+"/world"); import plan
f=lambda s,o,z:(lambda q:(q[0],q[1],float(plan.surface(q[0],q[1]))+z))(plan.at("mill_road",s,o)); S=[]
for i,a in enumerate(sys.argv[2:]):
    nm,a=a.split("=") if "=" in a else (f"s{i:02d}",a); v=[float(x) for x in a.split(",")]; p,t=f(*v[:3]),f(*v[3:6]); d=[t[k]-p[k] for k in range(3)]; l=math.sqrt(sum(x*x for x in d)); S.append(dict(name=nm,pos=[float(x) for x in p],fwd=[float(x)/l for x in d],up=[0,0,1],hfov=v[6] if len(v)>6 else 75,free=True))
json.dump(dict(out=R+"/checks/YARD/mill/"+sys.argv[1],settle=110,measure=30,shots=[dict(S[0],name="warm")]+S),open(f"{H}/{sys.argv[1]}.json","w")); print(len(S),"shots")
