# lists the materials of the weeds and tufts in EXTERIOR (diagnosis only)
import bpy
for n in ("weed", "tuft"):
    ms = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.get("ue_join") == "EXTERIOR_small_" + n:
            for s in o.material_slots:
                if s.material: ms.setdefault(s.material.name, []).append(o.name)
    for m, l in ms.items():
        nt = bpy.data.materials[m].node_tree; print("W", n, m, len(l), l[:3])
        for k in nt.nodes:
            i = {x.name: (tuple(round(q, 3) for q in x.default_value) if hasattr(x.default_value, "__len__") and not isinstance(x.default_value, str) else x.default_value) for x in k.inputs if not x.is_linked and hasattr(x, "default_value")} if k.type in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT", "MIX_SHADER") else ""
            print("  ", k.type, k.name, str(i)[:300])
        print("   links", [(a.from_node.name, a.from_socket.name, a.to_node.name, a.to_socket.name) for a in nt.links][:20])
    if ms:
        o = bpy.data.objects[l[0]]; print("  attrs", [(a.name, a.domain, a.data_type) for a in o.data.attributes], [u.name for u in o.data.uv_layers], len(o.data.polygons))
