"""doorlag.py    the film's walk out of the back door at the game's speed, through ByEye's rule: exposure at the same PLACES as the film. Columns = share / speed of the slow half. LIGHT"""
import eye_live as E, numpy as np, math
K,la=E.K,E.la; import json; ref=np.array(json.load(open("C:/Backyard/world/src/LIGHT/film/eye.json"))["ev"],float)
y=K[:,1]; w=np.array([1-E.ss(-.5,1.1,v) for v in y]); x=np.log2(np.maximum(la,1e-4))
class Eye(E.Eye):
    P=dict(fu=.22,fd=.45,su=.8,sd=1.7,a=.45,lim=1.15)
    def step(s,x,w,dt):
        P=s.P; s.age+=dt
        if w>.85: s.pin+=(x-s.pin)*(1-math.exp(-dt/min(12.,1.5+s.age)))
        elif w<.15: s.pout+=(x-s.pout)*(1-math.exp(-dt/12.)); s.age=0 if s.age>0 and w<.02 else s.age
        p=max(s.pin,E.FLOOR)*w+max(s.pout,E.FLOOR)*(1-w); d=x-p; d=.46*d if d<0 else d-.5*math.tanh(d/.9); s.mem+=(d-s.mem)*(1-math.exp(-dt/6)); u=p+d-.7*math.tanh(.5*(d-s.mem)/.7)
        for k,up,dn in (("f",P["fu"],P["fd"]),("s",P["su"],P["sd"])):
            c=getattr(s,k); e=u-c; g=.3+.7*E.ss(.6,2,abs(e)); setattr(s,k,c+e*(1-math.exp(-dt*g/(up if e>0 else dn))))
        want=s.set(u); lag=s.set(P["a"]*s.f+(1-P["a"])*s.s)-want
        if lag<0: lag=-P["lim"]*math.tanh(-lag/P["lim"])
        s.w0=w; s.t+=dt; s.ev=want+min(lag,max(lag,0)); return s.ev
def run(speed,**p):
    e=Eye(x[0],w[0]); e.P=dict(Eye.P,**p); o=np.zeros(len(x))
    for i in range(len(x)):                                  # up to frame 340 at the film's own speed, then faster
        o[i]=e.step(x[i],w[i],1/30/(speed if i>340 else 1))
    return o
N=[372,388,404,420,435,445,455,465,471,480,500,520,540,570,600]; print("frame      "+" ".join(f"{n:6d}" for n in N)); print("y          "+" ".join(f"{y[n-1]:6.2f}" for n in N)); print("film       "+" ".join(f"{ref[n-1]:6.2f}" for n in N))
v=np.abs(np.diff(K[:,:2],axis=0)); sp=np.hypot(v[:,0],v[:,1])*30; print("film m/s   "+" ".join(f"{sp[n-5:n+5].mean():6.2f}" for n in N))
for nm,sx,p in (("game x1",1,{}),("film rule",1,dict(su=1.5)),("game x1.5",1.5,{}),("game x2",2,{}),("x2 su.4",2,dict(su=.4)),("x2 su.4 fu.12",2,dict(su=.4,fu=.12)),("x2 su.25 .12",2,dict(su=.25,fu=.12))): o=run(sx,**p); print(f"{nm:14s}"[:14]+" "+" ".join(f"{o[n-1]:6.2f}" for n in N))
