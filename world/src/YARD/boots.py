"""the rubber boots came out of the common exporter with black vertex colours. Bakes their real colour and writes it into unreal/export/YARD.bin. Run after every bake.sh YARD:  bl.sh PUBLISH/YARD.blend boots.py"""
import bpy, json, numpy as np; from mathutils import Vector; from mathutils.kdtree import KDTree
E="C:/Backyard/unreal/export/YARD"; J=json.load(open(E+".json")); s=bpy.context.scene; s.render.engine="CYCLES"; s.cycles.samples=4; f=open(E+".bin","r+b")
def walk(l):
    l.exclude=False; l.hide_viewport=False; [walk(c) for c in l.children]
walk(bpy.context.view_layer.layer_collection)
for n in ("YARD_boot_l","YARD_boot_r"):
    o=bpy.data.objects[n]; o.hide_viewport=o.hide_render=False; o.hide_set(False); r=next(m for m in J["meshes"] if m["name"]==n)
    if o.users_collection==(): s.collection.objects.link(o)
    o.data=o.data.copy(); me=o.data
    print("BY slots",n,[(q.link,q.material.name if q.material else None) for q in o.material_slots])
    for i,m in enumerate([q.material for q in o.material_slots]):          # the film hangs them on the object, not on the mesh: the exporter only looks at the mesh
        m=m.copy(); o.material_slots[i].link="DATA"; me.materials[i]=m; t=m.node_tree; p=next(q for q in t.nodes if q.type=="BSDF_PRINCIPLED"); em=t.nodes.new("ShaderNodeEmission"); b=p.inputs["Base Color"]
        if b.is_linked: t.links.new(b.links[0].from_socket,em.inputs[0])
        else: em.inputs[0].default_value=b.default_value
        out=next(q for q in t.nodes if q.type=="OUTPUT_MATERIAL" and q.is_active_output); t.links.new(em.outputs[0],out.inputs[0])
    c=me.color_attributes.new("bk","FLOAT_COLOR","CORNER"); me.color_attributes.active_color=c; me.color_attributes.render_color_index=len(me.color_attributes)-1
    for q in bpy.context.selected_objects: q.select_set(False)
    o.modifiers.clear(); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type="EMIT",target="VERTEX_COLORS")
    a=np.empty(len(me.loops)*4,np.float32); c.data.foreach_get("color",a); a=a.reshape(-1,4); lv=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",lv); vc=np.zeros((len(me.vertices),3)); w=np.bincount(lv,minlength=len(vc)); [vc.__setitem__((slice(None),k),np.bincount(lv,a[:,k],len(vc))/np.maximum(w,1)) for k in range(3)]
    k=KDTree(len(vc)); W=[o.matrix_world@v.co for v in me.vertices]; [k.insert(p,i) for i,p in enumerate(W)]; k.balance()
    nv,nt=r["nv"],r["nt"]; f.seek(r["off"]); P=np.frombuffer(f.read(nv*12),np.float32).reshape(-1,3); T=np.frombuffer(f.read(nt*12),np.int32); X=(P+np.array(r["at"],np.float32))*[.01,-.01,.01]; hit=[k.find(Vector(x)) for x in X]; d=max(h[2] for h in hit); col=vc[[h[1] for h in hit]]
    assert d<.004,(n,d,X[0],W[0]); q=r["off"]+nv*12+nt*12+nt*36+nt*24*r.get("nuv",1); C=np.concatenate([col[T],np.zeros((nt*3,1))],1).astype(np.float32); f.seek(q); f.write(C.tobytes()); print("BY",n,"worst distance mm",round(d*1000,2),"mean colour",col.mean(0).round(3),"max",col.max(0).round(3))
f.close()
