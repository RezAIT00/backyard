"""flip.outward(o): turns the faces of house siding, shingles and foundation walls outwards (film coordinates)"""
import bmesh
def outward(o):
    """siding and foundation: away from the wall they lie on; shingles: up"""
    M = o.matrix_world; R = M.to_3x3(); b = bmesh.new(); b.from_mesh(o.data); L = []; up = "shingle" in o.name; con = "conc" in o.name
    for f in b.faces:
        n, c = (R @ f.normal).normalized(), M @ f.calc_center_median()
        if up: d = n.z
        elif c.x < -5.55 and abs(n.x) > .7: d = -n.x
        elif c.x > 7.35 and abs(n.x) > .7: d = n.x
        elif abs(c.y) < .05 and abs(n.y) > .7: d = n.y
        elif abs(c.y + 9.4) < .05 and abs(n.y) > .7: d = -n.y
        else: d = 0 if con else None
        if con and max(e.calc_length() for e in f.edges) < .6: continue
        if d is not None and d < 0 and (up or d < -.7): L.append(f)
    if L and not up and not con: L = [f for f in b.faces]                      # a wall of boards is one sheet: ends and undersides turn with it
    bmesh.ops.reverse_faces(b, faces=L); b.to_mesh(o.data); b.free(); o.data.update(); print("turned outwards", o.name, len(L), "of", len(o.data.polygons))
