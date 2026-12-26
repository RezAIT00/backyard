"""the hero patch in Cycles: CREEKP.blend + FLORA's plants (loader from world/src/FLORA/cyc.py) under the film's sun and sky -> EXR in checks/CREEK/look/, then the film's eye curve (look.sh)
bl.sh - look.py [w=1280] [s=64] [far=26] [NAME ..]"""
import sys, json, os, bpy, numpy as np
R = "C:/Backyard"; av = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in av if "=" in a); want = [a for a in av if "=" not in a and a != "build"]; O = R + "/checks/CREEK/look"; os.makedirs(O, exist_ok=True); cams = [c for q in ("patch_cams", "fault_cams") for c in json.load(open(R + f"/checks/CREEK/{q}.json"))["shots"] if c["name"] != "warm" and (c["name"] in want or (not want and c["name"][1:2] == "_"))]
job = dict(out=O, world=["WORLD"] if kv.get("world", "1") == "1" else [], skip=["pole", "sign"], box=[-330, -190, -140, 10], plant=["FL_CREEKP"], far=float(kv.get("far", 20)), ground=None, shots=cams); jf = O + "/_job_" + "_".join(want or ["all"]) + ".json"; json.dump(job, open(jf, "w"))
if "build" in av: a_ = sys.argv; sys.argv = a_[:a_.index("--")]; p_ = R + "/world/src/CREEK/patch/pbuild.py"; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"), {"__name__": "__main__", "__file__": p_}); sys.argv = a_
src = open(R + "/world/src/FLORA/cyc.py", encoding="utf-8").read().replace("[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];", "0;").replace('if k != "T" else 400)', 'if k != "T" else 48)'); assert "else 48)" in src
def swap(a, b): global src; assert src.count(a) == 1, a; src = src.replace(a, b)
swap('if m.endswith(("_hero", "_big")): return m', 'if m.endswith(("_hero", "_big")) or m.startswith(("H_ckfeet", "T_ck")): return m')      # a foot belongs to its place and to its trunk, no stand-in from a sister
swap('img(t, f"{TEX}/FL_{name}_col.jpg")', 'img(t, ROOT + "/assets/creek/crk_mapledead.jpg" if small and name == "maple" else f"{TEX}/FL_{name}_col.jpg")')      # dead maple leaves, as ue_crk.py litter() does in the game
part1, part2 = src.split("cam = bpy.data.cameras.new", 1); sys.argv = sys.argv[:sys.argv.index("--") + 1] + [jf, "w=" + kv.get("w", "1280"), "s=" + kv.get("s", "64")]      # CREEKP.blend is already open: appending 13000 objects would take minutes
exec(compile(part1, "cyc", "exec"))
for o in list(bpy.data.objects):                      # WORLD's ground lies under mine
    if o.name.startswith("WORLD") and "creek" in o.name.lower(): o.hide_render = True
    if "_walk" in o.name: o.hide_render = True      # the hidden floor under the deck boards: where a board bends down it showed through as slanting lines
cy.max_bounces = 10; cy.transmission_bounces = 8; cy.volume_bounces = 0; cy.caustics_refractive = False; cy.caustics_reflective = False; cy.sample_clamp_indirect = 12; cy.adaptive_threshold = .03
part2 = ("cam = bpy.data.cameras.new" + part2).replace('sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93', 'sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "16"').replace('.jpg"; bpy.ops', '.exr"; bpy.ops'); exec(compile(part2, "cyc2", "exec"))
