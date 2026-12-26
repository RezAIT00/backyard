"""conv.py (in Blender, bl.sh -): scans from assets/ms and assets/ph for Mill Road -> assets/mill/NAME.npz (P m, z up, foot at 0, centred; T; N corner normals; U v flipped; OB object number; names) and export/tex/MILL_NAME_{base,orm,n}.png, and a small picture to choose from.   conv.py [z=1024] ms:FOLDER=NAME ph:FOLDER=NAME ..."""
import bpy,sys,os,glob,numpy as np; from mathutils import Vector
R="C:/Backyard/"; O=R+"assets/mill/"; X=R+"unreal/export/tex/MILL_"; V=R+"checks/YARD/mill/scan/"; A=sys.argv[sys.argv.index("--")+1:]; Z=next((int(a[2:]) for a in A if a.startswith("z=")),1024)
def rd(im,raw,z):
    im.colorspace_settings.name="Non-Color" if raw else "sRGB"; im.scale(z,z); a=np.empty(z*z*4,np.float32); im.pixels.foreach_get(a); return a.reshape(z,z,4)[::-1,:,:3].copy()
def wr(a,p):
    h,w=a.shape[:2]; im=bpy.data.images.new("o",w,h); im.colorspace_settings.name="Non-Color"; q=np.ones((h,w,4),np.float32); q[...,:3]=np.clip(a,0,1)[::-1]; im.pixels.foreach_set(q.ravel()); im.filepath_raw=p; im.file_format="PNG"; im.save()
def pics(k,d,n):
    """colour, normal (DirectX green), rough, metal. Megascans FBX: jpgs beside it. glb: pictures inside. Poly Haven: textures folder"""
    if k=="ph":
        g=lambda q:sorted(glob.glob(f"{d}/textures/*_{q}_[124]k.*")); L=lambda q:rd(bpy.data.images.load(g(q)[-1]),True,Z) if g(q) else None; c,nr,ro,me=L("diff"),L("nor_gl"),L("rough"),L("metal"); nr[...,1]=1-nr[...,1]; ro=ro[...,0]; me=ro*0 if me is None else me[...,0]
    elif glob.glob(d+"/*.fbx"):
        g=lambda q:sorted(glob.glob(f"{d}/*_{q}.jpg")); L=lambda q:rd(bpy.data.images.load(g(q)[-1]),True,Z) if g(q) else None; c,nr,ro,me=L("BaseColor"),L("Normal"),L("Roughness"),L("Metalness"); ro=(1-L("Gloss"))[...,0] if ro is None else ro[...,0]; me=ro*0 if me is None else me[...,0]
    else:
        m=[o for o in bpy.data.objects if o.type=="MESH"][0].material_slots[0].material; b=next(q for q in m.node_tree.nodes if q.type=="BSDF_PRINCIPLED")
        def back(s):
            st=[s]; seen=0
            while st and seen<40:
                s=st.pop(); seen+=1
                for l in s.links:
                    if l.from_node.type=="TEX_IMAGE": return l.from_node.image
                    st+=list(l.from_node.inputs)
        c=rd(back(b.inputs["Base Color"]),True,Z); i=back(b.inputs["Normal"]); nr=rd(i,True,Z) if i else np.full((Z,Z,3),.5,np.float32)
        if not i: nr[...,2]=1
        nr[...,1]=1-nr[...,1]; i=back(b.inputs["Roughness"]); mr=rd(i,True,Z) if i else np.full((Z,Z,3),b.inputs["Roughness"].default_value,np.float32); ro=mr[...,1]; me=ro*0      # the blue channel of these files is filled with 1, nothing here is metal
    wr(c,X+n+"_base.png"); wr(nr,X+n+"_n.png"); wr(np.stack([ro*0,ro,me],-1),X+n+"_orm.png"); return c.mean((0,1)).round(2),float(ro.mean().round(2)),float(me.mean().round(2)),nr.mean((0,1)).round(2)
