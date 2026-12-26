"""looks.py: writes the jobs for cyc.py -> job_*.json"""
import json, math, sys; ROOT = "C:/Backyard"
def cam(n, p, to, h=78, ev=-2.6): return dict(name=n, pos=list(p), fwd=[b - a for a, b in zip(p, to)], up=[0, 0, 1], hfov=h, ev=ev)
def tree(nm, H, g="lawn", extra=()):
    """sun stands at azimuth 32 deg left of +Y: from the south the crown is back lit, from the north front lit"""
    json.dump(dict(out=f"{ROOT}/checks/FLORA/cy", put=[[nm, 0, 0, 0, 0, 1]] + list(extra), ground=g, shots=[cam(nm + "_up", (1.1, -2.2, 1.68), (.1, .3, H * .62), 78), cam(nm + "_base", (1.0, -2.0, 1.55), (0, 0, .45), 60), cam(nm + "_bark", (.55, -1.05, 1.5), (0, 0, 1.35), 45), cam(nm + "_10", (4.5, 9.5, 1.68), (0, 0, H * .42), 78), cam(nm + "_60", (14, -58, 1.68), (0, 0, H * .45), 24)]), open(f"job_{nm}.json", "w"), indent=1)
def std(patch):
    """the standard pictures of the hero patch, in Cycles"""
    J = json.load(open(f"{ROOT}/board/hero/{patch}.json")); S = [s for s in J["shots"] if s["name"][0] != "_"]; X = [s["pos"][0] for s in S]; Y = [s["pos"][1] for s in S]
    W = dict(HOME=dict(world=["WORLD", "EXTERIOR", "FRONT", "STREET"], box=[-45, -55, 60, 12], plant=["FL_STREET", "FL_FRONT", "FL_JOINT", "FL_WORLD", "FL_HERO_HOME"]), STORE=dict(world=["WORLD", "TOWN", "GROCER"], box=[70, -325, 165, -250], plant=["FL_TOWN", "FL_JOINT", "FL_WORLD"]))[patch]
    json.dump(dict(W, out=f"{ROOT}/checks/FLORA/cy/{patch}", far=45, shots=S), open(f"job_{patch}.json", "w"), indent=1)
def lawn():
    """the front lawns and the verge from eye height, like the photographs r_lawn1/3/4 and h_blue_cape. No trees: small and quick"""
    json.dump(dict(out=f"{ROOT}/checks/FLORA/cy", plant=["FL_FRONT", "FL_STREET"], world=["WORLD", "WPAV"], box=[-14, -40, 12, -9], far=11, near=5, skip=["T_"], shots=[cam("lawn_down", (-2.2, -15.2, 1.68), (-4.4, -13.0, 0), 60), cam("lawn_flat", (-.2, -15.8, 1.68), (-3.9, -9.6, .3), 70), cam("verge", (-1.2, -17.8, 1.68), (-3.4, -19.1, 0), 70), cam("bed", (-3.2, -12.6, 1.5), (-3.9, -9.8, .35), 65), cam("lawn_s5", (-2.6, -29.2, 1.68), (-3.6, -33.6, 0), 70)]), open("job_lawn.json", "w"), indent=1)
if __name__ == "__main__":
    lawn(); tree("T_maple_hero", 15.); tree("T_oak_hero", 15.2); std("HOME"); std("STORE")
