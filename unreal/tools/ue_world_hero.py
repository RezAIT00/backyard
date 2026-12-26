"""ue_world_hero.py STORE|HOME [tex|mat]: maps and master materials of WORLD's hero patches, from world/src/WORLD/hero/mats.py (the same file Cycles uses). Run before ue_area.py HS_WORLD / HH_WORLD:
  ./hero.sh STORE std ue_world_hero.py STORE + ue_area.py HS_WORLD"""
import sys, os; T = os.path.dirname(os.path.abspath(__file__)); H = os.path.expanduser("~/demos/backyard-pov/world/src/WORLD/hero"); sys.path[:0] = [T, H]
for m in ("xmat", "mats"): sys.modules.pop(m, None)
import unreal as U, ue_materials as M, xmat, mats; from ue_materials import G as G0, EA, AT, ME
P = sys.argv[1]; A = dict(STORE="HS", HOME="HH")[P]; F = mats.files(P); D = f"/Game/{A}_WORLD/Materials"
def asset(k): return "/Game/Shared/Textures/T_" + os.path.splitext(os.path.basename(F[k]))[0].replace(".", "_").replace(" ", "_")
class G(G0):
    def __init__(s, name, **k):
        s.p = f"{D}/{name}"; s.m = EA.load_asset(s.p) if EA.does_asset_exist(s.p) else AT.create_asset(name, D, U.Material, U.MaterialFactoryNew()); M.wipe(s.m); s.x = 0
        for a, v in dict(used_with_nanite=True, used_with_instanced_static_meshes=True, **k).items(): s.m.set_editor_property(a, v)
if "mat" not in sys.argv:
    C = U.TextureCompressionSettings; n = 0
    for k, f in F.items():
        role = "n" if k[:2] == "n_" else "orm" if k[:3] == "orm" else "base" if k[:2] == "b_" else "h"; q = asset(k); disk = U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()) + q[6:] + ".uasset"; new = not EA.does_asset_exist(q) or os.path.getmtime(f) > os.path.getmtime(disk); t = M.texture(f, "/Game/Shared/Textures", role)
        if t is None: raise RuntimeError("texture " + f)
        if new and k in ("u1", "u2"): t.set_editor_property("compression_settings", C.TC_BC7); t.set_editor_property("srgb", False); EA.save_asset(q, False)
        if k in ("u1", "u2", "n_patch") and not t.get_editor_property("never_stream"): t.set_editor_property("never_stream", True); EA.save_asset(q, False)      # lines and gum are one to three pixels wide: always the full map
        if k in ("u1", "u2", "n_patch") and t.get_editor_property("address_x") != U.TextureAddress.TA_CLAMP:      # the last flags stick out over the end of the map by up to 1.3 m: repeating, they showed the tone of the other end, 44 m away, in a hard line
            [t.set_editor_property(q_, U.TextureAddress.TA_CLAMP) for q_ in ("address_x", "address_y")]; U.log(f"BY clamp {k} saved {EA.save_asset(q, False)}")
        n += new
    U.log(f"BY hero maps {len(F)}, new {n}")
if "tex" not in sys.argv:
    for k in ("road", "walk", "kerb"): n = mats.master(f"{A}_{k}"); EA.does_asset_exist(f"{D}/{n}") or xmat.unreal(n, mats.ALL[f"{A}_{k}"], G, asset); U.log(f"BY {n} done")
