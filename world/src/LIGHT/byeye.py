"""byeye.py     ByEye.cpp line by line in Python, with the changes under test as options. `python byeye.py` = old and new rule on the film's own brightness track: the film camera must not move. LIGHT"""
import math, numpy as np
l2=math.log2; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); FLOOR=l2(.09)
UP=((0,0),(.27,.065),(.47,.19),(.8,.43),(1.13,.59),(1.63,.60),(2.13,.58),(2.63,.52),(3.13,.45),(3.63,.39),(4.13,.32),(5.13,.23),(6.13,.16),(7.13,.12),(9,.09),(12,0)); UX,UY=zip(*UP)
sett=lambda x:l2(.20/1.5)-.9*(x-l2(1.5))
class ByEye:
    def __init__(s,avg,room,**opt):
        X=l2(min(200,max(1e-4,avg))); O=l2(1.1); s.o=opt; s.inn=s.in0=room; s.pin=max(X,FLOOR) if room>.5 else l2(.10); s.pout=O if room>.5 else O+(X-O)*.35; s.age=9; s.mem=0; s.since=99; s.wait=1; s.f=s.s=0; s.step(avg,room,.033); s.wait=0
    def step(s,avg,room,dt):
        dt=min(.1,dt); X=l2(min(200,max(1e-4,avg))); o=s.o; ex=math.exp
        s.inn+=(room-s.inn)*(1-ex(-dt/.35)); s.age+=dt
        if s.inn>.85: s.pin+=(X-s.pin)*(1-ex(-dt/min(12,1.5+s.age)))
        elif s.inn<.15:
            s.pout+=(X-s.pout)*(1-ex(-dt/12))
            if s.inn<.02: s.age=0
        P=max(s.pin,FLOOR)*s.inn+max(s.pout,FLOOR)*(1-s.inn); D=X-P; D=.46*D if D<0 else D-.5*math.tanh(D/.9)
        s.mem+=(D-s.mem)*(1-ex(-dt/6)); U=P+D-.7*math.tanh(.5*(D-s.mem)/.7)
        def fol(C,up,dn): E=U-C; return C+E*(1-ex(-dt*(.3+.7*ss(.6,2,abs(E)))/(up if E>0 else dn)))
        s.f=fol(s.f,.22,.45); s.s=fol(s.s,.8,1.7)
        if s.wait: s.f=s.s=U
        want=sett(U); lag=sett(.45*s.f+.55*s.s)-want
        if lag<0: lag=-1.15*math.tanh(-lag/1.15)
        if s.inn>.5 and s.in0<=.5 and lag<-.2: s.since=0
        s.in0=s.inn; s.since+=dt
        if lag<0: lag=min(lag+float(np.interp(s.since,UX,UY)),max(lag,.16 if s.since<12 else 0))
        s.ev=want+lag; s.u=U; s.lag=lag; s.X=X
        if "hall" in o:      # new: a place in the house much darker than the film's rooms is taken at once
            lo,hi,k=o["hall"]; q=s.inn*ss(l2(hi),l2(lo),X); s.h=getattr(s,"h",0); s.h+=(q-s.h)*(1-ex(-dt/(o.get("tu",.25) if q>s.h else o.get("td",.6)))); s.ev+=s.h*max(0,k-s.ev)
        return s.ev
if __name__=="__main__":
    import eye_live as E; from pathlib import Path
    y=E.K[:,1]; x=E.la; n=len(x); R=(y<-.02).astype(float); print("in the room: darkest / 1 % / 5 % of what he sees",np.round(np.percentile(x[R>0],(0,1,5,50)),3)); 
    for t in (45,47,48,48.5,49,49.5,50,50.5,51,52,54,56,59): i=int(t*30); print(f"{t:5.1f} s y {y[i]:6.2f} sees {x[i]:.3f} film ev {E.ref[i]:+.2f}")
    b=R[1:]!=R[:-1]; print("frames where he crosses the sill",np.nonzero(b)[0]+1)
