"""read a scanned GLB (Megascans, cm, y up) -> points (m, z up), triangles, corner normals, uv, pictures base/n/orm"""
import json,struct,io,glob,numpy as np; from PIL import Image
def load(name):
    p=glob.glob(f"C:/Backyard/assets/ms/{name}*/*.glb")[0]; b=open(p,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[20+n+8:]
    def acc(i): a=J["accessors"][i]; v=J["bufferViews"][a["bufferView"]]; t={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a["componentType"]]; k={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); st=v.get("byteStride",0); s=np.dtype(t).itemsize*k; return np.frombuffer(B,t,a["count"]*k,o).reshape(-1,k) if st in (0,s) else np.stack([np.frombuffer(B,t,k,o+i*st) for i in range(a["count"])])
    P,T,N,U=[],[],[],[]; o=0
    for m in J["meshes"]:
        for q in m["primitives"]: a=q["attributes"]; x=acc(a["POSITION"]); P.append(x); N.append(acc(a["NORMAL"])); U.append(acc(a["TEXCOORD_0"])); T.append(acc(q["indices"]).reshape(-1,3).astype(int)+o); o+=len(x)
    P,N,U,T=[np.concatenate(x) for x in (P,N,U,T)]; s=.01 if np.ptp(P,axis=0).max()>3 else 1.; r=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],1); P=r(P).astype(float)*s; N=r(N); c=(P.min(0)+P.max(0))/2; P-=[c[0],c[1],P[:,2].min()]; im=lambda i:Image.open(io.BytesIO(B[J["bufferViews"][J["images"][i]["bufferView"]].get("byteOffset",0):][:J["bufferViews"][J["images"][i]["bufferView"]]["byteLength"]])).convert("RGB"); M=J["materials"][0]; src=lambda t:J["textures"][t["index"]]["source"]; pb=M["pbrMetallicRoughness"]
    return P,T,N[T],U[T].astype(np.float32),dict(base=im(src(pb["baseColorTexture"])),orm=im(src(pb["metallicRoughnessTexture"])) if "metallicRoughnessTexture" in pb else None,n=im(src(M["normalTexture"])))
