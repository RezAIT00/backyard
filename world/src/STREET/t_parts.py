import sys, time; sys.path.insert(0, r"C:/Backyard/world/src/STREET"); from parts import *
class H: trim = WHITE; sashc = (.8, .8, .78); recess = 0; cw = .1; head = "cap"; lites = "6/6"; shutk = "louvre"; accent = (.1, .1, .1); curt = ["curtain", "blind", "shade", "sheer", "cafe", "closed"]; curc = CURT[0]; sills = []; boxes = []; text = []; doorc = DOORC[0]; wallc = (.5, .2, .1); sillc = wallc; stonesill = None; maskey = "brick_red"
h = H(); m = MB(1); t = time.time(); ops = [op(1.5, .9, .95, 1.4, shut=1), op(4, .0, 1.0, 2.1, t="door"), op(7, .5, 2.4, 1.7, k="pic")]
prof = [(0, 5), (4, 8), (8, 5)]; wall(m, prof, 0, ops, [(0, "lap", (.3, .4, .5)), (3, "shake", (.3, .4, .5)), (5, "fish", (.5, .5, .5))])
for o in ops: (door if o["t"] == "door" else window)(m, o, h)
h.recess = .08; window(m, op(1, 6, 1, 1.4), h); garage(m, op(12, 0, 2.6, 2.1), h); rail(m, (0, -2, 0), (3, -2, 0), WHITE, kind="t"); [post(m, i, -3, 0, 2.6, WHITE, k) for i, k in enumerate(("box", "turned", "round", "taper"))]; steps(m, 4, -2, 0, .9, 1.4, WHITE, rails=WHITE); steps(m, 7, -2, 0, .9, 1.4, WHITE, "concrete", rails="iron"); batten(m, prof, 0, 9, ops, (.5, .5, .5))
print("ok tris", m.tris(), round(time.time() - t, 2), "s", list(m.keys))
