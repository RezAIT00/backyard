"""sillconv.py (in Blender): the exr/jpg pictures of the sill scans as png 1024: NAME_{base,orm,n}.png in checks/YARD/sill (n = DirectX green, orm.R 0)"""
import bpy,sys,glob,numpy as np; R="C:/Backyard/"; O=R+"checks/YARD/sill/"
def rd(p,raw,z=1024):
    im=bpy.data.images.load(p); im.colorspace_settings.name="Non-Color" if raw or not p.endswith(".exr") else "sRGB"; im.scale(z,z); a=np.empty(z*z*4,np.float32); im.pixels.foreach_get(a); return a.reshape(z,z,4)[::-1,:,:3]
def wr(a,p):
    h,w=a.shape[:2]; im=bpy.data.images.new("o",w,h); im.colorspace_settings.name="Non-Color"; q=np.ones((h,w,4),np.float32); q[...,:3]=np.clip(a,0,1)[::-1]; im.pixels.foreach_set(q.ravel()); im.filepath_raw=p; im.file_format="PNG"; im.save()
for n in sys.argv[sys.argv.index("--")+1:]:
    g=lambda k:sorted(glob.glob(f"{R}assets/ph/{n}/textures/*_{k}_[12]k.*")); d=rd(g("diff")[-1],1); nr=rd(g("nor_gl")[-1],1).copy(); nr[...,1]=1-nr[...,1]; ro=rd(g("rough")[-1],1)[...,0]; me=rd(g("metal")[-1],1)[...,0] if g("metal") else ro*0; wr(d,O+n+"_base.png"); wr(nr,O+n+"_n.png"); wr(np.stack([ro*0,ro,me],-1),O+n+"_orm.png"); print("CONV",n,"colour",d.mean((0,1)).round(2),"normal",nr.mean((0,1)).round(2),"rough",ro.mean().round(2),"metal",me.mean().round(2),flush=True)
