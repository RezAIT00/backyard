"""the scanned bark pieces of Poly Haven bark_debris_01 (CC0) -> assets/YARD_debris.npz: per piece points (m), triangles, uv per corner, normals.  bl.sh assets/ph/bark_debris_01/bark_debris_01_2k.blend debris.py"""
import bpy,numpy as np
R="C:/Backyard/"; O={}
for o in bpy.data.objects:
    if o.type!="MESH": continue
    me=o.data; me.calc_loop_triangles(); n=len(me.vertices); P=np.zeros(n*3); me.vertices.foreach_get("co",P); P=P.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T; k=len(me.loop_triangles); T=np.zeros(k*3,int); L=np.zeros(k*3,int); me.loop_triangles.foreach_get("vertices",T); me.loop_triangles.foreach_get("loops",L)
    U=np.zeros(len(me.loops)*2); me.uv_layers.active.data.foreach_get("uv",U); N=np.zeros(len(me.loops)*3); me.corner_normals.foreach_get("vector",N); O[o.name+"|P"]=P.astype(np.float32); O[o.name+"|T"]=T.reshape(-1,3).astype(np.int32); O[o.name+"|U"]=U.reshape(-1,2)[L].reshape(-1,3,2).astype(np.float32); O[o.name+"|N"]=N.reshape(-1,3)[L].reshape(-1,3,3).astype(np.float32)
    print("BY",o.name,n,k,np.round(np.ptp(P,axis=0),3),[m.name for m in me.materials])
np.savez_compressed(R+"assets/YARD_debris.npz",**O)
