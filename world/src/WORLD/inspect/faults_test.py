"""Things put wrongly on purpose (and right ones beside them) to see that inspect_patch.py finds the first and leaves the second alone. inspect.sh PATCH ... test=1"""
import numpy as np
ROOT = "C:/Backyard"
def box(c, s, top=True, side=None):
    x, y, z = c; a, b, h = np.array(s) / 2; V = np.array([[x + i * a, y + j * b, z + k * h] for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]); Q = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    if not top: Q.pop(1)
    return np.array([[V[q[0]], V[q[1]], V[q[2]]] for q in Q] + [[V[q[0]], V[q[2]], V[q[3]]] for q in Q])
def ball(c, r, n=14):
    t = []; P = lambda i, j: np.array(c) + r * np.array([np.sin(np.pi * i / n) * np.cos(2 * np.pi * j / n), np.sin(np.pi * i / n) * np.sin(2 * np.pi * j / n), np.cos(np.pi * i / n)])
    for i in range(n):
        for j in range(n): t += [[P(i, j), P(i + 1, j), P(i + 1, j + 1)], [P(i, j), P(i + 1, j + 1), P(i, j + 1)]]
    t = np.array(t); A = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); return t[A > 1e-10]
def sheet(x, y, z, w, h): p = np.array([[x, y, z], [x + w, y, z], [x + w, y + h, z], [x, y + h, z]]); return np.array([p[[0, 1, 2]], p[[0, 2, 3]]])
SPOT = dict(STORE=(110., -283.), HOME=(-6., -23.), CREEK=(0, 0))
def make(patch, ground):
    """ground(x, y) -> height of the real floor (highest of nine rays in 20 cm)"""
    x, y = SPOT[patch]; g = lambda dx, dy: ground(x + dx, y + dy); E = []
    E.append(("WANT_float_20mm", box((x, y, g(0, 0) + .02 + .05), (.1, .1, .1)))); E.append(("WANT_float_6mm", box((x + .5, y, g(.5, 0) + .006 + .05), (.1, .1, .1)))); E.append(("OK_standing", box((x + 1, y, g(1, 0) + .049), (.1, .1, .1))))
    z = g(1.5, 0) + .3; t = box((x + 1.5, y, z - .16), (.3, .3, .32)); E.append(("OK_table", t))
    E.append(("WANT_zfight_0mm", sheet(x + 1.4, y - .1, z, .1, .1))); E.append(("WANT_zfight_0.6mm", sheet(x + 1.52, y - .1, z + .0006, .1, .1))); E.append(("OK_paper_3mm", sheet(x + 1.4, y + .03, z + .003, .1, .08)))
    z = g(2.2, 0); c = np.concatenate([box((x + 2.2, y, z + .002), (.3, .3, .006)), box((x + 2.05, y, z + .1), (.004, .3, .2)), box((x + 2.35, y, z + .1), (.004, .3, .2)), box((x + 2.2, y - .15, z + .1), (.3, .004, .2)), box((x + 2.2, y + .15, z + .1), (.3, .004, .2))]); E.append(("OK_carton", c)); E.append(("WANT_poke_ball", ball((x + 2.35 - .05 + .012, y, z + .06), .05))); E.append(("OK_ball_inside", ball((x + 2.12, y, z + .054), .05)))
    z = g(3, 0); E.append(("WANT_back_opentop", box((x + 3, y, z + .1), (.3, .3, .22), top=False))); return E
