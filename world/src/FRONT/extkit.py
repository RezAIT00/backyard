"""The film's EXTERIOR builder functions for other walls: work/EXTERIOR/{kit,build,things}.py is read as text, cut and patched, never run as a whole.
XF = stack of 4x4 matrices, everything added goes through the top one. walls work in their own flat frame (see conf.py)."""
import bpy, bmesh, sys, os, types, math, numpy as np; from mathutils import Matrix, Vector
import conf; ROOT, SRC, ASSETS = conf.ROOT, conf.SRC, conf.ASSETS
_g = types.ModuleType("ground"); _g.z = lambda x, y: -.272; sys.modules["ground"] = _g
import kit; kit.TEX = ASSETS + "/EXTERIOR"; kit.PH = ASSETS + "/ph"; G = kit.G
XF = [Matrix()]; _add = kit.add
def add(g, V, F, *a, **k):
    M = np.array(XF[-1]); V = np.asarray(V, float).reshape(-1, 3); return _add(g, V @ M[:3, :3].T + M[:3, 3], F, *a, **k)
kit.add = add; box, tube, lathe, sweep, spline, grid_faces, Mat, painted = kit.box, kit.tube, kit.lathe, kit.sweep, kit.spline, kit.grid_faces, kit.Mat, kit.painted
class at:
    def __init__(s, M): s.M = M
    def __enter__(s): XF.append(XF[-1] @ s.M)
    def __exit__(s, *a): XF.pop()
T, RZ = Matrix.Translation, lambda d: Matrix.Rotation(math.radians(d), 4, "Z")
FRONT, LEFT, RIGHT = T((0, -9.4, 0)) @ RZ(180), T((-5.6, 0, 0)) @ RZ(90), T((7.4, 0, 0)) @ RZ(-90)
S = open(SRC + "/work/EXTERIOR/build.py").read(); S = S[S.index("def sines"):S.index("def main():")]
def rep(a, b):
    global S; assert a in S, a[:80]; S = S.replace(a, b)
def cut(a, b): global S; i = S.index(a); j = S.index(b, i); S = S[:i] + S[j:]
cut("    # side walls: same boards", "# ================= TRIM"); rep("def P(v,yy): rows.append(np.c_[x,yy+dy,z0+v*EXPO+dz*(1-v)])", "def P(v,yy): zz=z0+v*EXPO+dz*(1-v); rows.append(np.c_[GX(x,zz),yy+dy,zz])"); rep("for (a,b,c,d),s in ((WL,1),(WK,2)):", "for (a,b,c,d),s in tuple((w,i+1) for i,w in enumerate(WINS)):"); rep("{ZB-.03,3.02}", "{ZB-.03,ZDARK}"); rep(",3.02)", ",ZDARK)")
i = S.index("    for x,s in ((X0,-1),(X1,1)): \n"); S = S[:i] + "def corners(sides, frieze=True):\n" + S[i:].replace("for x,s in ((X0,-1),(X1,1)): ", "for x,s in sides: ", 1); rep("    box('trim',X0+.089,X1-.089", "    if frieze: box('trim',X0+.089,X1-.089")
rep("    for sx,s in ((X0,-1),(X1,1)): add('conc',[(sx+s*-.012", "    return\n    for sx,s in ((X0,-1),(X1,1)): add('conc',[(sx+s*-.012"); rep("    # nose under the door sill", "def nose():\n    # nose under the door sill"); rep("    a,b,c,d=AC; gz=ground.z", "def splash():\n    a,b,c,d=(0,.01,-.3,-.29); gz=ground.z")
i = S.index("    V=np.concatenate([roofP(x,np.full(40,RL),.012),np.c_[x,"); S = S[:i] + S[S.index("\n", i) + 1:]; rep("    while x<RX1:     # ridge caps", "    while CAPS and x<RX1:     # ridge caps"); rep("        l=.30; t=np.linspace(-1,1,7)", "        l=min(.30,RX1+.012-x); t=np.linspace(-1,1,7)"); rep("    x,f=STACK;", "    if STACK: x,f=STACK;"); rep("    x,f=FLUE;", "    if FLUE: x,f=FLUE;"); rep("    c=o+(.007,0,.60);", "    if FLUE: c=o+(.007,0,.60);"); rep("-.03,2.717),(h[1],EAVE_Y-.03,2.717),(h[1],RIDGE_Y,4.85),(h[0],RIDGE_Y,4.85)", "-.03,SOF[0]),(h[1],EAVE_Y-.03,SOF[0]),(h[1],RIDGE_Y,SOF[1]),(h[0],RIDGE_Y,SOF[1])")
rep("(X0+3.05,X0+6.1,X0+9.15)", "GJ"); rep("prof=np.array([(.5215,2.884)", "x=x[(x>=RX0+.0199)&(x<=RX1-.0199)]; prof=np.array([(.5215,2.884)"); rep("return -.006*np.sin(np.clip((np.asarray(x)-X0)/(X1-X0)", "return -.006*np.sin(np.clip((np.asarray(x)+7.4)/13.")
N = {}; exec("from kit import *\nfrom house import *\nimport ground", N); N.update(R=np.random.default_rng(44), WINS=(), GX=lambda x, z: x, ZDARK=3.02, CAPS=0, SOF=(2.717, 4.85), GJ=(), STACK=None, FLUE=None, VENTS=(), AC=None, PATIO=0); exec(compile(S, "exterior_build", "exec"), N)
def use(**k):
    N.update(k)
    if {"EAVE_Y", "EAVE_Z", "RIDGE_Y", "RIDGE_Z"} & set(k): a, b, c, d = (N[q] for q in ("EAVE_Y", "EAVE_Z", "RIDGE_Y", "RIDGE_Z")); L = math.hypot(d - b, a - c); N.update(SLOPE=(d - b) / (a - c), RL=L, ca=(a - c) / L, sa=(d - b) / L)
_t = open(SRC + "/work/EXTERIOR/things.py").read(); _t = _t[_t.index("def fixtures"):]; _p = _t.split("    # ---- "); TH = {}
def fixture(key, **k):
    """one section of things.fixtures: 'porch light', 'hose bib', 'outlet', 'dryer'"""
    b = next(q for q in _p[1:] if q.startswith(key)); g = dict(N, A=np.array, r=np.random.default_rng(12), **k); exec(compile("def f():\n    # ---- " + b + "\nf()", "things", "exec"), g)
def finish(coll, area, name, g, mat, smooth):
    o = kit.finish(coll, name, g, mat, smooth); o.name = area + "_" + name; o.data.name = o.name
    b = bmesh.new(); b.from_mesh(o.data); bad = [f for f in b.faces if f.calc_area() < 1e-9]; bmesh.ops.delete(b, geom=bad, context="FACES"); b.to_mesh(o.data); b.free(); return o
sys.path.insert(0, ROOT + "/world/src/HOUSE"); from mix import split_mixed