for a in A:
    if ":" not in a: continue
    k,q=a.split(":"); q,n=q.split("="); d=R+f"assets/{k}/{q}"
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
        if k=="ph":
            f=sorted(glob.glob(d+"/*.blend"))[-1]
            with bpy.data.libraries.load(f) as (s,b): b.objects=s.objects
            [S.collection.objects.link(o) for o in b.objects if o]
        elif glob.glob(d+"/*.fbx"): bpy.ops.wm.fbx_import(filepath=sorted(glob.glob(d+"/*.fbx"))[0])
        else: bpy.ops.import_scene.gltf(filepath=sorted(glob.glob(d+"/*.glb"))[0])
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); obs=[o for o in S.objects if o.type=="MESH" and not o.hide_render and "LOD" not in o.name.replace("LOD0","")]
        P,T,N,U,OB,M=[],[],[],[],[],[]; kk=0
        for oi,o in enumerate(obs):
            m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); W=np.array(o.matrix_world); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",v); v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]; nt=len(m.loop_triangles); t=np.empty(nt*3,int); m.loop_triangles.foreach_get("vertices",t); lo=np.empty(nt*3,int); m.loop_triangles.foreach_get("loops",lo); nn=np.empty(len(m.loops)*3); m.corner_normals.foreach_get("vector",nn); nn=nn.reshape(-1,3)@np.linalg.inv(W[:3,:3]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
            uv=np.zeros(len(m.loops)*2); m.uv_layers.active and m.uv_layers.active.data.foreach_get("uv",uv); uv=uv.reshape(-1,2); uv[:,1]=1-uv[:,1]; mi=np.empty(nt,int); m.loop_triangles.foreach_get("material_index",mi); P.append(v); T.append(t.reshape(-1,3)+kk); N.append(nn[lo].reshape(-1,3,3)); U.append(uv[lo].reshape(-1,3,2)); OB.append(np.full(nt,oi)); M.append(mi); kk+=len(v)
        P,T,N,U,OB,M=[np.concatenate(x) for x in(P,T,N,U,OB,M)]; c=(P.min(0)+P.max(0))/2; c[2]=P[:,2].min(); P=P-c; np.savez(O+n+".npz",P=P.astype(np.float32),T=T.astype(np.int32),N=N.astype(np.float32),U=U.astype(np.float32),OB=OB,M=M,names=[o.name for o in obs])
        s=max(np.ptp(P,0)); ctr=Vector(c)+Vector((0,0,np.ptp(P[:,2])/2)); cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); cam.data.lens=60; cam.location=ctr+Vector((.35,-1.,.55))*s*2.2; cam.rotation_euler=(ctr-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.clip_start=.005; S.camera=cam
        su=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); su.data.energy=3; su.rotation_euler=(.7,.2,.6); S.collection.objects.link(su); w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.5,.55,.6,1)
        S.render.engine="CYCLES"; S.cycles.samples=16; S.cycles.use_denoising=True; S.render.resolution_x=S.render.resolution_y=360; S.render.filepath=V+n+".png"
        if k=="ms" and glob.glob(d+"/*.fbx"):      # the fbx comes without its pictures
            mt=bpy.data.materials.new("m"); mt.use_nodes=True; i=mt.node_tree.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(sorted(glob.glob(d+"/*_BaseColor.jpg"))[0]); mt.node_tree.links.new(i.outputs[0],next(q for q in mt.node_tree.nodes if q.type=="BSDF_PRINCIPLED").inputs["Base Color"]); [(o.data.materials.clear(),o.data.materials.append(mt)) for o in obs]
        bpy.ops.render.render(write_still=True); print("CONV",n,"cm",(np.ptp(P,0)*100).round(0).tolist(),"tris",len(T),"objects",len(obs),"mats",len(set(M.tolist())),*pics(k,d,n),flush=True)
    except Exception as e: print("CONV FAILED",n,repr(e)[:200],flush=True)
