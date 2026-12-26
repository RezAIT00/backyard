"""variant.py TAG SHAPE [AREA...]   a second set of my meshes with another Nanite setting, to compare frame time and look: export/AREA_TAG.json, same data (hard link), then ue_yard.py AREA_TAG+... test=LIGHT,YARD,PLANTS -> map Test_AREA_TAG"""
import sys, os, json; E = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../unreal/export/"); tag, shape = sys.argv[1:3]
for a in sys.argv[3:] or ["LAWN", "TREES"]:
    J = json.load(open(E + a + ".json")); J["area"] = f"{a}_{tag}"
    for r in J["meshes"]:
        if r["slots"][0][0] in ("blade", "leaf"): r["shape"] = shape
    json.dump(J, open(f"{E}{a}_{tag}.json", "w")); b = f"{E}{a}_{tag}.bin"
    if os.path.exists(b): os.remove(b)
    os.link(f"{E}{a}.bin", b); print(a, shape, len(J["meshes"]))
