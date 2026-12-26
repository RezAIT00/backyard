"""The film's body for the game.   cd unreal/tools; ./bl.sh ../../scene/backyard-pov-scene/publish/BODY.blend ../../world/src/GAME/body.py ; ./ue.sh ../../world/src/GAME/ue_body.py
Two skinned meshes on the same flat rig: what he sees of himself, and the head that only casts a shadow."""
import bpy, os
from mathutils import Matrix
R = r"C:/Backyard"; OUT = R + "/world/src/GAME/out"; os.makedirs(OUT, exist_ok=True); s = bpy.context.scene; rig = bpy.data.objects["BODY_rig"]; s.frame_set(1)
rig.animation_data_clear(); [setattr(b, "matrix_basis", b.matrix_basis.Identity(4)) for b in rig.pose.bones]; rig.data.pose_position = "REST"
SETS = dict(Body=["BODY_jeans", "BODY_shoe_l", "BODY_shoe_r", "BODY_sock", "BODY_torso", "BODY_sleeves", "BODY_hand_l", "BODY_hand_r"], Head=["BODY_head", "BODY_hairshell"]); DEC = dict(BODY_shoe_l=.3, BODY_shoe_r=.3); done = {}
def flat(o):
    """the shape without corrective keys, subdivided once where the film does it"""
    bpy.context.view_layer.objects.active = o; o.hide_set(False); o.hide_viewport = False; o.select_set(True)
    if o.data.shape_keys: o.shape_key_clear() if hasattr(o, "shape_key_clear") else None
    for m in list(o.modifiers):
        if m.type == "SUBSURF": m.levels = 1; bpy.ops.object.modifier_apply(modifier=m.name)
        elif m.type == "ARMATURE": pass
    if o.name in DEC: m = o.modifiers.new("d", "DECIMATE"); m.ratio = DEC[o.name]; bpy.ops.object.modifier_move_to_index(modifier="d", index=0); bpy.ops.object.modifier_apply(modifier="d")
    for g in [g for g in o.vertex_groups if g.name not in rig.data.bones]: o.vertex_groups.remove(g)
    o.select_set(False)
for o in list(bpy.data.objects):
    if o is not rig and o.name not in sum(SETS.values(), []): bpy.data.objects.remove(o)
for k, L in SETS.items():
    obs = [bpy.data.objects[n] for n in L]; [flat(o) for o in obs]; [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = k; done[k] = o; o.select_set(False); print("X", k, "verts", len(o.data.vertices), "uv", [u.name for u in o.data.uv_layers], "mats", [m.name for m in o.data.materials])
# the film never shows him from outside, so there is no neck: without one the shadow has a gap under the head
import bmesh; from mathutils import Vector
h = done["Head"]; vs = [h.matrix_world @ v.co for v in h.data.vertices]; lo = min(v.z for v in vs); low = [v for v in vs if v.z < lo + .06]; c = sum(low, Vector()) / len(low); b = done["Body"]; top = max((b.matrix_world @ v.co).z for v in b.data.vertices); print("X head from", round(lo, 3), "centre", [round(x, 3) for x in c], "body top", round(top, 3))
print("X bones", [(x.name, x.parent.name if x.parent else "", [round(q, 3) for q in x.head_local]) for x in rig.data.bones if any(k in x.name for k in ("neck", "head", "thumb", "index", "middle", "ring", "pinky", "wrist", "spine3"))])
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=.072, radius2=.058, depth=.20, matrix=Matrix.Translation((0, .01, 1.535)) @ Vector((0, .057, .17)).to_track_quat("Z", "Y").to_matrix().to_4x4()); me = bpy.data.meshes.new("neck"); bm.to_mesh(me); n = bpy.data.objects.new("neck", me); s.collection.objects.link(n); me.materials.append(h.data.materials[0])
hb = next(x.name for x in rig.data.bones if x.name in ("c_head", "head", "c_skull", "c_neck1", "c_neck0")); g = n.vertex_groups.new(name=hb); g.add(range(len(me.vertices)), 1, "REPLACE"); [x.select_set(x in (h, n)) for x in bpy.data.objects]; bpy.context.view_layer.objects.active = h; bpy.ops.object.join(); print("X neck on", hb)
# centimetres, so the engine gets bones of scale 1
S = Matrix.Scale(100, 4); [o.data.transform(S) for o in done.values()]; rig.data.transform(S); s.unit_settings.scale_length = .01
for k, o in done.items():
    [x.select_set(x in (o, rig)) for x in bpy.data.objects]; bpy.context.view_layer.objects.active = rig
    for m in o.modifiers:
        if m.type == "ARMATURE": m.object = rig
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/SK_{k}.fbx", use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False, mesh_smooth_type="FACE", use_tspace=False, use_mesh_modifiers=False)
print("X done", os.listdir(OUT))
