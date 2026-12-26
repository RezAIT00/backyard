import bpy, numpy as np
def at(me,n):
    a=me.attributes[n]; k={"FLOAT":("value",1),"INT":("value",1),"FLOAT_VECTOR":("vector",3),"QUATERNION":("value",4),"FLOAT2":("vector",2)}[a.data_type]; v=np.empty(len(a.data)*k[1],np.int32 if a.data_type=="INT" else np.float32); a.data.foreach_get(k[0],v); return v.reshape(-1,k[1]) if k[1]>1 else v
for n in ("TREES_hero_shoots","TREES_birch_shoots","TREES_hero_leaves","TREES_hero_near"):
    me=bpy.data.objects[n].data; print("BY",n,len(me.vertices),{k:(np.round(np.percentile(at(me,k),[0,50,100],axis=0),3).tolist()) for k in ("w","ph","size","pull","tint","age","lph","lfreq")}, bpy.data.objects[n].matrix_world.is_identity)
for n in ("TREES_P_mshoot_03","TREES_P_bshoot_03"):
    me=bpy.data.objects[n].data; print("BY",n,len(me.vertices),[m.name for m in me.materials],{k:(np.round(np.percentile(at(me,k),[0,5,50,95,100],axis=0),3).tolist()) for k in ("dmg","piv","fwd","lph","lw","lt","rad")}, np.round(np.percentile(at(me,"UVMap"),[0,50,100],axis=0),3).tolist())
for n in ("TREES_hero_wood","TREES_birch_wood"):
    me=bpy.data.objects[n].data; print("BY",n,len(me.vertices),{k:(np.round(np.percentile(at(me,k),[0,50,95,100],axis=0),3).tolist()) for k in ("w","ph","rad","moss","scar","bud","pull","UVMap")})
for n in ("TREES_hero_leaf","TREES_hero_petiole"): o=bpy.data.objects[n]; print("BY",n,[round(v,3) for r in o.matrix_world for v in r],o.parent,o.animation_data and o.animation_data.action, o.constraints[:])
