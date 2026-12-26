import sys, time; sys.path.insert(0, r"C:/Backyard/world/src/STREET"); from roofs import *
class H: trim = WHITE; roofc = (.15, .14, .13); roofk = "arch"; gutc = WHITE; chim = ("brick_red", (.8, .7, .7))
h = H(); h.R = MB(1); h.B = MB(2); h.zg = lambda M, x, y: 0.; t = time.time()
print(gable(h, (-5, 5, 0, 8), 5.5, .6, "x", down=((0, "f"), (1, "b")))); print(gable(h, (10, 16, 0, 9), 5, .7, "y", soffit="open", brk=True)); print(hip(h, (20, 30, 0, 8), 5.5, .5, brackets=1, down=(("S", 0.), ("N", 1.)))); hip(h, (40, 50, 0, 8), 5.5, .5, flat_top=1.); shed(h, 0, 5, -3, 0, 2.6, 3.3)
gable(h, (60, 70, 0, 8), 5, .6, kind="slate"); gable(h, (60, 70, 0, 8), 5, .6, kind="metal"); chimney(h, 0, 4, 0, 9, .9, .6); dish(h.R, 0, 0, 5, 1); antenna(h.R, 0, 0, 5, 1); pv(h.R, (0, 0, 5), (1, 0, 0), (0, .8, .6), (0, -.6, .8), 3, 2); flue(h.R, 0, 0, 1); turtle(h.R, 0, 0, 1, .5)
print("tris", h.R.tris(), h.B.tris(), round(time.time() - t, 2))
