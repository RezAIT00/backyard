"""Builds /Game/Maps/LIGHT: sun, the film's own sky as picture and as light, haze, the eye. Owner: LIGHT.   ./ue.sh ue_light.py x      then main.sh is not needed again: maps only refer to this level.
Units are the film's: sun 60 on a card facing it, sky radiance as in sky.exr, so a sunlit white card is 16 and the film's EV fits (outside about -2.8, room about +.6). Textures come from world/src/LIGHT/sky_ue.py."""
import unreal as U, os, math, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ue_materials as M, ue_post
EA = U.EditorAssetLibrary; LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); AT = M.AT
CON = U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()); SRC = os.path.expanduser("~/demos/backyard-pov/assets/light/").replace("\\", "/")
def prop(o, **k):
    for a, b in k.items():
        try: o.set_editor_property(a, b)
        except Exception as x: U.log_warning(f"BY LIGHT cannot set {a}: {str(x)[:160]}")
    return o
def picture(f, name, cube, **k):
    q = "/Game/LIGHT/" + name; u = CON + q[6:] + ".uasset"
    if not EA.does_asset_exist(q) or os.path.getmtime(SRC + f) > os.path.getmtime(u):
        t = prop(U.AssetImportTask(), filename=SRC + f, destination_path="/Game/LIGHT", destination_name=name, automated=True, replace_existing=True, save=False); AT.import_asset_tasks([t])
    a = EA.load_asset(q); U.log(f"BY LIGHT {name} is {type(a).__name__}"); prop(a, **k); EA.save_asset(q, False); return a
TC = U.TextureCompressionSettings
sky = picture("T_sky.exr", "T_sky", False, compression_settings=TC.TC_HDR_COMPRESSED, srgb=False, mip_gen_settings=U.TextureMipGenSettings.TMGS_NO_MIPMAPS, address_x=U.TextureAddress.TA_WRAP, address_y=U.TextureAddress.TA_CLAMP, never_stream=True, max_texture_size=8192)
cube = picture("T_skycube.hdr", "T_skycube", True, compression_settings=TC.TC_HDR_COMPRESSED, max_texture_size=1024, never_stream=True)
def meter():
    """what the eye looks at: Gaussian of 22 degrees around the middle, as post/adapt.py measures (for 78 degrees wide, 16:9)"""
    import struct, zlib
    p = os.path.join(U.Paths.project_saved_dir(), "T_meter.png"); W, H = 128, 72; t = math.tan(math.radians(39)); row = lambda j: b"\0" + bytes(int(round(255 * math.exp(-.5 * (math.degrees(math.atan(math.hypot(((i + .5) / W * 2 - 1) * t, ((j + .5) / H * 2 - 1) * t * H / W))) / 22) ** 2))) for i in range(W)); ch = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    open(p, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 0, 0, 0, 0)) + ch(b"IDAT", zlib.compress(b"".join(row(j) for j in range(H)))) + ch(b"IEND", b""))
    if not EA.does_asset_exist("/Game/LIGHT/T_meter"): AT.import_asset_tasks([prop(U.AssetImportTask(), filename=p, destination_path="/Game/LIGHT", destination_name="T_meter", automated=True, replace_existing=True, save=False)])
    a = EA.load_asset("/Game/LIGHT/T_meter"); prop(a, srgb=False, compression_settings=TC.TC_GRAYSCALE, mip_gen_settings=U.TextureMipGenSettings.TMGS_NO_MIPMAPS, address_x=U.TextureAddress.TA_CLAMP, address_y=U.TextureAddress.TA_CLAMP, never_stream=True); EA.save_asset("/Game/LIGHT/T_meter", False); return a
