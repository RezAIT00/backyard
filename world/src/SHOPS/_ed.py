s = open("signs.py", encoding="utf-8").read()
def rep(a, b):
    global s; n = s.count(a); assert n == 1, (n, a[:100]); s = s.replace(a, b)
rep('def wall_tree(i):', '''def door_glass(i, c, rz):
    """how far behind the middle of the door the inner face of its glass lies (door frame: +y = into the shop)"""
    n = Vector((math.sin(math.radians(rz)), -math.cos(math.radians(rz)), 0)); c = Vector(c)
    for f_, n_ in ((HSB, f"HS_TOWN_door_{i}_glass"), (TWB, f"TOWN_door_{i}_glass"), (HSB, f"HS_TOWN_{i}_glass"), (TWB, f"TOWN_{i}_glass")):
        with bpy.data.libraries.load(f_, link=False) as (x, y): y.objects = [q for q in x.objects if q == n_]
        o = next((o for o in y.objects if o), None)
        if not o: continue
        t = BVHTree.FromPolygons([tuple(o.matrix_basis @ v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); L_ = [-(h - c).dot(n) for z in (1.35, 1.42, 1.70) for h in (t.ray_cast(c + Vector((0, 0, z)) - n * .25, n, .5)[0],) if h]
        if L_: print("BY door", i, n_, "inner face", [round(q * 1000, 1) for q in L_], "mm"); return max(L_)
    print("BY door", i, "NO GLASS"); return None
def wall_tree(i):''')
a = s.index("        dg = B()      # the door glass lies 98 mm"); e = s.index("        S.add(dg, f\"SIGNS_door_{i}\""); blk = s[a:e]
blk = blk.replace("        dg = B()      # the door glass lies 98 mm in front of the door's middle: hours stick to it, OPEN hangs from a sucker on a thread. Own object: it swings with the door", "        dg = B(); dy = door_glass(i, door[\"film_center\"], rz); dy = 0. if dy is None else dy + .0975      # hours stick to the inside of the door glass (y = -.0975 in these numbers), OPEN hangs from a sucker on a thread. Own object: it swings with the door")
assert blk.count('with dg.at(door["film_center"], rz):') == 1; blk = blk.replace('with dg.at(door["film_center"], rz):', 'with dg.at(door["film_center"], rz), dg.at((0, dy, 0), 0):')
assert blk.count("y_, 1.42") == 1 and blk.count("-.0935") == 1 and blk.count("-.0927") == 1; blk = blk.replace("-.0935", "-.0967").replace("-.0927", "-.0949")
s = s[:a] + blk + s[e:]; compile(s, "signs.py", "exec"); open("signs.py", "w", encoding="utf-8", newline="\n").write(s); print("ok"); print(blk[:900])
