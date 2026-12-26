"""Paints the siding of the front and the side walls with the film's own wall painter (work/EXTERIOR/tex_wall.py), with other openings, boards and weather.   python texwall.py [wall]  -> assets/house/siding_WALL_{col,rh}.jpg"""
import sys, os, types, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import conf, tx, cv2
tx.OUT = conf.OUT; tx.PRE = conf.OUT + "/prev"; os.makedirs(tx.PRE, exist_ok=True); tx.K = .75
S = open(conf.SRC + "/work/EXTERIOR/tex_wall.py").read(); S = S[S.index("t0=time.time()"):S.index("cv2.imwrite(PRE+'/wall_all.jpg'")]
def rep(a, b, n=None): global S; assert a in S, a; S = S.replace(a, b)
rep("R=rng(9)", "R=rng(SEED)"); rep("(WL,WK)", "WINS"); rep("ss(2.62,1.95,Z)*(.80+.09*big)", "ss(2.62,1.95,ZQ)*(FADE+.09*big)"); rep("2.66-Z", "2.66-ZQ"); rep("ss(2.5,1.9,Z)", "ss(2.5,1.9,ZQ)"); rep("ss(2.4,1.8,Z)", "ss(2.4,1.8,ZQ)")
rep("np.abs(X-1.15)", "np.abs(X-PATCH)"); rep("soilx=np.clip(ss(-1.2,-1.45,X)+ss(3.9,4.1,X),.0,1)", "soilx=SOIL(X).astype(f32)"); rep("s_=1 if (x<-1.35 or x>4) else .55", "s_=.55+.45*float(SOIL(np.array(x)))"); rep("ss(1.2,3.0,.40", "ss(1.2,3.0,GREEN+.40")
rep("s_=R.choice([-1,1]); x,z=s_*(.60+abs(R.normal())*.18),abs(R.normal())*.22", "x,z=R.uniform(X0,X1),abs(R.normal())*.22"); rep("siding_col.jpg", "siding_'+NAME+'_col.jpg"); rep("siding_rh.jpg", "siding_'+NAME+'_rh.jpg"); rep("ci=np.clip(", "ZQ=Z-(TOP(xs)-2.717)[None].astype(f32) if TOP else Z; ci=np.clip(")
# the front lies in the shade all day: no sun draws the laps, so streaks and odd boards took over and it looked like concrete blocks. Quieter weather, clear laps (compared with real photos, checks/HOUSE/siding_cmp.jpg)
rep("C*=(bt*(1+", "C*=((1+(bt-1)*.45)*(1+"); rep("tint(lap,(.50,.49,.46),.75)", "tint(lap,(.50,.49,.46),.85); lp=np.exp(-((1-v)/.055)**2)*(.88+.10*mid); tint(lp,(.20,.20,.19),.92)")
rep("*ss(2.5,1.9,ZQ),(.76,.74,.70),.65)", "*ss(2.5,1.9,ZQ),(.80,.785,.75),.22)"); rep("(1.10,1.10,1.10),.6)", "(1.06,1.06,1.06),.3)"); rep("for _ in range(46)]", "for _ in range(9)]"); rep("range(int((b-a)*13))", "range(int((b-a)*5))"); rep("drips(D,(.42,.40,.36),.95)", "drips(D,(.52,.50,.46),.7)")
rep("near=.85*np.exp(-jd/.04)", "near=.42*np.exp(-jd/.03)"); rep("tint(cj,(1.12,1.11,1.08),.7)", "tint(cj,(1.05,1.045,1.03),.5)")
for n in sys.argv[1:] or list(conf.W):
    w = conf.W[n]; g = dict(__name__="wall_" + n, sys=sys, os=os, time=__import__("time")); exec("from tx import *", g); g.update({k: getattr(conf.H, k) for k in dir(conf.H) if k[0] != "_"}); g.update(w, SEED=w["seed"], NAME=n, TOP=w["top"], FADE=w["fade"], GREEN=w["green"], SOIL=w["soil"], PATCH=w["patch"], K=.75, OUT=conf.OUT, PRE=tx.PRE); s0 = tx.noise
    g["noise"] = lambda h, W_, cx, cy=None, seed=0, o=w["seed"]: s0(h, W_, cx, cy, seed + o * 1000); f0 = tx.fbm; g["fbm"] = lambda h, W_, c, oct=4, seed=0, gain=.55, ay=1., o=w["seed"]: f0(h, W_, c, oct, seed + o * 7, gain, ay)
    g["save"] = lambda f, a, q=93: cv2.imwrite(conf.OUT + "/" + f, a[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])
    exec(compile(S, "tex_wall", "exec"), g)
    c = cv2.imread(f"{conf.OUT}/siding_{n}_col.jpg"); cv2.imwrite(f"{tx.PRE}/{n}_small.jpg", cv2.resize(c, (1800, int(1800 * c.shape[0] / c.shape[1])), interpolation=cv2.INTER_AREA))
