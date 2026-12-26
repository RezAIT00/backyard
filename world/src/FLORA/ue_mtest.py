import unreal as U, sys
ME, EA = U.MaterialEditingLibrary, U.EditorAssetLibrary
U.log("BY ME " + str([x for x in dir(ME) if any(k in x.lower() for k in ("err", "stat", "compil", "usage"))]))
for n in ("M_FBlade", "M_FLeafT", "M_FLeafP", "M_FVcT", "M_FVcP", "M_FBark"):
    m = EA.load_asset("/Game/FLORA/Materials/" + n)
    ME.recompile_material(m); s = ME.get_statistics(m)
    U.log(f"BY {n} ps {s.num_pixel_shader_instructions} vs {s.num_vertex_shader_instructions} samples {s.num_pixel_texture_samples} interp {s.num_interpolator_scalars if hasattr(s,'num_interpolator_scalars') else ''} nanite {m.get_editor_property('used_with_nanite')} asm {[ (p, m.get_editor_property(p)) for p in ('used_with_nanite','used_with_instanced_static_meshes','used_with_voxels') if hasattr(m, p) or True and p in dir(m)]}")
