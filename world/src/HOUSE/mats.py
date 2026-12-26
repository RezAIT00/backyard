import bpy, sys, collections
A=sys.argv[-1]
for m in bpy.data.materials:
    if not m.users or not m.node_tree: continue
    ts=collections.Counter(n.type for n in m.node_tree.nodes); f=[]
    for k in ("EMISSION","BSDF_TRANSPARENT","BSDF_GLASS","BSDF_REFRACTION","BSDF_TRANSLUCENT","LAYER_WEIGHT","FRESNEL","LIGHT_PATH","AMBIENT_OCCLUSION","BSDF_SHEEN","SUBSURFACE_SCATTERING","BSDF_GLOSSY","VOLUME_ABSORPTION"):
        if ts[k]: f.append(k)
    b=next((n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)
    if b:
        for k in ("Emission Strength","Transmission Weight","Alpha","Coat Weight","Sheen Weight","Subsurface Weight","Anisotropic"):
            i=b.inputs[k]; d={"Alpha":1}.get(k,0)
            if i.is_linked or abs(i.default_value-d)>1e-4: f.append(k+("*" if i.is_linked else "=%.2f"%i.default_value))
    if m.displacement_method!="BUMP" : f.append(m.displacement_method)
    if f: print("I",A,m.name,f,[o.name for o in bpy.data.objects if any(s.material==m for s in o.material_slots)][:3])
