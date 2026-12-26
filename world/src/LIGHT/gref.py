"""gref.py    the grocer as SHOPS' film.py lights it, but linear and in two parts per camera: _day (sun, sky, bounce) and _lamp (the shop's own lamps at their real boost). Cameras: SHOPS/store_shots.json -> checks/LIGHT/gr2/*.exr
   cd unreal/tools; ./bl.sh ../../world/blend/GROCER.blend ../../world/src/LIGHT/gref.py -- GROCER grocer"""
import os; R0 = "C:/Backyard"; s = open(R0 + "/world/src/SHOPS/film.py", encoding="utf-8").read(); exec(compile(s[:s.index("for s in a[2:]:")], "film.py", "exec"))
O = R0 + "/checks/LIGHT/gr2/"; os.makedirs(O, exist_ok=True); L = [o for o in sc.collection.all_objects if o.type == "LIGHT" and o.name != "LIGHT_sun" and not o.name.startswith("LIGHT_sun")]; sun = [o for o in sc.collection.all_objects if o.type == "LIGHT" and o not in L]
print("BY lamps", len(L), "suns", len(sun), "samples", sc.cycles.samples); wd = sc.world; dark = bpy.data.worlds.new("dark"); dark.use_nodes = True; bg = next(n for n in dark.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[1].default_value = 0
for q in json.load(open(R0 + "/world/src/SHOPS/store_shots.json"))["shots"]:
    if q["name"][0] == "_": continue
    cam.location = Vector(q["pos"]); f = Vector(q["fwd"]).normalized(); cam.rotation_euler = f.to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(q["hfov"])
    for part in ("day", "lamp"):
        for o in L: o.hide_render = part == "day"
        for o in sun: o.hide_render = part == "lamp"
        sc.world = wd if part == "day" else dark; sc.render.filepath = O + f"{q['name']}_{part}.exr"; t1 = time.time(); bpy.ops.render.render(write_still=True); print("BY", q["name"], part, round(time.time() - t1, 1), "s")
