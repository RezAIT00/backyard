"""walks into the entrance of every shop and out again: one path for each half of each side (checks/TOWN/porch/NW NE SW SE.json) for GAME's walking robot.   python porchpaths.py
then: MAP=/Game/Maps/Test_HERO_STORE SPEED=walk WALKPATH=...json OUT=... unreal/tools/walk.sh check"""
import sys, json, numpy as np
R = "C:/Backyard/"; sys.path[:0] = [R + "world", R + "world/src/TOWN"]; import plan, block
g = plan.surface if hasattr(plan, "surface") else plan.z; O = R + "checks/TOWN/porch/"
def main():
    for sd in "NS":
        L = sorted((b for b in block.LIST if b.side == sd and block.front_plan(b)), key=lambda b: b.x0); half = len(L) // 2
        for nm, part in ((sd + "W", L[:half]), (sd + "E", L[half:])):
            K = []; ids = []
            for b in part:
                d = [q for q in block.front_plan(b) if q[0] == "door"]
                if not d: continue
                u, v = (d[0][1] + d[0][3]) / 2, d[0][2]; K += [(np.array(b.xy(u + du, w)[:2], float), None) for du, w in ((-.30, -1.45), (-.30, v - .48), (.30, v - .48), (.30, -1.45))]          # a loop: on a line there and back the robot looks 1.4 m ahead and stands still; ids.append((b.id, round(v, 2)))
            P = []
            for (p, z0), (q, z1) in zip(K, K[1:]):
                n = max(1, int(np.linalg.norm(q - p) / .25)); P += [(p + (q - p) * t / n) for t in range(n)]
            P.append(K[-1][0]); json.dump(dict(path=[[round(float(x), 3), round(float(y), 3), round(float(g(x, y)), 3)] for x, y in P]), open(O + nm + ".json", "w")); print(nm, len(P), "points", round(sum(np.linalg.norm(np.subtract(p, q)) for p, q in zip(P, P[1:]))), "m", *[k for k, _ in ids])
main()
