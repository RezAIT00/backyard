"""faults.py [float zfight poke holes]      WORLD's inspector (world/src/WORLD/inspect) on my patch: CREEKP + WORLD + FL_CREEKP, box round the 30 m.
Planting comes from assets/flora/out/plant/FL_CREEKP (the game's list of that level does not exist yet). -> checks/CREEK/inspect/KIND.txt + .json
run: cd unreal/tools; python q.py chk --max 1500 -- ../../assets/WORLD_py/Scripts/python.exe -X utf8 ../../world/src/CREEK/patch/faults.py"""
import sys, os, json, time, numpy as np
ROOT = "C:/Backyard"; sys.path.insert(0, ROOT + "/world/src/WORLD/inspect"); import load, checks as C, mem
OUT = ROOT + "/checks/CREEK/inspect"; os.makedirs(OUT, exist_ok=True); what = sys.argv[1:] or ["float", "zfight", "poke", "holes"]; t0 = time.time()
BOX = ((-256., -110., -9.), (-218., -72., 1.)); load.BOX["CREEK"] = BOX; load.levels = lambda p: ["CREEKP", "WORLD"]; load.LV = "none"; old = load.sources      # LV none = the exports of this minute, not the list WORLD read from the game
def sources(patch, notes):
    out = old(patch, notes); FL = load.flora(); d = f"{load.FO}/plant/FL_CREEKP"; miss = 0
    for q in json.load(open(d + "/plants.json"))["plants"]:
        b, r = FL.get(q["mesh"], (None, None)); i = f"{d}/{q['file']}.inst"
        if r is None or not os.path.exists(i): miss += 1; continue
        out.append(("FL_CREEKP", b, r, np.fromfile(i, np.float32).reshape(-1, 4, 4)[:, :3].astype(float), True))
    if miss: notes.append(f"FL_CREEKP: {miss} kinds without a shape")
    return out
load.sources = sources; W, t = load.load("CREEK"); s = C.Scene(W, t); s.front = 1.; print(f"  scene ready {time.time() - t0:.0f} s, {mem.peak()}", flush=True)
E = np.genfromtxt(ROOT + "/checks/CREEK/walk_path/eye.csv", delimiter=",", names=True); k = np.r_[0, np.nonzero(np.diff((np.hypot(np.diff(E["x"]), np.diff(E["y"])).cumsum() // 2.).astype(int)))[0]]
rooms = [(E["x"][i] - .4, E["y"][i] - .4, E["x"][i] + .4, E["y"][i] + .4, E["ground"][i]) for i in k]; floor = C.walkable(s, rooms); print(f"  walkable {len(floor)} spots, x {floor[:, 0].min():.1f}..{floor[:, 0].max():.1f} y {floor[:, 1].min():.1f}..{floor[:, 1].max():.1f}, {time.time() - t0:.0f} s", flush=True)
np.save(OUT + "/floor.npy", floor); eyes = np.concatenate([floor + [0, 0, h] for h in (.5, 1.1, 1.65)]); s.eyes = eyes
for w in what:
    R = dict(float=lambda: C.floating(s), zfight=lambda: C.zfight(s, eyes), poke=lambda: C.poke(s, eyes), holes=lambda: C.holes(s, floor))[w](); R = [r for r in R if r["score"] > 0]; R.sort(key=lambda r: -r["score"])
    json.dump(R, open(f"{OUT}/{w}.json", "w"), default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x))
    with open(f"{OUT}/{w}.txt", "w") as q:
        for i, r in enumerate(R): print(f"{i:4d} {r['kind']:6s} at {r['at'][0]:8.2f} {r['at'][1]:8.2f} {r['at'][2]:6.2f}  size {' x '.join(f'{x:.2f}' for x in r['size'])}  gap {r['gap'] * 1000:6.1f} mm  parts {r['parts']:4d}  score {r['score']:7.2f}  {r['a']} [{r.get('mat', '')}] / {r['b']} {r.get('matb', '')}", file=q)
    print(f"{w}: {len(R)} findings, {time.time() - t0:.0f} s, {mem.peak()}", flush=True)
