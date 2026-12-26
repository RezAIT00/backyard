"""Megascans plants (FBX, LOD0) -> assets/YARD_ms.npz: per variant points (m, z up, foot at 0), triangles, corner uv, corner normals.  bl.sh - ms_conv.py"""
import bpy,glob,os,numpy as np
R="C:/Backyard/"; out={}
for d in ("grass_clumps_qmbr2_mid","grass_clumps_rbojr_mid","grass_clumps_rbptq_mid","leafy_dandelions_qmbrl_mid","clover_varieties_rbpof_mid","clovers_rbdjz_mid","dead_leaves_rbrka_mid","dead_leaves_rbtnz_mid","dead_leaves_rbtpo_mid","wild_grass_vczndjqja_mid","wild_grass_vlkhcbxia_mid"):
    for f in sorted(glob.glob(R+"assets/ms/"+d+"/*LOD0.fbx")):
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
        try: bpy.ops.wm.fbx_import(filepath=f)
        except Exception as e: print("BY",f,e); continue
        for o in [o for o in bpy.data.objects if o.type=="MESH"]:
            me=o.data; me.calc_loop_triangles(); M=np.array(o.matrix_world); P=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",P); P=P.reshape(-1,3)@M[:3,:3].T+M[:3,3]; nt=len(me.loop_triangles); T=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get("vertices",T); L=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get("loops",L); U=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get("uv",U); N=np.empty(len(me.loops)*3); me.corner_normals.foreach_get("vector",N); N=N.reshape(-1,3)@np.linalg.inv(M[:3,:3]); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
            k=d[:-4]+"|"+os.path.basename(f).split("_")[-2]+"|"+o.name; out[k+"|P"]=P.astype(np.float32); out[k+"|T"]=T.reshape(-1,3); out[k+"|U"]=U.reshape(-1,2)[L].reshape(-1,3,2).astype(np.float32); out[k+"|N"]=N[L].reshape(-1,3,3).astype(np.float32); print("BY",k,nt,P.min(0).round(3),P.max(0).round(3))
np.savez_compressed(R+"assets/YARD_ms.npz",**out)
