"""doorev.py FRAMES.csv     exposure of the game's walk out of the back door against the film's, at the same distance from the sill (y). LIGHT"""
import csv,json,sys,numpy as np; W="C:/Backyard/world/src/LIGHT/"; sys.path.insert(0,W); import eye_live as E
ref=np.array(json.load(open(W+"film/eye.json"))["ev"],float); y=E.K[:,1]; F=list(csv.DictReader(open(sys.argv[1]))); c=lambda k:np.array([float(f[k]) for f in F]); t=np.cumsum(c("ms"))/1000
Y,X,ev,wa,ra=c("y"),c("x"),c("ev"),c("warm"),c("rays"); i0=next(i for i in range(len(Y)) if Y[i]<-.9 and Y[min(i+300,len(Y)-1)]>-.9) if (Y<-.9).any() else 0
print("  y    film ev  game ev  diff   warm rays  game s")
for q in (-1.,-.8,-.5,-.2,0,.2,.5,.8,1,1.3,1.6,2,2.5,3,4,5):
    f=360+int(np.argmin(np.abs(y[360:600]-q))); k=[i for i in range(1,len(Y)) if Y[i-1]<q<=Y[i] and abs(X[i])<4]
    if not k: print(q,"not passed"); continue
    k=k[0]; print(f"{q:5.1f} {ref[f]:8.2f} {ev[k]:8.2f} {ev[k]-ref[f]:+6.2f} {wa[k]:6.2f} {ra[k]:4.0f} {t[k]:7.1f}   x {X[k]:.2f}")