mask = meter()
def sky_material():
    """the panorama by view direction (no parallax anywhere on the map), clouds drift slowly to and fro (start = the film's sky), the sun's disc and its glow stay"""
    p = "/Game/LIGHT/M_Sky"; g = M.G.__new__(M.G); g.p = p; g.m = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset("M_Sky", "/Game/LIGHT", U.Material, U.MaterialFactoryNew()); M.wipe(g.m); g.x = 0
    prop(g.m, shading_model=U.MaterialShadingModel.MSM_UNLIT, two_sided=True, is_sky=True)
    t = g.n("TextureObjectParameter", parameter_name="sky", texture=sky, sampler_type=U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); v = g.n("CameraVectorWS"); tm = g.n("Time")
    g.out(g.hlsl("""float3 d=-V; d.y=-d.y; float3 s=float3(-.434084,.694680,.573576); float k=600*DR*(1-4*abs(frac(T/2400+.25)-.5))*max(d.z,0); k*=smoothstep(.07,.30,distance(d,s)); // the glow around the sun is part of the picture and must not drift away from it
 float2 q=d.xy-k*float2(.94,-.34); float el=atan2(d.z,length(q)); float yaw=atan2(-q.x,q.y); float2 uv=float2(.5-yaw/6.2831853,(1.5707963-el)/(1.5707963+.0349066)); uv.y=min(uv.y,1-1.5/2048);
 float3 c=Texture2DSampleLevel(Tx,TxSampler,uv,0).rgb; c=lerp(c,float3(1.1,1.05,.75),saturate((-.005236-d.z)/.03)); return distance(d,s)<.0046513?float3(29300,26700,22700):c;""", 3, V=v, T=tm, Tx=t, DR=g.sp("drift", .0004)), "EMISSIVE_COLOR"); return g.done()
if sys.argv[1:2] == ["eye"]: ue_post.make(); U.log(f"BY eye materials saved {EA.save_directory('/Game/LIGHT', True)}"); sys.exit(0)      # ./ue.sh ue_light.py eye = only the eye's materials, the level stays as it is
if "mats" in " ".join(sys.argv): M.default_orm(); M.make(); U.log("BY materials done")
msky = sky_material(); post = ue_post.make()


def sp(c, loc=(0, 0, 0), rot=(0, 0, 0)): a = AS.spawn_actor_from_class(c, U.Vector(*loc), U.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2])); a.tags = ["by"]; return a
def shops():
    """a box in each of the four shops: rays take the stored light where they land instead of lighting the spot again. 25 -> 16 ms among the shelves, not to be told apart (checks/LIGHT/pf5, m0pic). The mirror pass for glass stays on: without it the fridge doors look like holes. Only here: at home the full way stays"""
    import json; J = json.load(open(os.path.expanduser("~/demos/backyard-pov/world/src/TOWN/shells.json"), encoding="utf-8-sig"))
    for n in ("cafe", "bookshop", "hardware", "grocer"):
        h = J[n]; m = h["matrix_uvw_to_film"]; w = h["width"]; d = 11.5 if n in ("cafe", "bookshop") else 14.5; q = (w / 2, (.15 + d) / 2); x, y = (m[i][0] * q[0] + m[i][1] * q[1] + m[i][3] for i in (0, 1))
        v = sp(U.PostProcessVolume, (x * 100, -y * 100, (h["floor_z"] + 2.1) * 100), (0, 0, -h["rot_z_deg"])); v.set_actor_label("LIGHT_shop_" + n); v.set_actor_scale3d(U.Vector(w / 2, (d - .15) / 2, 2.5)); prop(v, unbound=False, priority=5, blend_radius=0, blend_weight=1); z = v.get_editor_property("settings")
        for a, b in dict(lumen_ray_lighting_mode=U.LumenRayLightingModeOverride.SURFACE_CACHE, lumen_final_gather_quality=1, lumen_max_roughness_to_trace_reflections=.3).items(): prop(z, **{"override_" + a: True, a: b})
        v.set_editor_property("settings", z); o, e = v.get_actor_bounds(False); U.log(f"BY shop box {n}: middle {o.x / 100:.1f} {-o.y / 100:.1f} {o.z / 100:.1f}, half size {e.x / 100:.1f} {e.y / 100:.1f} {e.z / 100:.1f}, mode {v.get_editor_property('settings').get_editor_property('lumen_ray_lighting_mode')}")
