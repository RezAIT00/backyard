"""reads film meshes into plain arrays, writes leaves in my vertex colour code (see trees.py)"""
import bpy, numpy as np, bywrite as W
def at(me,n):
    a=me.attributes[n]; k={"FLOAT":("value",1),"INT":("value",1),"FLOAT_VECTOR":("vector",3),"QUATERNION":("value",4),"FLOAT2":("vector",2)}[a.data_type]; v=np.empty(len(a.data)*k[1],np.int32 if a.data_type=="INT" else np.float32); a.data.foreach_get(k[0],v); return v.reshape(-1,k[1]) if k[1]>1 else v
def geo(me):
    n=len(me.vertices); P=np.empty(n*3,np.float32); me.vertices.foreach_get("co",P); me.calc_loop_triangles(); nt=len(me.loop_triangles); T=np.empty(nt*3,np.int32); L=np.empty(nt*3,np.int32); M=np.empty(nt,np.int32); me.loop_triangles.foreach_get("vertices",T); me.loop_triangles.foreach_get("loops",L); me.loop_triangles.foreach_get("material_index",M); N=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get("vector",N); return P.reshape(-1,3),T.reshape(-1,3),L,M,N.reshape(-1,3)
PLAIN={"TREES_petiole":0,"TREES_petiole_red":1,"TREES_bark":2,"TREES_birch_bark":3,"TREES_fallen_petiole":4,"TREES_fallen_twig":5,"LIFE_TREES_loose_petiole":1}
def leaf(A,name,ob,slot,scale=1.):
    me=ob.data; P,T,L,M,N=geo(me); P=P*scale; q=T.ravel(); uv=at(me,"UVMap")[L].copy(); ms=[m.name for m in me.materials]; pk=np.array([PLAIN.get(m,-1) for m in ms])[np.repeat(M,3)]; uv[pk>=0]=np.stack([-2.-pk[pk>=0],0*pk[pk>=0]+.5],1); nm=me.attributes.keys(); n=len(P); dmg=at(me,"dmg") if "dmg" in nm else np.zeros(n)
    if "piv" in nm:
        piv,fwd,lph,lw=at(me,"piv")*scale,at(me,"fwd"),at(me,"lph"),at(me,"lw"); al=((P-piv)*fwd).sum(1)*lw; VN=W.normals(P,T); ac=np.zeros(n)
        for v in np.unique(lph):
            k=(lph==v)&(lw>0)
            if k.any(): m=VN[k].mean(0); s=np.cross(fwd[k][0],m); s/=np.linalg.norm(s)+1e-9; ac[k]=((P-piv)@s)[k]
    else: al,ac,lph=P[:,1],P[:,0],np.zeros(n)
    A.mesh(name,P,T,N[L],uv=[uv],col=np.stack([dmg,lph/6.2832,np.clip(al/.16,0,1),np.clip(.5+ac/.32,0,1)],1),slots=[("leaf",slot)],shape=0)
