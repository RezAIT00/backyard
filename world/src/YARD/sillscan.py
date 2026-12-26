"""sillscan.py (in Blender, bl.sh -): scans for the window sill of the shed: every one to checks/YARD/sill/NAME.npz (P m, z up, foot at 0; T; N corner normals; U; M material number) + its pictures as png, and a small picture to choose from"""
import bpy,sys,os,glob,numpy as np,math; from mathutils import Vector
R="C:/Backyard/"; O=R+"checks/YARD/sill/"; L=sys.argv[sys.argv.index("--")+1:]
for n in L:
    bpy.ops.wm.read_factory_settings(use_empty=True); f=sorted(glob.glob(f"{R}assets/ph/{n}/*.blend"))[0]
    with bpy.data.libraries.load(f) as (a,b): b.objects=a.objects
    S=bpy.context.scene; obs=[o for o in b.objects if o and o.type=="MESH"]; [S.collection.objects.link(o) for o in b.objects if o]; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); mats=[]
    P,T,N,U,M,OB=[],[],[],[],[],[]; k=0
    for oi,o in enumerate(obs):
        if o.hide_render: continue
        e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); W=np.array(o.matrix_world); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",v); v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]; t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); lo=np.empty(len(t),int); m.loop_triangles.foreach_get("loops",lo); nn=np.empty(len(m.loops)*3); m.corner_normals.foreach_get("vector",nn); nn=nn.reshape(-1,3)@np.linalg.inv(W[:3,:3]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
        uv=np.zeros(len(m.loops)*2); m.uv_layers.active and m.uv_layers.active.data.foreach_get("uv",uv); uv=uv.reshape(-1,2); uv[:,1]=1-uv[:,1]; mi=np.empty(len(m.loop_triangles),int); m.loop_triangles.foreach_get("material_index",mi); ms=[s.material for s in o.material_slots]; g=[mats.index(x) if x in mats else (mats.append(x) or len(mats)-1) for x in ms] or [0]
        P.append(v); T.append(t.reshape(-1,3)+k); N.append(nn[lo].reshape(-1,3,3)); U.append(uv[lo].reshape(-1,3,2)); M.append(np.array(g)[np.minimum(mi,len(g)-1)]); OB.append(np.full(len(mi),oi)); k+=len(v)
    P,T,N,U,M,OB=[np.concatenate(x) for x in(P,T,N,U,M,OB)]; c=(P.min(0)+P.max(0))/2; c[2]=P[:,2].min(); P=P-c; tx=[]
    for i,mt in enumerate(mats):
        for nd in (mt.node_tree.nodes if mt and mt.node_tree else []):
            if nd.type=="TEX_IMAGE" and nd.image: tx.append((i,os.path.basename(bpy.path.abspath(nd.image.filepath))))
    np.savez(O+n+".npz",P=P,T=T,N=N,U=U,M=M,OB=OB,mats=[m.name if m else "" for m in mats],tex=np.array(tx,dtype=object)); print("SCAN",n,"size cm",(np.ptp(P,0)*100).round(1),"tris",len(T),"objects",[o.name for o in obs][:8],"materials",[m.name for m in mats if m],"pictures",tx[:8],flush=True)
    s=max(np.ptp(P,0)); ctr=Vector(c)+Vector((0,0,np.ptp(P[:,2])/2)); cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); cam.data.lens=60; cam.location=ctr+Vector((.35,-1.,.45))*s*2.4; cam.rotation_euler=(ctr-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.clip_start=.005; S.camera=cam
    su=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); su.data.energy=3; su.rotation_euler=(.7,.2,.6); S.collection.objects.link(su); w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.5,.55,.6,1)
    S.render.engine="CYCLES"; S.cycles.samples=24; S.cycles.use_denoising=True; S.render.resolution_x=S.render.resolution_y=420; S.render.filepath=O+n+".png"; bpy.ops.render.render(write_still=True)
