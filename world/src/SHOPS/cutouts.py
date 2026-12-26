"""photographs my scanned food on nothing (transparent) for labels: bl.sh - ../../world/src/SHOPS/cutouts.py  -> tex/cut/KEY.png"""
import bpy, sys, os, math; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); import bring; from mathutils import Vector
K = "tomato eggplant cabbage savoy carrot onion banana_bunch strawberry peach grapes pumpkin pineapple potato pepper_red pepper_green zucchini cucumber artichoke apple ginger kiwi lime lemon pomegranate pear egg garlic broccoli croissant_a cookie_a loaf_a red_onion tangerine watermelon sweet_potato".split()
sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; O = bring.ROOT + "/world/src/SHOPS/tex/cut/"; os.makedirs(O, exist_ok=True)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.9, .95, 1, 1); bg.inputs[1].default_value = .75
s = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); s.data.energy = 3.4; s.data.angle = .25; s.data.color = (1, .95, .87); sc.collection.objects.link(s); s.rotation_euler = Vector((.55, .5, -.75)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_start = .001
sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = .1
for k in K:
    try: ms = bring.get(k)
    except Exception as e: print("BY cut failed", k, e); continue
    ob = [bpy.data.objects.new(k, me) for me in ms]; [sc.collection.objects.link(o) for o in ob]; P = [Vector(c) for o in ob for c in o.bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2; r = (hi - lo).length
    d = Vector((-.45, -1, .55)).normalized(); cam.location = c + d * r * 3; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.data.ortho_scale = r * 1.02; bring.render(O + k + ".png", 520, 520, 40); [bpy.data.objects.remove(o) for o in ob]
print("BY cut", len(os.listdir(O)))
