# the ways the robot walks for my own tests -> world/src/HOUSE/walk_in.json, walk_out.json (film metres). WALKPATH=...walk_in.json MAP=/Game/Maps/Test_HERO_HOME ./walk.sh check
import json, os
D = os.path.dirname(os.path.abspath(__file__))
IN = [(0, -.9), (.3, -1.5), (3.15, -1.5), (3.2, -4.75), (.9, -4.8), (.2, -3.4), (-.6, -3.6), (-1.3, -3.45), (-.6, -3.6), (-.2, -5.2), (-.1, -6.6), (.2, -7.14), (-.3, -7.17), (-1.9, -7.17), (-2.0, -7.9), (-1.9, -7.17), (-.3, -7.17), (.2, -7.35), (1.0, -7.35), (1.75, -6.7), (1.2, -7.6), (1.2, -10.2)]
OUT = [(1.2, -7.2), (1.2, -8.3), (1.2, -10.3), (1.2, -12.5), (1.2, -16.4), (1.2, -17.6), (5.6, -17.6), (5.6, -11.2), (3.2, -12.2), (-3.5, -12.2), (-6.4, -10.6), (-6.4, -5.0), (-6.4, -1.0)]
for n, P, z in (("walk_in", IN, lambda y: 0 if y > -9.3 else -.1), ("walk_out", OUT, lambda y: 0 if y > -9.3 else -.27)): json.dump(dict(path=[[x, y, z(y)] for x, y in P]), open(f"{D}/{n}.json", "w")); print(n, len(P))
