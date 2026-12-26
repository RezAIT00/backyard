"""The film's own SHELL builder functions (walls, casings, skirting, doors, sashes, switches) for new rooms: reads them out of work/SHELL/build.py without running that file.
import shellkit as K; K.use(tm=MB(..), ft=..); K.casing(...)"""
import ast, sys, os, bpy, numpy as np, math, bmesh
from mathutils import Matrix, Vector
ROOT = "C:/Backyard"; SRC = ROOT + "/source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source"; ASSETS = ROOT + "/scene/backyard-pov-scene/assets/"
sys.path[:0] = [SRC + "/work/SHELL", SRC + "/core"]
import kit, glass, mats, layout as L
kit.TEX = ASSETS + "SHELL"; glass.IMG = ASSETS + "SHELL/glass_dirt.png"
FUN = {"snoise", "lines", "sheet", "core", "caulk", "casing", "base", "frame4", "FR", "sash", "mesh", "lock", "inside", "onwall", "plate", "screw", "lathe_M", "outlet", "switch", "dome", "leaf", "knob"}
VAR = {"CAS", "CG", "CW", "BAS", "BG", "SHO", "SG", "up", "SASH", "T", "S", "V", "DP", "G", "IV", "WP", "ST_", "VO", "FY", "R", "X0", "X1", "Y0", "Y1", "ZC", "WL", "WK", "H"}
N = dict(bpy=bpy, np=np, math=math, bmesh=bmesh, Matrix=Matrix, Vector=Vector, kit=kit, mats=mats, L=L, os=os); exec("from kit import *", N)
def names(t): return {x.id for x in ast.walk(t) if isinstance(x, ast.Name)}
_t = ast.parse(open(SRC + "/work/SHELL/build.py").read()); _b = [n for n in _t.body if (isinstance(n, ast.FunctionDef) and n.name in FUN) or (isinstance(n, ast.Assign) and all(names(q) <= VAR for q in n.targets))]
exec(compile(ast.Module(_b, []), "shell_build", "exec"), N)
def use(**k): N.update(k)
def __getattr__(k):
    if k in N: return N[k]
    raise AttributeError(k)
