"""the sedan in the drive of S5: the kit car (cars_sedan60.py, look "sage"), wheels on the real slabs. build(put, add, text, MT, say)"""
import sys; from carkit import *; import garden1, cars_sedan60 as S6
CX, CY, HEAD = -9.04, -37.95, math.pi + .018
def ground(x, y):
    """height of the finished slab (or the lawn) under x, y"""
    z = float(garden1.top(np.array([x]), np.array([y]))[0]); return z if z == z else float(plan.z(x, y))
def build(put, add, text, MT, say):
    if not garden1.SLABS: garden1.paving()
    a, WH = HEAD, S6.WH0; ca, sa = math.cos(a), math.sin(a); P = np.array([[ground(CX + ca * (px + dx) - sa * (py + dy), CY + sa * (px + dx) + ca * (py + dy)) for dx in (-.07, 0, .07) for dy in (-.07, 0, .07)] for px, py in WH]).mean(1)
    k = np.linalg.lstsq(np.array([[x, y, 1] for x, y in WH]), P, rcond=None)[0]; n = nrm(np.array([-k[0], -k[1], 1])); fw = nrm(np.array([0, 1, 0]) - n * n[1]); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = np.cross(fw, n), fw, n; M = trans(CX, CY, k[2] - .0190) @ rotz(a) @ M; dz = P - np.array([[x, y, 1] for x, y in WH]) @ k; say("car wheels on", P.round(3), "springs mm", (dz * 1000).round(1))
    s = S6.make(text, dz, kind="sage"); add("car", s.m, M, ue_col=2); add("carglass", s.G, M, ue_col=0, ue_shadow=0); add("carleaves", s.L, M, ue_col=0); D, r = MB(34), np.random.default_rng(4)
    for wx, wy in WH:                                                               # crumbs of dry mud that fell from the wheel arches, grit against the tyres
        Q = (M @ np.stack([wx + r.normal(0, .15, 60), wy + r.normal(.22, .20, 60), np.zeros(60), np.ones(60)]))[:3].T; Q[:, 2] = [ground(x, y) for x, y in Q[:, :2]]; [lumps(D, [q], np.minimum(r.lognormal(-5.6, .5), .013), "clod", (.205, .160, .108), None) for q in Q]
    add("mud", D, None, ue_col=0)
