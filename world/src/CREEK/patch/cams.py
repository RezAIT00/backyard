"""cameras of the hero patch at eye height -> cams.json, the same file for Cycles (look.py) and Unreal (shots.sh)"""
import json, math, numpy as np, pg; from pg import HZ, g, plan
def fw(yaw, pitch): return [math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)]
def shot(n, x, y, z, yaw, pitch, hfov=70.): f = fw(yaw, math.radians(pitch)); u = fw(yaw, math.radians(pitch + 90)); return dict(name=n, pos=[round(float(q), 3) for q in (x, y, z)], fwd=[round(q, 5) for q in f], up=[round(q, 5) for q in u], hfov=hfov)          # no "ev": the eye of the game decides, as when walking
hz = lambda x, y: float(HZ(np.array([x]), np.array([y]))[0])
def to(x, y, s, u): a, b, _ = g.creek_at(s, u); return math.atan2(float(b) - y, float(a) - x)
def bridge_cams(b, dk):
    """the footbridge as the photos show it: at its south end beside the rail (Boston Run, Alan Seeger), and on the path along its axis (Virginia, Van Hoevenberg Trail)"""
    h = b["heading"]; d = np.array([math.cos(h), math.sin(h)]); l = np.array([-d[1], d[0]]); c = np.array(b["c"]); e = c - d * (b["span"] / 2 + .25); p = e - d * 1.55 + l * 1.45; q = e - d * 4.0; a = c + d * 1.2 - l * .1
    return [shot("i_end", *p, hz(*p) + 1.62, math.atan2(a[1] - p[1], a[0] - p[0]), -14), shot("j_axis", *q, hz(*q) + 1.62, h, -13, 62.)]
def make():
    b = plan.BRIDGES[1]; bx, by = b["c"]; dk = b["z"] + .13 + 1.62; c = []; h = b["heading"]; nx, ny = -math.sin(h), math.cos(h)       # left of the walk = upstream here
    c.append(shot("a_up", bx + nx * .30, by + ny * .30, dk, to(bx, by, 307, .3), -17)); c.append(shot("b_down", bx - nx * .30, by - ny * .30, dk, to(bx, by, 336, 0), -17))
    x, y, _ = (float(q) for q in g.creek_at(310.2, 2.3)); c.append(shot("c_water", x, y, float(plan._water_s(np.array([310.]))[0]) + 1.5, to(x, y, 308.6, -.6), -38)); x, y, _ = (float(q) for q in g.creek_at(328.6, 2.4)); c.append(shot("d_low", x, y, float(plan._water_s(np.array([328.]))[0]) + 1.5, to(x, y, 322.5, -.2), -14))
    for n, s, d in (("e_path", 308.5, 1), ("f_back", 334., -1)): x, y, _ = (float(q) for q in g.path_at(s)); a, b2, _ = (float(q) for q in g.path_at(s + 7 * d)); c.append(shot(n, x, y, hz(x, y) + 1.62, math.atan2(b2 - y, a - x), -11))
    x, y, _ = (float(q) for q in g.path_at(312.)); c.append(shot("g_trees", x, y, hz(x, y) + 1.62, to(x, y, 306, 0) + .3, 48, 78.)); x, y, _ = (float(q) for q in g.path_at(327.)); c.append(shot("h_ground", x, y, hz(x, y) + 1.62, to(x, y, 330, 2), -52)); return c + bridge_cams(b, dk)
# r.Fog 0: the height fog glows in full strength in the shade of a wood (three times the light of the wood itself). Told LIGHT, until it is solved the haze is off in these pictures
C = make(); json.dump(dict(out=pg.R + "/checks/CREEK/ue", shots=[dict(C[0], name="warm", settle=420, cmds=["r.Fog 0"])] + C), open(pg.R + "/checks/CREEK/patch_cams.json", "w"), indent=0); print([c["name"] for c in C])
