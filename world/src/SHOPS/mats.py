"""Shop materials by name: mats.m("oak"). Made the first time they are used. Names tell GAME's footsteps what they are (wood, tile, rug, metal)."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); ROOT = HERE.rsplit("/world/", 1)[0]
for p in (HERE, ROOT + "/unreal/tools"): p in sys.path or sys.path.insert(0, p)
import uemat; TEX = HERE + "/tex/"
def W(n, tint, size=1., grain="u", **k): return lambda nm: _g(uemat.tile(nm, files=dict(base=f"{TEX}w_{n}_base.png", orm=f"{TEX}w_{n}_orm.png", n=f"{TEX}w_{n}_n.png"), size=size, tint=tint, **{"var": .06, **k}), grain)
def P(id, size, tint=(1, 1, 1), grain="u", **k): return lambda nm: _g(uemat.tile(nm, id, size=size, tint=tint, **{"var": .08, **k}), grain)
def _g(m, g): m["grain"] = g; return m
def G(rgb, s): return lambda nm: uemat.glow(nm, rgb, s)
def hexl(h, k=1.): h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(k * (x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4) for x in c)
D = dict(
 # floors
 cafe_tile=P("floor_tiles_06", 1.35, (1.1, 1.06, .98), rough_mul=.62), wood_floor_books=P("wood_floor_worn", 2.0, (.62, .55, .5), rough_mul=.85), wood_floor_hard=P("plank_flooring_04", 2.4, (1.9, 2.0, 2.2), "v", rough_mul=1.05), wood_floor_back=P("wood_floor_worn", 2.0, (.8, .74, .68)), grocer_tile=P("checkered_pavement_tiles", 2.4, (1.55, 1.5, 1.4), rough_mul=.7), concrete_back=P("brushed_concrete", 2.5, (1.6, 1.6, 1.6)), terrazzo_tile=P("terrazzo_tiles", 1.8, (1.3, 1.3, 1.25), rough_mul=.6),
 # walls and ceilings
 plaster_cream=P("painted_plaster_wall", 2.6, (1.45, 1.4, 1.22)), plaster_white=P("painted_plaster_wall", 2.6, (1.55, 1.58, 1.5)), plaster_green=P("painted_plaster_wall", 2.6, (.34, .5, .38)), plaster_ochre=P("painted_plaster_wall", 2.6, (1.25, 1.02, .62)), ceiling=P("painted_plaster_wall", 3., (1.75, 1.78, 1.62)), brick_in=P("red_brick_03", 2.0, (1.5, 1.35, 1.3)), brick_paint=P("painted_worn_brick", 2.0, (1.45, 1.5, 1.7)), tiles_white=P("long_white_tiles", 1.5, (1.12, 1.14, 1.12), rough_mul=.55),
 # wood
 oak=P("oak_veneer_01", 1.5, (.9, .82, .72), "v"), oak_dark=P("oak_veneer_01", 1.5, (.42, .33, .26), "v"), walnut=P("dark_wood", 1.6, (.62, .72, .8)), worn_top=P("wood_table_worn", 1.6, (1.15, 1.05, .95)), worn_dark=P("wood_table_worn", 1.6, (.62, .55, .5)), pine=P("wood_floor_worn", 3.0, (1.15, 1.12, 1.0)), ply=P("plywood", 1.6, (1.25, 1.2, 1.1)), crate=P("rough_wood", 1.6, (1.7, 1.5, 1.2), "v"), chop=P("wooden_floor_02", 1.4, (.95, .9, .85)), veneer=P("black_walnut_veneer_01", 1.4), cabinet=P("wood_cabinet_worn_long", 2., (1.1, 1., .95), "v"), osb=P("oriented_strand_board", 1.8), wood_pale=W("wood", (.78, .6, .4), .8), wood_red=W("wood", (.42, .16, .08), .8),
 # paint
 paint_teal=W("paint", hexl("#2f5f5c")), paint_cream=W("paint", hexl("#e4d8bb")), paint_white=W("paint", hexl("#ebe7dc")), paint_green=W("paint", hexl("#2c4a37")), paint_sage=W("paint", hexl("#8d9c80")), paint_black=W("paintnew", hexl("#1d1d1f")), paint_red=W("paint", hexl("#8c2c22")), cream_new=W("paintnew", hexl("#e4d8bb")), paint_grey=W("paintnew", hexl("#73777a")), paint_blue=W("paint", hexl("#3c5672")), paint_mustard=W("paint", hexl("#bd8d36")), enamel_white=W("paintnew", hexl("#f0eee8"), rough_mul=.6), enamel_green=W("paintnew", hexl("#2e5a45"), rough_mul=.55), enamel_red=W("paintnew", hexl("#a1281d"), rough_mul=.5), enamel_cream=W("paintnew", hexl("#eadfc2"), rough_mul=.5),
 # metal
 steel=W("metal", (.62, .62, .63), .5), chrome=W("polished", (.75, .76, .78), .5), brass=W("brass", (.80, .56, .24), .4), copper=W("brass", (.80, .40, .24), .4), iron=W("iron", (.11, .11, .115), .5), iron_grey=W("polished", (.27, .27, .28), .5, rough_add=.18), tin=W("metal", (1., 1., .98), .5, rough_add=-.08), zinc=W("metal", (.5, .52, .54), .7, rough_add=.15), alu=W("polished", (.8, .81, .82), .5, rough_add=.12),
 # other
 ceramic=W("ceramic", (.86, .85, .81), .5), ceramic_blue=W("ceramic", hexl("#6f8ea3"), .5), ceramic_green=W("ceramic", hexl("#5f7d63"), .5), ceramic_dark=W("ceramic", (.05, .05, .055), .5), stoneware=W("stoneware", (.72, .66, .56), .4), stoneware_blue=W("stoneware", hexl("#5d7890"), .4), marble=P("marble_01", 1.8, (1.9, 2.2, 2.7), rough_mul=.35), plastic_black=W("plastic", (.03, .03, .032), .4), plastic_white=W("plastic", (.78, .77, .74), .4), plastic_red=W("plastic", hexl("#b3281f"), .4), plastic_blue=W("plastic", hexl("#2b5d8c"), .4), plastic_green=W("plastic", hexl("#3f7a48"), .4), plastic_yellow=W("plastic", hexl("#e0aa24"), .4), rubber=W("plastic", (.025, .025, .025), .4, rough_add=.3),
 paper=W("paper", (.9, .88, .82), .5), kraft=W("kraft", (.62, .44, .26), .5), card=W("kraft", (.7, .64, .54), .5), pages=W("pages", (.95, .93, .86), .05), cloth=W("fabric", (1, 1, 1), .35), bookcloth=W("fabric", (1, 1, 1), .09), bookcard=W("plastic", (1, 1, 1), .5, rough_add=.1), rope=W("rope", (.68, .54, .33), 1.), rope_white=W("rope", (.85, .83, .78), 1.), rope_blue=W("rope", (.12, .28, .5), 1.), slate=W("chalk", (1, 1, 1), 1.), coffee=lambda nm: uemat.flat(nm, (.035, .015, .006), rough=.08), foam=lambda nm: uemat.flat(nm, (.58, .38, .2), rough=.5), ground_beans=lambda nm: _g(uemat.tile(nm, files=dict(base=TEX + "w_beans_base.png", orm=TEX + "w_beans_orm.png", n=TEX + "w_beans_n.png"), size=.09, var=.0), "u"), ground_tea=P("brown_mud_02", .25, (.35, .3, .2)), oats=P("gravel_floor", .3, (1.9, 1.8, 1.6)), hessian=P("hessian_230", .8), leather=P("brown_leather", 1.0, (.8, .75, .7)), leather_red=W("leather", hexl("#6d2a22"), .5), leather_green=W("leather", hexl("#2d4434"), .5), linen=P("rough_linen", .8, (1.7, 1.35, .85)), soil=P("brown_mud_02", .8, (.8, .7, .6)), white=lambda nm: uemat.flat(nm, (.8, .79, .76), rough=.6), black=lambda nm: uemat.flat(nm, (.01, .01, .011), rough=.6), chalk_line=lambda nm: uemat.flat(nm, (.82, .82, .78), rough=.95), gold=W("brass", (.95, .68, .28), .4, rough_add=.05),
 cush_a=W("fabric", hexl("#b5863a"), .12), cush_b=W("fabric", hexl("#5a7f86"), .12), cork=P("gravel_floor", .5, (1.0, .82, .55)), mirror=lambda nm: uemat.flat(nm, (.80, .83, .81), .03, 1.), peg=lambda nm: uemat.tile(nm, files=dict(base=TEX + "w_peg_base.png", orm=TEX + "w_peg_orm.png", n=TEX + "w_peg_n.png"), size=.2, var=.06), rug_b=lambda nm: uemat.tile(nm, files=dict(base=TEX + "rug_b_base.png", orm=TEX + "rug_b_orm.png", n=TEX + "rug_b_n.png"), size=1, var=.05), rug=lambda nm: uemat.tile(nm, files=dict(base=TEX + "rug_a_base.png", orm=TEX + "rug_a_orm.png", n=TEX + "rug_a_n.png"), size=1, var=.05),
 # light
 bulb=G((1, .78, .48), 26.), bulb_soft=G((1, .8, .52), 9.), shade_warm=G((1, .74, .42), 4.), tube=G((1, .95, .86), 13.), led=G((1, .86, .66), 11.), glow_green=G((.2, 1., .4), 5.), fridge=G((.93, .97, 1.), 10.),
 glass=lambda nm: uemat.glass(nm, .015, (.93, .97, .95)), glass_jar=lambda nm: uemat.glass(nm, .03, (.93, .96, .95)), glass_green=lambda nm: uemat.glass(nm, .03, (.25, .5, .28)), glass_amber=lambda nm: uemat.glass(nm, .04, (.6, .28, .06)), water=lambda nm: uemat.glass(nm, .01, (.95, .97, .97)))
C = {}
def m(n):
    if n not in C: C[n] = D[n]("SH_" + n); C[n]["grain"] = C[n].get("grain", "u"); C[n].get("col_nodes") and uemat.use_col(C[n])
    return C[n]
def dye(base, name, rgb, **k):
    """same worn surface in another colour (linear rgb or #hex)"""
    if name not in C: C[name] = uemat.use_col(W(base, hexl(rgb) if isinstance(rgb, str) else rgb, **k)("SH_" + name))
    return C[name]
ATL = {}
def atlas(name, rough_mul=1., metal=1., glow=0):
    """-> (material, {key: [u0,v0,u1,v1,...]}) for a picture sheet made by art.py"""
    k = name + ("_glow" if glow else "")
    if k not in ATL:
        f = dict(base=f"{TEX}{name}_base.png", orm=f"{TEX}{name}_orm.png")
        if os.path.exists(f"{TEX}{name}_n.png"): f["n"] = f"{TEX}{name}_n.png"
        q = uemat.glow("SH_" + k, (1, .93, .8), glow, tex=f["base"], size=1) if glow else uemat.tile("SH_" + name, files=f, size=1, var=.03, rough_mul=rough_mul, metal=metal); q["grain"] = "u"; uemat.use_col(q); ATL[k] = (q, json.load(open(f"{TEX}{name}.json")))
    return ATL[k]
