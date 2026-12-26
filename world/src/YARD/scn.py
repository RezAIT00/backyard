import bpy
s=bpy.context.scene; print("BY scene",s.name,s.render.engine,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma,s.render.resolution_x,s.render.resolution_y,s.cycles.samples,s.cycles.use_denoising,"comp",s.use_nodes,"cam",s.camera, s.camera and s.camera.data.sensor_width, s.camera and s.camera.data.angle_x, "world",s.world and s.world.name)
def t(c,d=0):
    print("BY"," "*d,c.name,len(c.objects),"hide" if c.hide_render else ""); 
    if d<3: [t(q,d+1) for q in c.children]
t(s.collection); print("BY libs",[l.filepath for l in bpy.data.libraries][:20]); print("BY lights",[(o.name,o.data.type,o.data.energy) for o in s.objects if o.type=="LIGHT"][:12])
print("BY cycles",s.cycles.max_bounces,s.cycles.transmission_bounces,s.cycles.diffuse_bounces,s.cycles.film_exposure)
