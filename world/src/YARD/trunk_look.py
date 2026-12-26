"""quick Cycles look at the new trunk: bl.sh - trunk_look.py OUTDIR [spp]"""
import bpy,sys,os,math,numpy as np; from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index("--")+1:]; o=os.path.abspath(a[0]); os.makedirs(o,exist_ok=True); R="C:/Backyard/"; Z=np.load(R+"checks/YARD/trunk_new.npz"); s=bpy.context.scene; [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]
P,T,N,UV,C=[Z[k] for k in ("P","T","N","UV","C")]; me=bpy.data.meshes.new("t"); me.vertices.add(len(P)); me.vertices.foreach_set("co",P.astype(np.float32).ravel()); me.loops.add(len(T)*3); me.loops.foreach_set("vertex_index",T.ravel().astype(np.int32)); me.polygons.add(len(T)); me.polygons.foreach_set("loop_start",np.arange(len(T),dtype=np.int32)*3); me.polygons.foreach_set("use_smooth",np.ones(len(T),bool)); u=me.uv_layers.new(name="u"); u.data.foreach_set("uv",UV.ravel()); c=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); c.data.foreach_set("color",C.astype(np.float32).ravel()); me.update(); me.validate(); ob=bpy.data.objects.new("t",me); s.collection.objects.link(ob)
m=bpy.data.materials.new("m"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=[x for x in n if x.type=="BSDF_PRINCIPLED"][0]
def img(p,cs): t=n.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(p); t.image.colorspace_settings.name=cs; return t
def V(f,*x):
    q=n.new("ShaderNodeVectorMath"); q.operation=f
    for i,y in enumerate(x):
        if hasattr(y,"links"): l.new(y,q.inputs[i])
        else: q.inputs[i].default_value=y
    return q.outputs[0]
def S(f,*x):
    q=n.new("ShaderNodeMath"); q.operation=f
    for i,y in enumerate(x):
        if hasattr(y,"links"): l.new(y,q.inputs[i])
        else: q.inputs[i].default_value=y
    return q.outputs[0]
def mix(f,A,B):
    q=n.new("ShaderNodeMix"); q.data_type="RGBA"
    for i,y in ((0,f),(6,A),(7,B)):
        if hasattr(y,"links"): l.new(y,q.inputs[i])
        else: q.inputs[i].default_value=y
    return q.outputs[2]
d=img(R+"unreal/export/tex/YARD_trunk_base.png","sRGB").outputs[0]; at=n.new("ShaderNodeVertexColor"); at.layer_name="Col"; se=n.new("ShaderNodeSeparateColor"); l.new(at.outputs[0],se.inputs[0]); sc=n.new("ShaderNodeSeparateColor"); l.new(d,sc.inputs[0]); r_,g_,b_=sc.outputs
orm=img(R+"unreal/export/tex/YARD_trunk_orm.png","Non-Color"); so=n.new("ShaderNodeSeparateColor"); l.new(orm.outputs[0],so.inputs[0]); ao=so.outputs[0]; hg=so.outputs[2]
# the same as M_TrunkBark
lum=S("ADD",S("ADD",S("MULTIPLY",r_,.35),S("MULTIPLY",g_,.55)),S("MULTIPLY",b_,.10)); gr=S("MULTIPLY",S("SUBTRACT",S("DIVIDE",g_,S("ADD",S("MULTIPLY",S("ADD",r_,b_),.5),.002)),1.02),2.2); gr=S("MINIMUM",S("MAXIMUM",gr,0),1)
cc=n.new("ShaderNodeCombineColor"); l.new(S("MULTIPLY",lum,1.22),cc.inputs[0]); l.new(S("MULTIPLY",lum,1.0),cc.inputs[1]); l.new(S("MULTIPLY",lum,.80),cc.inputs[2]); neutral=cc.outputs[0]
col=mix(S("MULTIPLY",gr,S("SUBTRACT",1.0,S("MULTIPLY",se.outputs[1],.85))),d,neutral); col=mix(.25,col,neutral); col=mix(S("MULTIPLY",S("POWER",hg,2.),.30),col,V("MULTIPLY",neutral,(1.25,1.3,1.42))); col=V("MULTIPLY",col,(1.35,1.35,1.35)); col=mix(S("MULTIPLY",se.outputs[0],.75),col,(.060,.043,.030,1)); col=mix(se.outputs[2],col,(.045,.030,.020,1))
l.new(col,b.inputs["Base Color"]); l.new(so.outputs[1],b.inputs["Roughness"]); b.inputs["Specular IOR Level"].default_value=.3
nt=img(R+"unreal/export/tex/YARD_trunk_n.png","Non-Color"); sn=n.new("ShaderNodeSeparateColor"); l.new(nt.outputs[0],sn.inputs[0]); cn=n.new("ShaderNodeCombineColor"); l.new(sn.outputs[0],cn.inputs[0]); l.new(S("SUBTRACT",1.,sn.outputs[1]),cn.inputs[1]); l.new(sn.outputs[2],cn.inputs[2]); nm=n.new("ShaderNodeNormalMap"); nm.uv_map="u"; l.new(cn.outputs[0],nm.inputs[1]); l.new(nm.outputs[0],b.inputs["Normal"]); me.materials.append(m)
g=bpy.data.materials.new("g"); g.use_nodes=True; [x for x in g.node_tree.nodes if x.type=="BSDF_PRINCIPLED"][0].inputs[0].default_value=(.05,.08,.02,1); bpy.ops.mesh.primitive_plane_add(size=60,location=(-4,10,-.06)); bpy.context.object.data.materials.append(g)
w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; bg=[x for x in w.node_tree.nodes if x.type=="BACKGROUND"][0]; bg.inputs[0].default_value=(.50,.66,1,1); bg.inputs[1].default_value=.9
L=bpy.data.lights.new("s","SUN"); L.energy=9; L.angle=.01; L.color=(1,.86,.68); lo=bpy.data.objects.new("s",L); s.collection.objects.link(lo); lo.rotation_euler=Vector((-.434,.695,.35)).to_track_quat("Z","Y").to_euler()
s.render.engine="CYCLES"; p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(x,"use",x.type=="OPTIX") for x in p.devices]; s.cycles.device="GPU"; s.cycles.samples=int(a[1]) if len(a)>1 else 48; s.cycles.use_denoising=True; s.view_settings.view_transform="AgX"; s.render.resolution_x=960; s.render.resolution_y=720
cd=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cd); s.collection.objects.link(co); s.camera=co; cd.clip_start=.02
for k,(pos,to,fov,ev) in dict(sun60=((-4.75,10.95,1.62),(-4.18,10.5,1.40),60,-.6),shade60=((-4.0,9.72,1.62),(-4.17,10.5,1.42),60,.9),hole=((-4.10,9.95,1.55),(-4.16,10.4,1.42),50,.9),foot=((-4.9,11.6,1.55),(-4.2,10.5,.05),50,-.4),far=((-3.0,8.6,1.65),(-4.2,10.5,1.15),70,.6),side=((-5.2,10.2,1.6),(-4.2,10.5,1.2),62,.0)).items():
    co.matrix_world=Matrix.Translation(pos)@(Vector(to)-Vector(pos)).to_track_quat("-Z","Y").to_matrix().to_4x4(); cd.angle=math.radians(fov); s.view_settings.exposure=ev; s.render.filepath=f"{o}/{k}.png"; bpy.ops.render.render(write_still=True); print("BY",k)