RAYS = U.LumenRayLightingModeOverride.HIT_LIGHTING_FOR_REFLECTIONS      # everywhere outside the shops and the living room: mirrors and shine in full, bounce light from the stored light. Against the film's own light as good as the full way (checks/LIGHT/m0film/table.txt)
def house():
    """living room and kitchen keep the full light. Rays per light probe: the engine rounds sqrt(quality) x 8 up to a power of two, 1 = 8x8, everything above = 16x16. 8x8 saves 1 to 2.5 ms and changes under 1 %, but leaves blotches on the smooth ceiling here; with stored bounce light the ceiling behind the kitchen lamp loses up to 39 of 255 (checks/LIGHT/pf7, pf8). LIGHT_sill: the full light begins before the doors, so nobody sees it switch"""
    for n, y0, y1, q, pr in (("LIGHT_house", -5.66, -.05, 1.5, 5), ("LIGHT_sill", -7.0, 1.5, 1, 4)):
        x0, x1, z0, z1 = -5.6, 7.4, -.4, 4.2; v = sp(U.PostProcessVolume, ((x0 + x1) * 50, -(y0 + y1) * 50, (z0 + z1) * 50)); v.set_actor_label(n); v.set_actor_scale3d(U.Vector((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)); prop(v, unbound=False, priority=pr, blend_radius=0, blend_weight=1); z = v.get_editor_property("settings")
        prop(z, override_lumen_final_gather_quality=True, lumen_final_gather_quality=q, override_lumen_ray_lighting_mode=True, lumen_ray_lighting_mode=U.LumenRayLightingModeOverride.HIT_LIGHTING); v.set_editor_property("settings", z); o, e = v.get_actor_bounds(False); z = v.get_editor_property("settings"); U.log(f"BY {n}: middle {o.x / 100:.2f} {-o.y / 100:.2f} {o.z / 100:.2f}, half size {e.x / 100:.2f} {e.y / 100:.2f} {e.z / 100:.2f}, quality {z.get_editor_property('lumen_final_gather_quality')} {z.get_editor_property('lumen_ray_lighting_mode')}")
def keep():
    import time
    for i in range(12):
        if LS.save_current_level(): return
        U.log("BY light: map file is open in another game, trying again"); time.sleep(5)
    U.log_error("BY LIGHT level NOT saved")
if sys.argv[1:2] == ["shops"]: LS.load_level("/Game/Maps/LIGHT"); AS.destroy_actors([x for x in AS.get_all_level_actors() if x.get_actor_label().startswith(("LIGHT_shop_", "LIGHT_house", "LIGHT_sill"))]); shops(); house(); E = [x for x in AS.get_all_level_actors() if x.get_actor_label() == "LIGHT_eye"][0]; z = E.get_editor_property("settings"); prop(z, override_lumen_final_gather_quality=True, lumen_final_gather_quality=1, override_lumen_ray_lighting_mode=True, lumen_ray_lighting_mode=RAYS); E.set_editor_property("settings", z); z = E.get_editor_property('settings'); U.log(f"BY eye: gather quality {z.get_editor_property('lumen_final_gather_quality')}, rays {z.get_editor_property('lumen_ray_lighting_mode')}, picture steps {len(z.get_editor_property('weighted_blendables').get_editor_property('array'))}"); keep(); U.log("BY light boxes done"); sys.exit(0)      # ./ue.sh ue_light.py shops = only the boxes and this one number
if EA.does_asset_exist("/Game/Maps/LIGHT"): LS.load_level("/Game/Maps/LIGHT"); old = [x for x in AS.get_all_level_actors() if type(x).__name__ not in ("WorldSettings", "Brush", "DefaultPhysicsVolume", "WorldDataLayers")]; [U.log(f"BY LIGHT stray actor {x.get_actor_label()} ({type(x).__name__}) removed") for x in old if "by" not in [str(q) for q in x.tags]]; AS.destroy_actors(old)      # never delete the file: others build with it all the time
else: LS.new_level("/Game/Maps/LIGHT", False)
# film: sun 32 degrees left of +Y (yard), elevation 35. Unreal X = film X, Y = -film Y. Light travels away from the sun.
az, el = math.radians(32), math.radians(35); to = (-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)); d = [-x for x in to]
s = sp(U.DirectionalLight, (0, 0, 1000), (0, math.degrees(math.asin(d[2])), math.degrees(math.atan2(d[1], d[0])))); c = s.light_component; s.root_component.set_mobility(U.ComponentMobility.MOVABLE); s.set_actor_label("LIGHT_sun")
prop(c, intensity=60, light_color=U.Color(r=255, g=231, b=196), use_temperature=False, light_source_angle=.533, light_source_soft_angle=0, atmosphere_sun_light=False, cast_shadows=True, indirect_lighting_intensity=1, volumetric_scattering_intensity=1, dynamic_shadow_distance_movable_light=20000)
c.set_light_color(U.LinearColor(1, .905, .77), True)      # True: the engine keeps light colours sRGB encoded, with False the sun is far too yellow
k = sp(U.SkyLight, (0, 0, 500)); q = k.light_component; q.set_mobility(U.ComponentMobility.MOVABLE); k.set_actor_label("LIGHT_skylight")
prop(q, real_time_capture=False, source_type=U.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP, cubemap=cube, cubemap_resolution=512, intensity=1, light_color=U.Color(r=255, g=255, b=255), lower_hemisphere_is_black=False, cast_shadows=True)
o = AS.spawn_actor_from_class(U.StaticMeshActor, U.Vector(0, 0, 0)); o.tags = ["by"]; o.set_actor_label("LIGHT_skydome"); m = o.static_mesh_component; m.set_mobility(U.ComponentMobility.MOVABLE); m.set_static_mesh(EA.load_asset("/Engine/BasicShapes/Sphere")); m.set_material(0, msky); o.set_actor_scale3d(U.Vector(60000, 60000, 60000)); m.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); m.set_collision_profile_name("NoCollision")
prop(m, cast_shadow=False, visible_in_ray_tracing=False, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False)
# haze: the film mixes 1-exp(-0.00052 per metre) of the horizon's own colour into everything beyond the fence. Horizon colours at 3 degrees: away from the sun 2.94, across 3.4, towards it 6.96
h = sp(U.ExponentialHeightFog, (0, 0, 0)); h.set_actor_label("LIGHT_haze")
prop(h.component, fog_density=.0075, fog_height_falloff=.002, fog_inscattering_luminance=U.LinearColor(3.15, 3.2, 3.65), directional_inscattering_luminance=U.LinearColor(3.9, 4.6, 5.1), directional_inscattering_exponent=2, directional_inscattering_start_distance=0, fog_max_opacity=1, start_distance=2000, fog_cutoff_distance=1500000, sky_atmosphere_ambient_contribution_color_scale=U.LinearColor(0, 0, 0))
v = sp(U.PostProcessVolume); v.set_actor_label("LIGHT_eye"); v.tags = ["by", "eye"]; prop(v, unbound=True); z = v.get_editor_property("settings")
def pps(**k):
    for a, b in k.items(): prop(z, **{"override_" + a: True, a: b})
pps(auto_exposure_method=U.AutoExposureMethod.AEM_BASIC, auto_exposure_meter_mask=mask, auto_exposure_bias=.15, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_min_brightness=-2.5, auto_exposure_max_brightness=6, auto_exposure_speed_up=2.2, auto_exposure_speed_down=1.6,
    bloom_intensity=0, vignette_intensity=0, lens_flare_intensity=0, scene_fringe_intensity=0, film_grain_intensity=0, ambient_occlusion_intensity=0, motion_blur_amount=0, motion_blur_max=0,
    dynamic_global_illumination_method=U.DynamicGlobalIlluminationMethod.LUMEN, reflection_method=U.ReflectionMethod.LUMEN, lumen_scene_lighting_quality=2, lumen_scene_detail=2, lumen_final_gather_quality=1, lumen_ray_lighting_mode=RAYS, lumen_scene_view_distance=20000, lumen_max_trace_distance=20000, lumen_reflection_quality=1)
prop(z, weighted_blendables=U.WeightedBlendables(array=[U.WeightedBlendable(weight=1, object=x) for x in post])); v.set_editor_property("settings", z)
shops(); house(); keep()
EA.save_directory("/Game/LIGHT", False); U.log("BY light done")
