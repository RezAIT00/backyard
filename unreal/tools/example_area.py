"""Smallest complete example of a new area. ./bl.sh - example_area.py   -> world/blend/TEST.blend, then ./bake.sh TEST && ./ue.sh ue_area.py TEST && ./main.sh Test_TEST TEST"""
import bpy, sys, math; sys.path[:0] = [r"C:/Backyard/unreal/tools", r"C:/Backyard/world"]; import uemat, plan
A = "TEST"; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; col = bpy.data.collections.new(A); bpy.context.scene.collection.children.link(col)
def box(name, loc, size, mat, data=None):
    if data is None:
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.transform(__import__("mathutils").Matrix.Diagonal((*size, 1))); [c.objects.unlink(o) for c in list(o.users_collection)]; col.objects.link(o); o.data.materials.append(mat); uemat.box_uv(o)
        b = o.modifiers.new("b", "BEVEL"); b.width = .01; b.segments = 2; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="b")
    else: o = bpy.data.objects.new(name, data); col.objects.link(o)
    o.name = name; o.location = loc; return o
brick = uemat.tile("TEST_brick", "brick_wall_006", size=2.0, tint=(1, .92, .88)); slab = uemat.tile("TEST_slab", "brushed_concrete_03", size=2.5); iron = uemat.flat("TEST_iron", (.02, .03, .025), rough=.35, metal=1)
x0, y0 = 30, -13.3; g = plan.z(x0, y0); box("TEST_wall", (x0, y0 + 2.5, g + 1.2), (6, .22, 2.6), brick); box("TEST_ground", (x0, y0, g - .1), (12, 8, .2), slab)
p = box("TEST_post0", (x0 - 3, y0 + 1, g + .5), (.09, .09, 1.1), iron)
for i in range(1, 9): box(f"TEST_post{i}", (x0 - 3 + .75 * i, y0 + 1, g + .5), None, None, p.data)          # same mesh data = instances in Unreal
uemat.metre_uv_check(bpy.data.objects["TEST_wall"]); bpy.ops.wm.save_as_mainfile(filepath=r"C:/Backyard/world/blend/TEST.blend"); print("saved")
