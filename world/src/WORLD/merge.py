"""merge.py: WORLD.{bin,json} from Blender (props, may be missing) + WGEO.{bin,json} from geo.py -> WORLD.{bin,json} for ue_area.py. Adds the ground materials. Blender's own files are kept as WPROP.*"""
import json, os, shutil, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))).replace("\\", "/"); E = R + "/unreal/export/"; A = R + "/assets/ph/"
def t(i, k, res="2k"):
    d = A + i; return next(f"{d}/{f}" for f in sorted(os.listdir(d)) if f"_{res}." in f and any(x in f.lower() for x in dict(b=("_diff", "_col"), orm=("_arm_",), n=("nor_dx",))[k]))
def many(l): return {f"{k}{i}": t(x, k) for i, x in enumerate(l) for k in ("b", "orm", "n")}
def tile(i, size, tint=(1, 1, 1), **k): return dict(base=t(i, "b"), orm=t(i, "orm"), n=t(i, "n"), tile=1 / size, tint=list(tint), var=.06, var_size=260, metal=0, **k)
GR = dict(parent="/Game/WORLD/Materials/M_WGround", tex=many(["withered_grass", "leafy_grass", "forest_leaves_04", "gravel_floor", "brown_mud_02"]), vec=dict(t0=(.18, .225, .20), t1=(.25, .34, .38), t2=(.34, .37, .50), t3=(.52, .66, .90), t4=(.88, .88, .85), far_grass=(.064, .086, .030)))
MAT = {**{f"WORLD_ground_{n}": GR for n in ("lawn_soil", "meadow_soil", "leaves", "gravel", "mud")}, "WORLD_asphalt_old": dict(parent="/Game/WORLD/Materials/M_WRoad", tex=many(["asphalt_01", "asphalt_02", "tarred_gravel"])),
       **{f"WORLD_{n}": dict(parent="/Game/WORLD/Materials/M_WConcrete", tex=many(["gravel_concrete", "concrete_floor_02", "dirty_concrete"]), num=dict(size=z, dirt=d), vec=dict(tint=c)) for n, z, d, c in (("kerb_concrete", 1.0, .30, (1.36, 1.31, 1.22)), ("slab_old", 1.15, .5, (1.60, 1.56, 1.47)), ("slab_new", 1.3, .15, (1.95, 1.90, 1.80)))}}
def pnt(rgb, wear=.2, rough=.42, metal=0., chalk=.25, p2=None, size=.8, **k): return dict(parent="/Game/WORLD/Materials/M_WPaint", tex=many(["rust_coarse_01"]), num=dict(wear=wear, rough=rough, metal=metal, chalk=chalk, rust_size=size, **k), vec=dict(paint=rgb, paint2=p2 or rgb))
def flat(rgb, rough=.5, metal=0., var=.06, **k):
    r, m = round(rough * 255), round(metal * 255); f = f"{R}/assets/flat/orm_{r}_{m}.png"
    if not os.path.exists(f): from PIL import Image; os.makedirs(R + "/assets/flat", exist_ok=True); Image.new("RGB", (8, 8), (255, r, m)).save(f)
    return dict(orm=f, tile=1, tint=list(rgb), var=var, var_size=120, rough_mul=1, rough_add=0, metal=1, **k)
SG = R + "/assets/other/WORLD/signs_"
MAT.update({f"WORLD_P_{k}": v for k, v in dict(galv=pnt((.40, .41, .42), .06, .46, .75, .1), rail=pnt((.36, .37, .375), .22, .55, .55, .15), can=pnt((.30, .32, .33), .16, .5), lamp=pnt((.012, .022, .017), .12, .38, 0, .12), meter=pnt((.115, .130, .135), .20, .44, 0, .30), hyd=pnt((.42, .035, .022), .26, .42, 0, .35, (.52, .50, .46)), red=pnt((.45, .03, .02), .1), black=pnt((.016, .016, .017), .16, .36), green=pnt((.03, .075, .045), .2), rusty=pnt((.20, .21, .20), .52, .6), brass=pnt((.42, .30, .11), .02, .35, .9, 0), blue=pnt((.022, .055, .165), .15, .36, 0, .3), padgreen=pnt((.045, .080, .050), .14, .5, 0, .45), ped=pnt((.20, .23, .17), .08, .55), shelter=pnt((.040, .095, .062), .22, .42, 0, .35), roof=pnt((.33, .34, .34), .33, .5, .5, .1), guard=pnt((.62, .42, .03), .08, .5), iron=pnt((.055, .052, .050), .30, .6, .35, 0, size=.5), reflect=pnt((.55, .30, .03), .0, .15)).items()})
MAT.update(WP_pole=tile("rough_wood", 1.3, (1, 1, 1), bump=1.3), WP_wood=tile("rough_wood", 1.1, (.95, .95, .95), bump=1.2), WP_wood_green=tile("rough_wood", .9, (.34, .52, .38), bump=1.), WP_wood_white=tile("rough_wood", .9, (2.6, 2.7, 2.8), bump=.7), WP_brick=tile("red_brick", 1.2), WP_stone=MAT["WORLD_slab_new"], WP_tar=tile("asphalt_02", 1.5, (.40, .40, .42)), WP_sandbag=tile("hessian_230", .5, (.9, .85, .75)),
    WP_signs=dict(base=SG + "base.png", orm=SG + "orm.png", n=SG + "n.png", tile=1, tint=[.92, .92, .92], var=.03, var_size=60, bump=1, metal=0), WP_meterp=dict(base=SG.replace("signs_", "meter_") + "base.png", orm=SG.replace("signs_", "meter_") + "orm.png", n=SG.replace("signs_", "meter_") + "n.png", tile=1, tint=[.95, .95, .95], var=.02, var_size=60, bump=1, metal=1), WP_porcelain=flat((.10, .045, .028), .18), WP_cable=flat((.022, .022, .022), .6), WP_plastic=flat((1, 1, 1), .55), WP_plastic_tan=pnt((.36, .29, .19), 0, .6, 0, .3), WP_lens=flat((.62, .64, .62), .22), WP_globe=flat((.74, .73, .69), .30), WP_shelter_glass=None, WP_wire=dict(parent="/Game/WORLD/Materials/M_WWire"))
