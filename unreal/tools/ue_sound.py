"""Run via ./ue.sh ue_sound.py [force] after make.py and place.py."""
import unreal as U,sys,json
from pathlib import Path
W=Path(__file__).resolve().parents[2]/'world/src/SOUND'
EA=U.EditorAssetLibrary; AT=U.AssetToolsHelpers.get_asset_tools()
B='/Game/SOUND/'
def make(n,c):
 p=B+'Mix'
 return EA.load_asset(p+'/'+n) if EA.does_asset_exist(p+'/'+n) else AT.create_asset(n,p,getattr(U,c),getattr(U,c+'Factory')())
def save(a):
 import time
 if '/Mix/' in a.get_path_name() and 'remix' not in sys.argv and EA.does_asset_exist(a.get_path_name().split('.')[0]):
  # Don't rewrite existing mix packages while another game has them open.
  package=Path(U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()))/'SOUND/Mix'/(a.get_name()+'.uasset')
  if package.is_file():return
 for i in range(12):
  if EA.save_loaded_asset(a,False):return
  U.log(f'BY waiting for package {a.get_name()}');time.sleep(3)
 raise RuntimeError(a)
classes={n:make('SC_'+n,'SoundClass') for n in ['Master','Outdoor','Steps','Ambience','Things']}
for n,a in classes.items():
 kids={'Master':['Steps','Ambience','Things'],'Ambience':['Outdoor']}.get(n,[])
 a.set_editor_property('child_classes',[classes[k] for k in kids])
 if n!='Master':a.set_editor_property('parent_class',classes['Ambience' if n=='Outdoor' else 'Master'])
 p=a.get_editor_property('properties');p.set_editor_property('apply_ambient_volumes',True);a.set_editor_property('properties',p)
for a in classes.values():save(a)
save(make('Mix_Settings','SoundMix'))
indoor=make('Mix_Indoors','SoundMix')
adj=U.SoundClassAdjuster()
adj.set_editor_properties(dict(sound_class_object=classes['Outdoor'],low_pass_filter_frequency=1520.))
indoor.set_editor_properties(dict(sound_class_effects=[adj],fade_in_time=.46,fade_out_time=.34,duration=-1.))
save(indoor)
for n,decay,hf in [('hall',.31,.38),('livingroom',.48,.51),('shop',.72,.67),('woods',1.18,.39),('street',1.41,.63),('outdoor',.36,.42)]:
 a=make('RE_'+n,'ReverbEffect')
 a.set_editor_properties(dict(decay_time=decay,decay_hf_ratio=hf));save(a)
U.log('BY Mix ready')
files=sorted((W/'wav').glob('*/*.wav'))
tasks=[]
for f in files:
 dest=B+f.parent.name
 asset=Path(U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()))/'SOUND'/f.parent.name/(f.stem+'.uasset')
 if 'force' not in sys.argv and asset.exists() and asset.stat().st_mtime>=f.stat().st_mtime and EA.does_asset_exist(dest+'/'+f.stem):continue
 t=U.AssetImportTask()
 t.set_editor_properties(dict(automated=True,replace_existing=True,save=False,filename=f.as_posix(),destination_path=dest,factory=U.SoundFactory()))
 tasks.append(t)
for i in range(0,len(tasks),32): AT.import_asset_tasks(tasks[i:i+32])
bank={}
for f in files:
 group=f.parent.name
 a=EA.load_asset(B+group+'/'+f.stem)
 assert a and isinstance(a,U.SoundWave),f
 cls={'Outdoor':'Outdoor','Indoor':'Ambience','Steps':'Steps','Body':'Steps'}.get(group,'Things')
 a.set_editor_properties(dict(sound_class_object=classes[cls],looping=f.stem.startswith('L_')))
 if f.stem.startswith('L_'):a.set_editor_property('virtualization_mode',U.VirtualizationMode.RESTART)
 save(a);bank[f.stem]=a
U.log(f'BY {len(bank)} waves, {len(tasks)} imported')
LS=U.get_editor_subsystem(U.LevelEditorSubsystem); actors=U.get_editor_subsystem(U.EditorActorSubsystem)
lv='/Game/Maps/SOUND'
if EA.does_asset_exist(lv):
 LS.load_level(lv);actors.destroy_actors([a for a in actors.get_all_level_actors() if 'by' in map(str,a.tags)])
else:LS.new_level(lv,False)
src=json.loads((W/'sources.json').read_text()) if (W/'sources.json').exists() else []
for i,(name,x,y,z,r,v,p,gap) in enumerate(src):
 a=actors.spawn_actor_from_class(U.AmbientSound,U.Vector(100*x,-100*y,100*z))
 a.set_actor_label(f'{name}_{i:03}');a.set_folder_path('SOUND')
 a.tags=['by']+([f'event={gap}'] if gap else [])
 c=a.get_component_by_class(U.AudioComponent)
 att=U.SoundAttenuationSettings()
 att.set_editor_properties(dict(attenuate=True,spatialize=True,attenuation_shape_extents=U.Vector(r*14,0,0),falloff_distance=r*86,
  attenuate_with_lpf=True,lpf_radius_min=r*16,lpf_radius_max=r*100,lpf_frequency_at_min=19000.,lpf_frequency_at_max=3100.,
  enable_occlusion=True,occlusion_low_pass_filter_frequency=1650.,occlusion_volume_attenuation=.53,occlusion_interpolation_time=.33,
  enable_reverb_send=True,reverb_wet_level_min=.12,reverb_wet_level_max=.38))
 c.set_editor_properties(dict(sound=bank[name],volume_multiplier=v,pitch_multiplier=p,override_attenuation=True,attenuation_overrides=att,auto_activate=not bool(gap)))
volumes=json.loads((W/'volumes.json').read_text())
for n,x,y,z,w,d,h,yaw,outer,inner,priority in volumes:
 a=actors.spawn_actor_from_class(U.AudioVolume,U.Vector(100*x,-100*y,100*z))
 a.tags=['by'];a.set_actor_label('Filter_'+n);a.set_folder_path('SOUND')
 ext=a.get_actor_bounds(False)[1]
 assert ext.x>0 and ext.y>0 and ext.z>0
 a.set_actor_scale3d(U.Vector(50*w/ext.x,50*d/ext.y,50*h/ext.z))
 a.set_actor_rotation(U.Rotator(0,0,-yaw),False)
 interior=U.InteriorSettings()
 interior.set_editor_properties(dict(exterior_lpf=outer,interior_lpf=inner,exterior_volume=1.,interior_volume=.72 if priority>=5 else 1.,exterior_lpf_time=.55,interior_lpf_time=.55))
 a.set_editor_properties(dict(ambient_zone_settings=interior,priority=float(priority)))
U.log(f'BY {len(volumes)} filter volumes')
assert LS.save_current_level()
U.log(f'BY SOUND {len(src)} sources')
