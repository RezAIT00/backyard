"""Read-only persistence test. Run via ./ue.sh ue_sound_check.py."""
import unreal as U,json
from pathlib import Path
W=Path(__file__).resolve().parents[2]/'world/src/SOUND'
actors=U.get_editor_subsystem(U.EditorActorSubsystem)
assert U.get_editor_subsystem(U.LevelEditorSubsystem).load_level('/Game/Maps/SOUND')
sources=json.loads((W/'sources.json').read_text())
seen=set();vols=[];events=0
for a in actors.get_all_level_actors():
 if isinstance(a,U.AudioVolume):
  vols.append(a.get_actor_label())
  assert a.get_editor_property('ambient_zone_settings').exterior_lpf<20000
  assert a.get_actor_bounds(False)[1].z>135
 if not isinstance(a,U.AmbientSound):continue
 c=a.get_component_by_class(U.AudioComponent);i=int(a.get_actor_label().split('_')[-1])
 name,x,y,z,r,v,p,g=sources[i]
 assert i not in seen
 seen.add(i)
 assert c.get_editor_property('sound').get_name()==name
 assert c.get_editor_property('override_attenuation')
 assert c.get_editor_property('attenuation_overrides').enable_occlusion
 assert c.get_editor_property('auto_activate')==bool(not g)
 if g:
  assert f'event={g}' in map(str,a.tags)
  events+=1
assert len(seen)==len(sources) and len(vols)==10
U.log(f'BY persisted {len(seen)} emitters, {events} events, {len(vols)} filter zones')
EA=U.EditorAssetLibrary
for f in (W/'wav').glob('*/*.wav'):
 a=EA.load_asset('/Game/SOUND/'+f.parent.name+'/'+f.stem)
 assert a and a.get_editor_property('looping')==f.stem.startswith('L_'),f
 assert a.get_editor_property('sound_class_object').get_name().startswith('SC_'),f
for n in ['Ambience','Things','Steps','Outdoor']:
 a=EA.load_asset('/Game/SOUND/Mix/SC_'+n)
 assert a.get_editor_property('parent_class').get_name()==('SC_Ambience' if n=='Outdoor' else 'SC_Master')
adj=EA.load_asset('/Game/SOUND/Mix/Mix_Indoors').get_editor_property('sound_class_effects')[0]
assert adj.get_editor_property('low_pass_filter_frequency')==1520.
U.log('BY wave flags, classes and closed-door LPF verified')
