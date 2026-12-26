"""Builds /Game/Maps/LIGHT: sun, sky, fog, post process. Owner: LIGHT. First rough version by MANAGER."""
import unreal as U, os, math
EA = U.EditorAssetLibrary; LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); f = os.path.join(U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()), "Maps", "LIGHT.umap")
if os.path.exists(f): os.remove(f)
LS.new_level("/Game/Maps/LIGHT", False)
def sp(c, loc=(0, 0, 0), rot=(0, 0, 0)): a = AS.spawn_actor_from_class(c, U.Vector(*loc), U.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2])); a.tags = ["by"]; return a
# film: sun azimuth 32 deg left of +Y (yard), elevation 35. Unreal X = film X, Y = -film Y. Light travels away from the sun.
az, el = math.radians(32), math.radians(35); to = (-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)); d = [-x for x in to]
s = sp(U.DirectionalLight, (0, 0, 1000), (0, math.degrees(math.asin(d[2])), math.degrees(math.atan2(d[1], d[0])))); c = s.light_component
for k, v in dict(intensity=60 / math.pi * math.pi, light_source_angle=.533, atmosphere_sun_light=True, dynamic_shadow_distance_movable_light=20000).items():
    try: c.set_editor_property(k, v)
    except Exception as x: U.log_warning(f"BY {k} {x}")
c.set_light_color(U.LinearColor(1, .9, .77)); s.root_component.set_mobility(U.ComponentMobility.MOVABLE)
sp(U.SkyAtmosphere); k = sp(U.SkyLight, (0, 0, 500)); k.light_component.set_mobility(U.ComponentMobility.MOVABLE); k.light_component.set_editor_property("real_time_capture", True)
LS.save_current_level(); U.log("BY light done")
