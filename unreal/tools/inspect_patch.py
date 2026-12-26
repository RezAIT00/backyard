"""inspect_patch.py PATCH [float zfight poke holes] [box=x0,y0,z0,x1,y1,z1] [test=1] [again=1]      PATCH = STORE | HOME | CREEK      run with ./inspect.sh
Looks at everything the game has in a patch (all exports with all copies, all areas together) and finds: FLOAT things without a link to the ground, ZFIGHT faces of two parts in one plane, POKE parts that come out of the far side of a thin wall, HOLE looks into nothing, BACK faces seen from behind.
-> checks/WORLD/inspect/PATCH_KIND.json + .txt. Picture findings (flicker): flicker.py. Tool by WORLD, library in world/src/WORLD/inspect."""
import sys, os, re, json, time, numpy as np
ROOT = "C:/Backyard"; sys.path.insert(0, ROOT + "/world/src/WORLD/inspect"); import load, checks as C, mem, cams
a = [x for x in sys.argv[1:] if "=" not in x]; kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); PATCH = a[0]; what = a[1:] or ["float", "zfight", "poke", "holes"]; OUT = ROOT + "/checks/WORLD/inspect"; os.makedirs(OUT, exist_ok=True); t0 = time.time()
FLY = re.compile(r'LIFE_(seed|gnat|hoverfly|white|bee|bumble|wasp|fly|swift|bird|butter)')      # these are meant to be in the air
ROOMS = dict(STORE=[(112, -286, 124, -281, -5.2), (113, -300, 125.5, -293.2, -5.17)], HOME=[(-6, 2, 6, 14, 0), (-8, -9.2, 7.6, -.3, .0), (-20, -26, 20, -20.5, -.3)], CREEK=[])          # x0 y0 x1 y1 floor: where a visitor starts
if PATCH == "CREEK": E_ = np.genfromtxt(ROOT + "/checks/CREEK/walk_path/eye.csv", delimiter=",", names=True)[::40]; ROOMS["CREEK"] = [(e["x"] - .5, e["y"] - .5, e["x"] + .5, e["y"] + .5, e["ground"]) for e in E_]      # along the walk of CREEK's film
if not ({"box", "test", "again"} & set(kv)):                              # nothing imported or exported since the last list: the list is still true, no second run
    new = max(os.path.getmtime(f) for L in load.levels(PATCH) for f in (f"{load.MAP}/{L}.umap", f"{load.EXP}/{L}.bin", f"{load.LV}/{L}.json") if os.path.exists(f)); new = max([new] + [os.path.getmtime(m.__file__) for m in (load, C)])
    for w in [w for w in what if os.path.exists(f"{OUT}/{PATCH}_{w}.txt") and os.path.getmtime(f"{OUT}/{PATCH}_{w}.txt") > new]: what.remove(w); print(f"{PATCH} {w}: nothing new in the game since {load.hm(f'{OUT}/{PATCH}_{w}.txt')}, the list is still true: checks/WORLD/inspect/{PATCH}_{w}.txt (again=1 makes it new)")
    if not what: sys.exit()
box = None
if "box" in kv: q = [float(x) for x in kv["box"].split(",")]; box = (q[:3], q[3:])
extra = None
if "test" in kv:                                                          # a small box around the test things, with the real ground
    import faults_test as FT; x, y = FT.SPOT[PATCH]; box = box or ((x - 3, y - 3, load.BOX[PATCH][0][2]), (x + 6, y + 3, load.BOX[PATCH][1][2])); W, t = load.load(PATCH, box)
    def ground(x, y): d = np.array([(i, j) for i in (-.12, 0, .12) for j in (-.12, 0, .12)]); O = np.c_[x + d[:, 0], y + d[:, 1], np.full(9, box[0][2] + 4.)]; h, *_ = t.ray(O, np.tile([0, 0, -1.], (9, 1))); return float((O[:, 2] - h).max())
    extra = FT.make(PATCH, ground); ROOMS = {PATCH: [(x - .6, y + .6, x + .6, y + 1.4, ground(x, y + 1))]}; load.CUT.append((np.array([x + 1, y + 1.6, -50]), np.array([x + 1.6, y + 2.2, 50])))
for k in range(6):                                                         # an area that is being exported at this moment has a .json and a .bin that do not fit: wait and read again
    try: W, t = load.load(PATCH, box, extra); break
    except (IndexError, ValueError, json.JSONDecodeError) as e:
        if k == 5: raise
        print(f"  an export is being written right now ({str(e)[:80]}), again in 40 s", flush=True); time.sleep(40)
s = C.Scene(W, t); s.front = 1.; print(f"  scene ready {time.time() - t0:.0f} s, {mem.peak()}", flush=True)
FF = f"{OUT}/{PATCH}_floor.npy"; part = box is not None and not extra                       # box= alone: the floor of the last whole run, own files PATCH_box_KIND
if part and os.path.exists(FF): floor = np.load(FF); floor = floor[(floor[:, :2] > np.array(box[0][:2]) - 1).all(1) & (floor[:, :2] < np.array(box[1][:2]) + 1).all(1)]
else: floor = C.walkable(s, ROOMS[PATCH])
eyes = np.concatenate([floor + [0, 0, h] for h in (.5, 1.1, 1.65)]); print(f"  walkable: {len(floor)} spots, x {floor[:, 0].min():.1f}..{floor[:, 0].max():.1f} y {floor[:, 1].min():.1f}..{floor[:, 1].max():.1f}, {time.time() - t0:.0f} s", flush=True); s.eyes = eyes; extra or part or np.save(FF, floor)
for w in what:
    R = dict(float=lambda: C.floating(s), zfight=lambda: C.zfight(s, eyes), poke=lambda: C.poke(s, eyes), holes=lambda: C.holes(s, floor))[w](); R = [r for r in R if r['score'] > 0 and not (w == 'float' and FLY.search(r['a']))]; R.sort(key=lambda r: -r["score"]); f = f"{OUT}/{PATCH}{'_test' if extra else '_box' if part else ''}_{w}"
    for r, c in zip(R[:500], cams.cameras(s, floor, [(str(i), r["at"], float(max(r["size"])) if r["kind"] in ("FLOAT", "HOLE") else min(float(max(r["size"])), .35), r.get("n")) for i, r in enumerate(R[:500])], None, None, None)): r["cam"] = c
    json.dump(R, open(f + ".json", "w"), default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)); q = open(f + ".txt", "w")
    for i, r in enumerate(R): print(f"{i:4d} {r['kind']:6s} at {r['at'][0]:8.2f} {r['at'][1]:8.2f} {r['at'][2]:6.2f}  size {' x '.join(f'{x:.2f}' for x in r['size'])}  gap {r['gap'] * 1000:6.1f} mm  parts {r['parts']:4d}  score {r['score']:7.2f}  {r['a']} [{r.get('mat', '')}] / {r['b']} {r.get('matb', '')}", file=q)
    if extra:
        for n in [n for n, _ in extra]: h = [r for r in R if n in r["a"] or n in r["b"]]; print(f"  TEST {n:20s} {'found ' + str(len(h)) if h else '-'}   {h[0]['kind'] + ' gap ' + format(h[0]['gap'] * 1000, '.1f') + ' mm' if h else ''}")
    print(f"{PATCH} {w}: {len(R)} findings -> {f}.txt   {time.time() - t0:.0f} s, {mem.peak()}", flush=True)
