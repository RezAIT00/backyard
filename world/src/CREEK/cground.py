"""Fine ground of area CREEK, numpy only. gz(x,y) = the height CREEK's skin really has (plan.z plus trodden path, puddles, small bumps). weights(x,y) = what it is made of."""
import sys, math, os, numpy as np
sys.path.insert(0, r"C:/Backyard/world"); import plan
from plan import ss, noise, dist
PL = plan.length(plan.PATH); P_, PCS = plan._along(plan.PATH); C_, CCS = plan._along(plan.CREEK)
def path_at(s, off=0.):
    """point on the path s metres from the town end, off metres to the LEFT of the way you walk -> x, y, heading"""
    s = np.asarray(s, float); e = .6; a, b = np.clip(s - e, 0, PCS[-1]), np.clip(s + e, 0, PCS[-1]); x0, y0, x1, y1 = np.interp(a, PCS, P_[:, 0]), np.interp(a, PCS, P_[:, 1]), np.interp(b, PCS, P_[:, 0]), np.interp(b, PCS, P_[:, 1]); h = np.arctan2(y1 - y0, x1 - x0); return np.interp(s, PCS, P_[:, 0]) - np.sin(h) * off, np.interp(s, PCS, P_[:, 1]) + np.cos(h) * off, h
def creek_at(s, off=0.):
    """same for the creek, off + = left bank looking downstream"""
    s = np.asarray(s, float); e = .8; a, b = np.clip(s - e, 0, CCS[-1]), np.clip(s + e, 0, CCS[-1]); x0, y0, x1, y1 = np.interp(a, CCS, C_[:, 0]), np.interp(a, CCS, C_[:, 1]), np.interp(b, CCS, C_[:, 0]), np.interp(b, CCS, C_[:, 1]); h = np.arctan2(y1 - y0, x1 - x0); return np.interp(s, CCS, C_[:, 0]) - np.sin(h) * off, np.interp(s, CCS, C_[:, 1]) + np.cos(h) * off, h
PUDDLES = [(57, .25, 1.0, .55), (101, -.3, .8, .5), (139, .1, 1.3, .6), (143, -.35, .5, .35), (188, .3, .9, .45), (243, -.1, 1.2, .5), (287, .2, .7, .5), (402, -.2, 1.0, .55), (447, .25, .8, .4), (519, 0, 1.1, .6), (606, -.25, .9, .5)]      # s, off, half length along, half width
TRACKS = [  # side tracks down to the water or to a thing: points, half width
    ([(142.5, 0), (143.5, -4.5), (145, -8.2)], .38), ([(207, 0), (207.5, -3), (209, -6.0)], .38), ([(410, 0), (411, 3), (411.5, 5.6)], .4), ([(488, 0), (489, 3), (490, 5.8)], .4), ([(566, 0), (566.5, 3), (567, 6.2)], .45), ([(538, 0), (540.5, 5), (546, 11), (553, 15.5)], .36)]
_TR = [([tuple(float(q) for q in path_at(s, o)[:2]) for s, o in pts], w) for pts, w in TRACKS]
def half(s): return .60 + .10 * np.sin(s * .083) + .07 * np.sin(s * .21 + 2) + .30 * np.exp(-((s - 0) / 14) ** 2) + .25 * np.exp(-((s - PL) / 12) ** 2)      # how wide the trodden part is (half)
def parts(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d, s = dist(plan.PATH, x, y); r = d + .16 * noise(x, y, 1.1) + .08 * noise(x + 5, y, .37); tr = 1 - ss(half(s) - .22, half(s) + .30, r); core = 1 - ss(.0, half(s) + .1, r)
    for pts, w in _TR: q = dist(pts, x, y)[0] + .12 * noise(x, y, .8); tr = np.maximum(tr, .85 * (1 - ss(w - .15, w + .3, q)))
    n = np.zeros_like(d); near = d < 2.5
    if near.any():
        for ps, po, a, b in PUDDLES:
            px, py, h = path_at(ps, po); dx, dy = x - px, y - py; u, v = dx * math.cos(h) + dy * math.sin(h), -dx * math.sin(h) + dy * math.cos(h); e = np.hypot(u / a, v / b) * (1 + .18 * noise(x, y, .5)); n = np.maximum(n, np.where(d < 3, 1 - ss(.55, 1.25, e), 0))
    u, cs = plan.creek_uv(x, y); wl = plan._water_s(cs); near = np.abs(u) < 14; do, so = dist(plan.OUTLET, x, y); e = plan.pond_e(x, y)
    wl = np.where(near, wl, -99.); wl = np.where(do < np.minimum(4., np.where(near, np.abs(u), 99)), plan.outlet_water(so), wl); wl = np.where(e < 1.6, plan.POND_Z, wl); return dict(d=d, s=s, tread=tr, core=core, pud=n, u=u, cs=cs, wl=wl, do=do, e=e)
def gz(x, y, q=None, raw=None):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); q = q or parts(x, y); h = plan.z(x, y) if raw is None else raw; o = h.copy(); hw = h - q["wl"]; dry = ss(-.05, .25, hw)
    h = h - .055 * q["tread"] * dry + .018 * np.exp(-((q["d"] - half(q["s"]) - .35) / .22) ** 2) * dry - .045 * q["pud"]
    rough = (1 - .75 * q["tread"]); h = h + rough * (.028 * noise(x, y, .85) + .014 * noise(x + 3, y + 8, .33)) * np.where(hw < .05, 1.5, 1.); return h
def rim(b, x=0., y=0.): n = .30 * noise(x, y, .9) + .18 * noise(x + 9, y, .41); return .02 + .02 * n * (1 - ss(.9, 1.5, b)) - .32 * (1 - ss(.15, .95, b + n))          # skin lies 2 cm over WORLD's ground and dives under it at the rim, ragged
def weights(x, y, h, q):
    """path, mud, gravel, moss, puddle"""
    hw = h - q["wl"]; n1, n2, n3 = noise(x, y, 5.5), noise(x + 40, y, 1.6), noise(x, y + 40, .6); tr = q["tread"]; bend = np.interp(q["cs"], plan._BS, plan._BK) * np.sign(q["u"]) * 20       # + = inside of a bend
    cr = np.abs(q["u"]) < 13; bed = np.where(cr, 1 - ss(-.02, .16 + .35 * np.clip(bend, 0, 1) + .10 * n2, hw), 0); depth = np.clip(-hw, 0, 2)
    gravel = bed * np.clip(1.15 - .8 * ss(.38, .62, depth) + .3 * n2, 0, 1); mud = (1 - ss(.05, .42 + .18 * n1, hw)) * (1 - gravel * .85); mud = np.where(q["e"] < 1.5, 1 - ss(.06, .30 + .2 * n1, hw), mud); gravel = np.where(q["e"] < 1.5, gravel * 0 + .75 * ss(.1, .5, n1) * (hw > -.25), gravel)
    pud = q["pud"] * tr; mud = np.maximum(mud, pud * .9); path = tr * (1 - np.clip(mud, 0, 1)) * (.88 + .2 * n3); gravel = np.maximum(gravel, tr * np.clip(n1 * 1.3 + n2 * .5 - .15, 0, .75) * (1 - pud))
    moss = np.clip((n1 * .9 + n2 * .5 - .12) * 1.5 + .35 * (1 - ss(.3, 1.6, hw)), 0, 1) * (1 - tr) * ss(.12, .4, hw) * (1 - bed); return [np.clip(a, 0, 1) for a in (path, mud, gravel, moss, pud)]
