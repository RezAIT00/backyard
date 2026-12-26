"""plants of the hero garden -> world/src/STREET/S5_plants.json  {"plants": [[mesh, x, y, z, turn in degrees, scale]]}   (mesh names of FLORA's library). FLORA's hero_home() plants them in FL_HERO_HOME (which also holds the red-leaved tree and all trees behind the house), my Cycles rig reads the same file"""
import sys, json, random, math; sys.path.insert(0, "C:/Backyard/world"); import plan
r = random.Random(11); L = []; z = lambda x, y: float(plan.z(x, y))
def p(m, x, y, s=1., t=None, dz=0.): L.append([m, round(x, 3), round(y, 3), round(z(x, y) + dz, 3), round(r.uniform(0, 360) if t is None else t, 1), round(s, 3)])
# foundation bed right of the door
for m, x, y, s in (("B_azalea_a", -4.75, -35.62, .62), ("B_box_b", -3.85, -35.58, .72), ("B_azalea_c", -2.95, -35.62, .50), ("F_hosta_b", -2.25, -35.45, .8), ("F_hosta_a", -1.95, -35.62, .62), ("F_hosta_c", -3.4, -35.35, .72), ("F_tulip_red_a", -4.25, -35.22, .9), ("F_tulip_pink_b", -2.6, -35.25, .85), ("F_daffodil_c", -5.15, -35.3, .9), ("F_grassy_b", -5.35, -35.72, .45), ("W_dandelion_b", -3.05, -35.2, 1.), ("W_tuft_b", -2.35, -35.18, .9)): p(m, x, y, s, dz=.03)
for a in range(9): t = a * .7 + .2; p(r.choice(["F_daffodil_b", "F_narcissus_a", "F_bluebell_b", "F_tulip_white_a", "W_tuft_c"]), -4.6 + .42 * math.cos(t), -31.6 + .38 * math.sin(t), r.uniform(.7, 1.))
L.append(["F_geranium_b", -1.365, -35.70, -.045, 100., .62]); L.append(["F_geranium_a", 3.06, -34.4, .000, 40., .74])      # in the clay pots (soil .235 and .28 above the patio)
# weeds where nobody mows: wall foot, fence foot, drive edge, joints
def edge(n, fx, fy, names, s=(.5, .95)):
    for _ in range(n): p(r.choice(names), fx(), fy(), r.uniform(*s))
G = ["W_tuft_a", "W_tuft_b", "W_tuft_c", "W_tuft_d"]; Wd = G + ["W_plantain_a", "W_dandelion_a", "W_dandelion_c", "W_clover_a", "W_dock_a"]
edge(26, lambda: -5.44 - r.uniform(.02, .16), lambda: r.uniform(-43.4, -36.1), Wd, (.4, .8)); edge(16, lambda: 3.44 + r.uniform(.02, .16), lambda: r.uniform(-38, -36.1), Wd, (.4, .8)); edge(34, lambda: -7.55 + r.uniform(.0, .10), lambda: r.uniform(-40.5, -30), G + ["W_dandelion_b"], (.35, .7)); edge(30, lambda: -10.45 - r.uniform(.0, .10), lambda: r.uniform(-40.5, -30), Wd, (.35, .75)); edge(26, lambda: r.uniform(3.6, 10.6), lambda: -38.1 + r.uniform(.03, .22), Wd + ["W_nettle_a", "W_dock_c"], (.5, 1.)); edge(30, lambda: -12.75 + r.uniform(.03, .2), lambda: r.uniform(-40.5, -34), Wd + ["W_nettle_b"], (.5, 1.)); edge(12, lambda: r.uniform(-1.5, 3.3), lambda: -33.5 + r.uniform(0, .07), G, (.35, .6)); edge(14, lambda: -4.6 + r.gauss(0, .2), lambda: -31.6 + r.gauss(0, .2), G, (.5, .8))
edge(70, lambda: r.uniform(-7.3, 10.5), lambda: r.uniform(-35.2, -30), ["W_dandelion_a", "W_dandelion_b", "W_dandelion_c", "W_dandelion_c", "W_clover_a", "W_clover_b", "W_clover_c", "W_plantain_b"], (.7, 1.1))
for x, y in ((-7.0, -30.2), (-12.2, -31.0), (5.4, -30.5)): p("L_maple_b", x, y, .8)
p("B_lilac_a", 9.3, -35.8, .9); p("B_rose_b", 5.6, -37.4, .9); p("B_viburnum_b", 7.6, -37.2, .75); p("B_lilac_c", -12.1, -37.6, .8)
hit = lambda x, y: any(a < x < c and b < y < d for a, b, c, d in ((-10.42, -42, -7.58, -29), (-1.57, -36, 3.4, -33.52), (-1.59, -34, -.6, -29)))
L = [q for q in L if q[0][0] != "W" or not hit(q[1], q[2])]; json.dump({"by": "STREET hero/plants.py", "plants": L}, open("C:/Backyard/world/src/STREET/S5_plants.json", "w"), indent=0); print(len(L), "plants")
