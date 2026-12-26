"""exrall.py    read(path) -> {channel group: HxWx3 float32} for any EXR, through Blender's python (OpenImageIO). Used by lin.py"""
import subprocess, tempfile, os, numpy as np
B="C:/Users/you/AppData/Local/Programs/Blender/blender-5.2.1-windows-x64/5.2/python/bin/python.exe"
S='''
import sys, numpy as np, OpenImageIO as o
f=o.ImageInput.open(sys.argv[1]); d={}; k=0
while f.seek_subimage(k,0):
    s=f.spec(); a=np.asarray(f.read_image(k,0,0,s.nchannels,"float"),np.float32).reshape(s.height,s.width,s.nchannels); nm=list(s.channelnames)
    for i,n in enumerate(nm):
        if n.split(".")[-1]=="R": p=n[:-1]; d[(p.strip(".") or "RGB")]=a[:,:,[nm.index(p+c) for c in "RGB"]]
    k+=1
np.savez(sys.argv[2],**d)
'''
def read(p):
    t=tempfile.mktemp(suffix=".npz"); r=subprocess.run([B,"-I","-c",S,p,t],capture_output=True,text=True)
    if r.returncode: raise IOError(r.stderr[-400:])
    z=np.load(t); d={k:z[k] for k in z.files}; z.close(); os.remove(t); return d
if __name__=="__main__":
    import sys
    for p in sys.argv[1:]: print(p,{k:(v.shape,v.mean((0,1)).round(3).tolist()) for k,v in read(p).items()})
