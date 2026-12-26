"""cams.py: eye-height cameras on the walk for each planting -> shots_NAME.json.   python cams.py"""
import json, math, sys, numpy as np, scatter, plan
EYE = 1.68
def cam(n, x, y, tx, ty, tz=None, h=78, eye=EYE, pitch=None):
    z = float(plan.surface(x, y)) + eye; d = math.hypot(tx - x, ty - y); dz = (math.tan(math.radians(pitch)) * d if pitch is not None else (0 if tz is None else float(plan.z(tx, ty)) + tz - z)); return dict(name=n, pos=[x, y, z], fwd=[tx - x, ty - y, dz], up=[0, 0, 1], hfov=h, ev=-2.6)
def path(s, off=0.): P = np.array(plan.PATH); cs = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); a = [np.interp(s, cs, P[:, k]) for k in (0, 1)]; b = [np.interp(s + 1, cs, P[:, k]) for k in (0, 1)]; h = math.atan2(b[1] - a[1], b[0] - a[0]); return float(a[0] - off * math.sin(h)), float(a[1] + off * math.cos(h)), h
def along(n, s, turn=0., pitch=-3, d=10, **k): x, y, h = path(s); h += math.radians(turn); return cam(n, x, y, x + d * math.cos(h), y + d * math.sin(h), pitch=pitch, **k)
C = {
 "front": [cam("f_out", 1.2, -10.9, .4, -20, pitch=-6), cam("f_back", -1.5, -18.2, -.5, -9.4, 1.4), cam("f_bed", -2.2, -12.2, -3.2, -9.9, .2), cam("f_grass", -3, -13.5, -4.5, -11.6, pitch=-45), cam("f_street", 9, -19.2, 30, -20.5, 1.6)],
 "street": [cam("s_n5", 30, -19.2, 40, -13, 1.6), cam("s_s5", 2, -26.8, 2, -36, 1.4), cam("s_walk", 70, -18.6, 100, -18.9, 1.6), cam("s_hedge", 34, -18.4, 38, -16.3, .6), cam("s_bed", 45, -28.2, 47, -33, .4)],
 "town": [cam("t_green", 150, -271, 135, -245, 1.6), cam("t_oak", 150, -256, 163.5, -257.5, 6), cam("t_oakup", 160.5, -255.5, 163.5, -257.5, 12), cam("t_bed", 134.6, -260.5, 131.6, -258.3, .3)],
 "creek": [along("c_a", 60), along("c_b", 150, 10), along("c_swing", 262, 35), along("c_floor", 205, 50, -38), along("c_up", 210, 5, 48), along("c_c", 380), along("c_d", 470, -20), along("c_pond", 566, 40)]}
if __name__ == "__main__":
    C["all"] = [C["front"][0], C["front"][1], C["street"][0], C["street"][2], C["town"][0], C["town"][1], C["creek"][0], C["creek"][3], C["creek"][4], C["creek"][5]]
    for k, v in C.items(): json.dump(dict(out=f"{scatter.ROOT}/checks/FLORA/{k}", settle=240, measure=60, shots=[dict(v[0], name="warm")] + v), open(f"{scatter.ROOT}/world/src/FLORA/shots_{k}.json", "w"), indent=1)
    print({k: len(v) for k, v in C.items()})