MAT.update(WORLD_P_tower=pnt((.30, .37, .38), .13, .5, 0, .3), WORLD_P_mast=pnt((.55, .54, .50), .05, .5, 0, .2, (.42, .05, .03)), WF_leaf=dict(parent="/Game/WORLD/Materials/M_WFarTree"), WF_wall=flat((1, 1, 1), .75, var=.10), WF_pane=flat((.035, .045, .055), .12), WF_board=tile("weathered_planks", 2.2, (3.2, 3.2, 3.2), bump=.8), WF_roof=dict(tile("roof_slates_03", 2.4, (3.4, 3.4, 3.4), bump=1.)), WF_hay=tile("withered_grass", 1.1, (1.5, 1.35, .95), bump=1.2))
MAT.update(WP_sand=tile("brown_mud_02", 1.4, (1.5, 1.4, 1.25), bump=.6), WORLD_paver=dict(parent="/Game/WORLD/Materials/M_WConcrete", tex=many(["gravel_concrete", "concrete_floor_02", "dirty_concrete"]), num=dict(size=.55, dirt=.35), vec=dict(tint=(1.5, 1.5, 1.5))))
MAT.update(WP_seal=dict(tile("asphalt_02", .8, (.17, .17, .172), bump=.28), rough_mul=.75, rough_add=.10), WP_leaf=flat((1, 1, 1), .68, var=.12))
from scans import mat as ms; MAT.update({"WP_" + k: ms(k) for k in ("lid0", "lid1", "iron", "hyd0", "hyd1", "cone0", "cone1", "drain")}); MAT["WP_iron"].update(tile=2.54, var=.10, var_size=30)      # Megascans, scans.py
GLASS = {"WP_shelter_glass": dict(rough=.05, num=dict(dirt=1.))}; MAT = {k: v for k, v in MAT.items() if v}
g = json.load(open(E + "WGEO.json")); src = [(n, json.load(open(E + n + ".json"))) for n in ("WPROP", "WOBJ", "WFAR", "WPAV") if os.path.exists(E + n + ".json")] + [("WGEO", g)]
J = dict(area="WORLD", meshes=[], leaf={}, cls={}, glass={}, tile={}, mat={}); off = 0
with open(E + "WORLD.tmp", "wb") as o:
    for n, j in src:
        for r in j["meshes"]: r["off"] += off; J["meshes"].append(r)
        for k in ("leaf", "cls", "glass", "tile", "mat"): J[k].update(j.get(k, {}))
        with open(E + n + ".bin", "rb") as f: shutil.copyfileobj(f, o, 1 << 24)
        off = o.tell()
J["tile"].update(MAT); J["glass"].update(GLASS); [q.__setitem__(0, "glass") for r in J["meshes"] for q in r["slots"] if q[1] in GLASS]; miss = {q[1] for r in J["meshes"] for q in r["slots"] if q[1] not in J[q[0]]} if all(q[0] in ("tile", "glass") for r in J["meshes"] for q in r["slots"]) else set(); print("no material:", miss) if miss else None; import time
for _ in range(400):                                                         # an import may still be reading the old file
    try: os.replace(E + "WORLD.tmp", E + "WORLD.bin"); break
    except PermissionError: time.sleep(2)
json.dump(J, open(E + "WORLD.json", "w")); print("WORLD", len(J["meshes"]), "meshes", round(off / 1e6), "MB")
