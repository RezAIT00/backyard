"""routes for the walking robot over the hero patch (walk.sh): along the path over the bridge, and wading the creek between the stones"""
import json, numpy as np, pg; from pg import g, HZ, plan
def w(n, x, y, over=None): z = HZ(x, y); z = z if over is None else np.where(over, plan.BRIDGES[1]["z"] + .1, z); json.dump(dict(path=[[round(float(a), 3), round(float(b), 3), round(float(c), 3)] for a, b, c in zip(x, y, z)]), open(pg.R + f"/checks/CREEK/{n}.json", "w")); print(n, len(x))
s = np.arange(304., 337., .5); x, y, _ = np.array([[float(q) for q in g.path_at(a)] for a in s]).T; w("walk_path", x, y, np.hypot(x - pg.BC[0], y - pg.BC[1]) < 3.6)
s = np.arange(305., 338., .5); x, y, _ = g.creek_at(s, .25 * np.sin(s * .8)); w("walk_wade", np.asarray(x, float), np.asarray(y, float))
